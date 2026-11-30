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
                incoming = dns.message.from_wire(await request.read())
                return web.Response(body=dns.message.make_response(incoming).to_wire(),content_type='application/dns-message')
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
        answer.answer.append(dns.rrset.from_text('expected.example.', 30, 'IN', 'A', '192.0.2.44'))
        other = dns.message.make_response(dns.message.make_query('other.example.', 'A'))
        seen = []
        async def handler(request):
            incoming = dns.message.from_wire(await request.read())
            seen.append({'body':incoming.to_wire(), 'headers':dict(request.headers)})
            if request.path == '/good':
                response = dns.message.make_response(incoming)
                response.answer.extend(answer.answer)
                return web.Response(body=response.to_wire(), content_type='application/dns-message')
            if request.path == '/bad-question':
                other.id = incoming.id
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
        relay = DNSRelay(servers=('1.1.1.1',), doh_servers=('https://resolver.test/dns-query',))
        async def upstream_answer(upstream_query, endpoint):
            response = dns.message.make_response(upstream_query)
            response.answer.append(dns.rrset.from_text('fallback.example.', 30, 'IN', 'A', '192.0.2.44'))
            return response
        with patch('dns_relay.dns.asyncquery.udp', AsyncMock(side_effect=OSError('udp down'))), \
             patch.object(relay, 'exchange_https', AsyncMock(side_effect=upstream_answer)) as doh:
            result = await relay.exchange(query)
        self.assertTrue(query.is_response(result))
        self.assertEqual(result.answer[0][0].address, '192.0.2.44')
        upstream_query = doh.await_args.args[0]
        self.assertNotEqual(upstream_query.id, query.id)
        self.assertEqual(doh.await_args.args[1], 'https://resolver.test/dns-query')
        self.assertEqual(result.id, query.id)

    async def test_https_fallback_is_skipped_when_udp_succeeds(self):
        query = dns.message.make_query('fast.example.', 'A')
        relay = DNSRelay(doh_servers=('https://resolver.test/dns-query',))
        async def udp_answer(upstream_query, server, timeout):
            return dns.message.make_response(upstream_query)
        with patch('dns_relay.dns.asyncquery.udp', AsyncMock(side_effect=udp_answer)) as udp, \
             patch.object(relay, 'exchange_https', AsyncMock()) as doh:
            result = await relay.exchange(query)
        self.assertEqual(result.id, query.id)
        self.assertNotEqual(udp.await_args.args[0].id, query.id)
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

