"""Regression tests for actual aiohttp request decoding and hop-by-hop headers."""
import gzip
import sys
import unittest
import zlib
from types import ModuleType

from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer, make_mocked_request
from multidict import CIMultiDict

# Rendering dependencies are independent of these transport tests.
if 'filter_engine' not in sys.modules:
    stub = ModuleType('filter_engine')
    stub.build_filter_index = lambda config: {}
    sys.modules['filter_engine'] = stub
import mock_server as server


class UpstreamResponse:
    status = 200
    headers = CIMultiDict({'Content-Type': 'application/octet-stream'})
    async def __aenter__(self): return self
    async def __aexit__(self, *args): pass
    async def read(self): return b'upstream-ok'


class Session:
    def __init__(self): self.calls = []
    def request(self, *args, **kwargs):
        self.calls.append((args, kwargs))
        return UpstreamResponse()


class ProxyTransportTests(unittest.IsolatedAsyncioTestCase):
    async def test_cloudfunctions_transport_failure_returns_gateway_error_once(self):
        class FailingSession(Session):
            def request(self, *args, **kwargs):
                self.calls.append((args, kwargs))
                raise OSError('synthetic-private-upstream-detail')
        upstream = FailingSession()
        app = web.Application()
        app['http_session'] = upstream
        app.router.add_post('/setNotificationToken', server.handle_cloudfunctions)
        async with TestClient(TestServer(app)) as client:
            with self.assertLogs(server.logger, level='ERROR') as logs:
                async with client.post('/setNotificationToken', data=b'fixture') as response:
                    body = await response.json()
                    self.assertEqual(response.status, 502)
                    self.assertEqual(response.headers.get('Cache-Control'), 'no-store')
                    self.assertEqual(body['error']['status'], 'UNAVAILABLE')
                    self.assertNotIn('result', body)
                    self.assertNotIn('synthetic-private-upstream-detail', str(body))
            self.assertNotIn('synthetic-private-upstream-detail', ' '.join(logs.output))
        self.assertEqual(len(upstream.calls), 1)

    async def test_cloudfunctions_preserves_upstream_application_failure(self):
        class FailureResponse(UpstreamResponse):
            status = 403
            headers = CIMultiDict({'Content-Type': 'application/json'})
            async def read(self): return b'{"error":{"status":"PERMISSION_DENIED"}}'
        class FailureSession(Session):
            def request(self, *args, **kwargs):
                self.calls.append((args, kwargs))
                return FailureResponse()
        upstream = FailureSession()
        app = web.Application()
        app['http_session'] = upstream
        app.router.add_post('/getAccountInfo', server.handle_cloudfunctions)
        async with TestClient(TestServer(app)) as client:
            async with client.post('/getAccountInfo', data=b'fixture') as response:
                self.assertEqual(response.status, 403)
                self.assertEqual(await response.read(), b'{"error":{"status":"PERMISSION_DENIED"}}')
        self.assertEqual(len(upstream.calls), 1)

    async def test_decoded_requests_have_consistent_headers_for_other_proxy_handlers(self):
        original = b'protobuf-transport-data' * 30
        handlers = [(server.handle_youtube, '/youtubei/v1/config', 'youtubei.googleapis.com'),
                    (server.handle_cloudfunctions, '/getAccountInfo', 'us-central1-locket-4252a.cloudfunctions.net')]
        for handler, path, host in handlers:
            for encoding, compress in [('gzip', gzip.compress), ('deflate', zlib.compress)]:
                with self.subTest(handler=handler.__name__, encoding=encoding):
                    upstream = Session()
                    app = web.Application()
                    app['http_session'] = upstream
                    app.router.add_post(path, handler)
                    async with TestClient(TestServer(app)) as client:
                        async with client.post(path, data=compress(original), headers={
                                'Host': host, 'Content-Encoding': encoding,
                                'Content-Type': 'application/x-protobuf'}) as response:
                            self.assertEqual(response.status, 200)
                            self.assertEqual(await response.read(), b'upstream-ok')
                    self.assertEqual(upstream.calls[0][1]['data'], original)
                    self.assertNotIn('Content-Encoding', upstream.calls[0][1]['headers'])

    def test_connection_nominated_headers_do_not_cross_proxy_boundary(self):
        request = make_mocked_request('GET', '/', headers=CIMultiDict([
            ('Connection', 'keep-alive, X-Hop-Token'), ('Connection', 'X-Second-Hop'),
            ('X-Hop-Token', 'connection-only'), ('X-Second-Hop', 'connection-only'),
            ('X-End-To-End', 'keep'), ('Authorization', 'Bearer test-only')]))
        headers = server.build_upstream_headers(request, 'youtubei.googleapis.com')
        self.assertNotIn('X-Hop-Token', headers)
        self.assertNotIn('X-Second-Hop', headers)
        self.assertEqual(headers['X-End-To-End'], 'keep')
        self.assertEqual(headers['Authorization'], 'Bearer test-only')
        response = CIMultiDict([('Connection', 'X-Hop'), ('X-Hop', 'remove'),
            ('Content-Encoding', 'gzip'), ('Set-Cookie', 'a=1'), ('Set-Cookie', 'b=2')])
        for raw in [True, False]:
            headers = server.build_downstream_headers(response, keep_content_encoding=raw)
            self.assertNotIn('X-Hop', headers)
            self.assertEqual(headers.getall('Set-Cookie'), ['a=1', 'b=2'])
            self.assertEqual('Content-Encoding' in headers, raw)

    def test_opaque_request_encoding_is_preserved(self):
        request = make_mocked_request('POST', '/', headers={'Content-Encoding': 'custom-wire-format'})
        self.assertEqual(server.build_upstream_headers(request, 'youtubei.googleapis.com')['Content-Encoding'], 'custom-wire-format')

    def test_playback_failure_classification_is_fixed_and_does_not_echo_payload(self):
        for body, kind in [(b'{"error":"invalid_token","secret":"fixture-secret"}', 'token-expired-or-invalid'),
                           (b'Premium subscription required', 'subscription-or-license'),
                           (b'Too many requests', 'rate-limited'),
                           (b'opaque-secret-value', 'unclassified')]:
            self.assertEqual(server.spotify_failure_kind(body), kind)

    def test_account_audio_capabilities_are_not_fabricated(self):
        # Advertising a paid audio format does not grant its playback license.
        # Preserve both free and paid upstream values while applying ad rules.
        for granted in [False, True]:
            payload = {'high-bitrate': granted, 'offline': granted, 'ads': True}
            server._patch_spotify_json_recursive(payload, [])
            self.assertEqual(payload['high-bitrate'], granted)
            self.assertEqual(payload['offline'], granted)
            for key in ['high-bitrate','offline','catalogue','type','player-license','financial-product','payment-state','on-demand']:
                entry = server._pb_field_bytes(1,key.encode()) + server._pb_field_bytes(2,server._pb_field_varint(2,int(granted)))
                output, changed = server._patch_spotify_pb_recursive(entry, [])
                self.assertEqual(output,entry)
                self.assertFalse(changed)
                self.assertNotIn(key, server.SPOTIFY_AD_VALUES['pairs'])

    async def test_product_state_preserves_upstream_playback_entitlements(self):
        import json
        class ProductResponse(UpstreamResponse):
            headers=CIMultiDict({'Content-Type':'application/json'})
            async def read(self):return json.dumps({'pairs':{'type':'free','catalogue':'free',
                'high-bitrate':'0','offline':'0','ads':'1'}}).encode()
        class ProductSession(Session):
            def request(self,*args,**kwargs):
                self.calls.append((args,kwargs));return ProductResponse()
        upstream=ProductSession()
        app=web.Application();app['http_session']=upstream
        app.router.add_get('/product-state/v1/values',server.handle_spotify)
        async with TestClient(TestServer(app)) as client:
            async with client.get('/product-state/v1/values',headers={'Host':'spclient.wg.spotify.com'}) as response:
                self.assertEqual(response.status,200)
                pairs=(await response.json())['pairs']
        self.assertEqual(pairs['type'],'free')
        self.assertEqual(pairs['catalogue'],'free')
        self.assertEqual(pairs['high-bitrate'],'0')
        self.assertEqual(pairs['offline'],'0')
        self.assertEqual(pairs['ads'],'0')
        self.assertEqual(len(upstream.calls),1)

    async def test_playback_restriction_responses_are_not_faked_success(self):
        class RestrictedResponse(UpstreamResponse):
            status=403
        class RestrictedSession(Session):
            def request(self,*args,**kwargs):
                self.calls.append((args,kwargs));return RestrictedResponse()
        for path in ['/capping-api/v1/cap','/spotify.clientrestrictions.v1/Restrictions',
                     '/gabo-receiver-service/v1/events','/pendragon/v1/session','/trials-facade/v1/trial']:
            upstream=RestrictedSession()
            app=web.Application();app['http_session']=upstream
            app.router.add_post(path,server.handle_spotify)
            async with TestClient(TestServer(app)) as client:
                async with client.post(path,headers={'Host':'spclient.wg.spotify.com'}) as response:
                    self.assertEqual(response.status,403)
                    self.assertEqual(await response.read(),b'upstream-ok')
            self.assertEqual(len(upstream.calls),1)


if __name__ == '__main__': unittest.main()

