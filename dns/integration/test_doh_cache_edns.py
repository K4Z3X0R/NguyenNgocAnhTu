"""HTTP freshness and unsupported EDNS versions use the actual DoH router."""
import base64
import unittest
from unittest.mock import AsyncMock, patch

import dns.message
import dns.rcode
import dns.rrset
from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer

import mock_server as server


class DoHCacheEDNSTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        app = web.Application()
        app.router.add_get('/dns-query', server.handle_doh)
        app.router.add_post('/dns-query', server.handle_doh)
        self.client = TestClient(TestServer(app))
        await self.client.start_server()

    async def asyncTearDown(self):
        await self.client.close()

    async def get(self, query):
        token = base64.urlsafe_b64encode(query.to_wire()).rstrip(b'=').decode()
        return await self.client.get('/dns-query', params={'dns': token})

    async def test_unsupported_edns_returns_badvers_without_upstream_or_interception(self):
        for name in ['youtubei.googleapis.com', 'ads.youtube.com', 'example.com']:
            query = dns.message.make_query(name, 'A', use_edns=1)
            with patch.object(server.DNS_RELAY, 'resolve', AsyncMock()) as relay:
                response = await self.get(query)
                answer = dns.message.from_wire(await response.read())
            self.assertEqual(response.status, 200)
            self.assertEqual(answer.rcode(), dns.rcode.BADVERS)
            self.assertEqual(answer.edns, 0)
            self.assertFalse(answer.answer)
            self.assertEqual(response.headers['Cache-Control'], 'no-store')
            relay.assert_not_awaited()

    async def test_get_synthetic_positive_and_negative_have_bounded_private_freshness(self):
        for name, qtype, expected in [('youtubei.googleapis.com', 'A', 300),
                ('youtubei.googleapis.com', 'AAAA', 60), ('ads.youtube.com', 'A', 60)]:
            response = await self.get(dns.message.make_query(name, qtype))
            await response.read()
            self.assertEqual(response.headers.get('Cache-Control'), f'private, max-age={expected}')

    async def test_post_is_not_retained_by_http_cache(self):
        query = dns.message.make_query('youtubei.googleapis.com', 'A')
        async with self.client.post('/dns-query', data=query.to_wire(),
                headers={'Content-Type': 'application/dns-message'}) as response:
            await response.read()
            self.assertEqual(response.headers.get('Cache-Control'), 'no-store')

    async def test_errors_and_identity_bearing_requests_are_never_stored(self):
        async with self.client.get('/dns-query') as response:
            self.assertEqual(response.status, 400)
            self.assertEqual(response.headers.get('Cache-Control'), 'no-store')
        query = dns.message.make_query('youtubei.googleapis.com', 'A')
        token = base64.urlsafe_b64encode(query.to_wire()).rstrip(b'=').decode()
        for headers in [{'Authorization':'Bearer synthetic-fixture'}, {'Cookie':'fixture=1'}]:
            async with self.client.get('/dns-query', params={'dns':token}, headers=headers) as response:
                await response.read()
                self.assertEqual(response.headers.get('Cache-Control'), 'no-store')

    async def test_servfail_get_is_never_stored(self):
        query = dns.message.make_query('example.test.', 'A')
        answer = dns.message.make_response(query)
        answer.set_rcode(dns.rcode.SERVFAIL)
        with patch.object(server.DNS_RELAY, 'resolve', AsyncMock(return_value=(answer, 'busy'))):
            response = await self.get(query)
            await response.read()
            self.assertEqual(response.headers.get('Cache-Control'), 'no-store')

    async def test_forwarded_http_freshness_obeys_shortest_rr_and_soa_minimum(self):
        query = dns.message.make_query('example.test.', 'A')
        answer = dns.message.make_response(query)
        answer.answer.append(dns.rrset.from_text('example.test.', 120, 'IN', 'CNAME', 'target.example.test.'))
        answer.answer.append(dns.rrset.from_text('target.example.test.', 7, 'IN', 'A', '192.0.2.5'))
        with patch.object(server.DNS_RELAY, 'resolve', AsyncMock(return_value=(answer, 'miss'))):
            response = await self.get(query)
            await response.read()
            self.assertEqual(response.headers.get('Cache-Control'), 'private, max-age=7')
        answer.answer.clear()
        answer.set_rcode(dns.rcode.NXDOMAIN)
        answer.authority.append(dns.rrset.from_text('example.test.', 90, 'IN', 'SOA',
            'ns.example.test. hostmaster.example.test. 1 60 60 60 9'))
        with patch.object(server.DNS_RELAY, 'resolve', AsyncMock(return_value=(answer, 'miss'))):
            response = await self.get(query)
            await response.read()
            self.assertEqual(response.headers.get('Cache-Control'), 'private, max-age=9')


if __name__ == '__main__':
    unittest.main()

