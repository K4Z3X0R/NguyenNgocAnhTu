"""The resolver uses verified DoH upstreams only after UDP/TCP fail."""
import unittest
import ssl
import subprocess
import tempfile
from pathlib import Path
from unittest.mock import AsyncMock, patch
from aiohttp import web, ClientConnectorCertificateError
from aiohttp.test_utils import TestServer

import dns.exception
import dns.message
import dns.rcode
import dns.rrset

from dns_relay import DNSRelay


class DNSHTTPSFallbackTests(unittest.IsolatedAsyncioTestCase):
    async def test_fallback_session_rejects_untrusted_tls_peer(self):
        with tempfile.TemporaryDirectory() as directory:
            cert, key = Path(directory)/'cert.pem', Path(directory)/'key.pem'
            subprocess.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes',
                '-keyout',str(key),'-out',str(cert),'-days','1','-subj','/CN=localhost',
                '-addext','subjectAltName=DNS:localhost,IP:127.0.0.1'], check=True, capture_output=True)
            tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            tls.load_cert_chain(cert,key)
            query=dns.message.make_query('fixture.example.', 'A')
            async def handler(request):
                return web.Response(body=dns.message.make_response(query).to_wire(),content_type='application/dns-message')
            app=web.Application(); app.router.add_post('/dns-query',handler)
            upstream=TestServer(app,scheme='https')
            await upstream.start_server(ssl=tls)
            relay=DNSRelay()
            try:
                with self.assertRaises(ClientConnectorCertificateError):
                    await relay.exchange_https(query,str(upstream.make_url('/dns-query')))
            finally:
                await relay.close()
                await upstream.close()

    async def test_actual_http_parser_bounds_wire_and_matches_question(self):
        query = dns.message.make_query('expected.example.', 'A')
        answer = dns.message.make_response(query)
        other = dns.message.make_response(dns.message.make_query('other.example.', 'A'))
        seen = []
        async def handler(request):
            seen.append({'body':await request.read(), 'headers':dict(request.headers)})
            if request.path == '/good':
                return web.Response(body=answer.to_wire(), content_type='application/dns-message')
            if request.path == '/bad-question':
                return web.Response(body=other.to_wire(), content_type='application/dns-message')
            if request.path == '/large':
                response = web.StreamResponse(headers={'Content-Type':'application/dns-message'})
                await response.prepare(request)
                await response.write(b'x'*40000)
                await response.write(b'x'*30000)
                return response
            return web.Response(text='not DNS')
        app = web.Application()
        app.router.add_post('/{path}', handler)
        relay = DNSRelay()
        async with TestServer(app) as upstream:
            try:
                result = await relay.exchange_https(query, str(upstream.make_url('/good')))
                self.assertTrue(query.is_response(result))
                for path in ['/bad-question','/large','/wrong-media']:
                    with self.assertRaises(ValueError):
                        await relay.exchange_https(query, str(upstream.make_url(path)))
                self.assertEqual(seen[0]['body'], query.to_wire())
                self.assertEqual(seen[0]['headers']['Content-Type'], 'application/dns-message')
                self.assertNotIn('Authorization', seen[0]['headers'])
                self.assertNotIn('Cookie', seen[0]['headers'])
                self.assertIs(relay.doh_session.connector._ssl, True)
                self.assertFalse(relay.doh_session.trust_env)
                self.assertEqual(relay.doh_session.timeout.total, 2.0)
                self.assertEqual(relay.doh_session.timeout.connect, 2.0)
                self.assertEqual(relay.doh_session.timeout.sock_connect, 2.0)
                self.assertEqual(relay.doh_session.timeout.sock_read, 2.0)
            finally:
                await relay.close()
        self.assertTrue(relay.doh_session.closed)

    async def test_https_fallback_is_last_resort_and_preserves_wire_answer(self):
        query = dns.message.make_query('fallback.example.', 'A')
        answer = dns.message.make_response(query)
        answer.answer.append(dns.rrset.from_text('fallback.example.', 30, 'IN', 'A', '192.0.2.44'))
        relay = DNSRelay(servers=('1.1.1.1',), doh_servers=('https://resolver.test/dns-query',))
        with patch('dns_relay.dns.asyncquery.udp', AsyncMock(side_effect=OSError('udp down'))), \
             patch.object(relay, 'exchange_https', AsyncMock(return_value=answer)) as doh:
            result = await relay.exchange(query)
        self.assertTrue(query.is_response(result))
        self.assertEqual(result.answer[0][0].address, '192.0.2.44')
        doh.assert_awaited_once_with(query, 'https://resolver.test/dns-query')

    async def test_https_fallback_is_skipped_when_udp_succeeds(self):
        query = dns.message.make_query('fast.example.', 'A')
        answer = dns.message.make_response(query)
        relay = DNSRelay(doh_servers=('https://resolver.test/dns-query',))
        with patch('dns_relay.dns.asyncquery.udp', AsyncMock(return_value=answer)), \
             patch.object(relay, 'exchange_https', AsyncMock(return_value=answer)) as doh:
            await relay.exchange(query)
        doh.assert_not_called()

    async def test_failed_https_fallback_returns_servfail_without_synthetic_success(self):
        query = dns.message.make_query('offline.example.', 'A')
        relay = DNSRelay(servers=('1.1.1.1',), doh_servers=('https://resolver.test/dns-query',))
        with patch('dns_relay.dns.asyncquery.udp', AsyncMock(side_effect=OSError('udp down'))), \
             patch.object(relay, 'exchange_https', AsyncMock(side_effect=dns.exception.Timeout('doh down'))):
            result = await relay.exchange(query)
        self.assertEqual(result.rcode(), dns.rcode.SERVFAIL)

    async def test_https_fallback_rejects_mismatched_wire_without_serving_it(self):
        query = dns.message.make_query('expected.example.', 'A')
        other = dns.message.make_query('other.example.', 'A')
        relay = DNSRelay(servers=('1.1.1.1',), doh_servers=('https://resolver.test/dns-query',))
        with patch('dns_relay.dns.asyncquery.udp', AsyncMock(side_effect=OSError('udp down'))), \
             patch.object(relay, 'exchange_https', AsyncMock(return_value=dns.message.make_response(other))):
            result = await relay.exchange(query)
        self.assertEqual(result.rcode(), dns.rcode.SERVFAIL)


if __name__ == '__main__':
    unittest.main()
