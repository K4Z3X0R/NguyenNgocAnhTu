"""RFC 8484 section 5.1: an HTTP cache must not extend DNS lifetimes."""
import unittest
from unittest.mock import AsyncMock, patch

from aiohttp import web
from aiohttp.test_utils import TestServer
import dns.message
import dns.rcode
import dns.rrset

from dns_relay import DNSRelay


class DNSHTTPSAgeTests(unittest.IsolatedAsyncioTestCase):
    async def upstream(self, query, age=None):
        async def handler(request):
            incoming = dns.message.from_wire(await request.read())
            answer = dns.message.make_response(incoming)
            answer.answer.append(dns.rrset.from_text(incoming.question[0].name, 600, 'IN', 'A', '192.0.2.1'))
            answer.authority.append(dns.rrset.from_text('example.', 400, 'IN', 'NS', 'ns.example.'))
            answer.additional.append(dns.rrset.from_text('ns.example.', 100, 'IN', 'A', '192.0.2.2'))
            headers = {} if age is None else {'Age': age}
            return web.Response(body=answer.to_wire(), headers=headers, content_type='application/dns-message')
        app = web.Application()
        app.router.add_post('/dns-query', handler)
        server = TestServer(app)
        await server.start_server()
        return server

    async def test_age_reduces_all_rrsets_before_reply_and_cache(self):
        query = dns.message.make_query('aged.example.', 'A')
        server = await self.upstream(query, '50')
        relay = DNSRelay(servers=('192.0.2.53',), doh_servers=(str(server.make_url('/dns-query')),))
        try:
            with patch('dns_relay.dns.asyncquery.udp', AsyncMock(side_effect=OSError('down'))):
                response, state = await relay.resolve(query)
                self.assertEqual(state, 'miss')
                self.assertEqual([s[0].ttl for s in (response.answer, response.authority, response.additional)], [550, 350, 50])
                cached, state = await relay.resolve(query)
                self.assertEqual(state, 'hit')
                self.assertLessEqual(cached.answer[0].ttl, 50)
                self.assertLessEqual(cached.additional[0].ttl, 50)
        finally:
            await relay.close()
            await server.close()

    async def test_stale_age_never_creates_a_fresh_dns_cache_entry(self):
        query = dns.message.make_query('stale.example.', 'A')
        server = await self.upstream(query, '2147483648')
        relay = DNSRelay(servers=('192.0.2.53',), doh_servers=(str(server.make_url('/dns-query')),))
        try:
            with patch('dns_relay.dns.asyncquery.udp', AsyncMock(side_effect=OSError('down'))):
                response, _ = await relay.resolve(query)
                self.assertEqual(response.answer[0].ttl, 0)
                self.assertFalse(relay.cache)
        finally:
            await relay.close()
            await server.close()

    async def test_absent_age_preserves_upstream_ttl(self):
        query = dns.message.make_query('fresh.example.', 'A')
        server = await self.upstream(query)
        relay = DNSRelay()
        try:
            response = await relay.exchange_https(query, str(server.make_url('/dns-query')))
            self.assertEqual(response.answer[0].ttl, 600)
        finally:
            await relay.close()
            await server.close()

    async def test_invalid_age_is_rejected_instead_of_treated_as_fresh(self):
        query = dns.message.make_query('invalid.example.', 'A')
        for age in ('-1', '+1', '1.5', 'garbage', '1, 2', ''):
            with self.subTest(age=age):
                server = await self.upstream(query, age)
                relay = DNSRelay()
                try:
                    with self.assertRaises(ValueError):
                        await relay.exchange_https(query, str(server.make_url('/dns-query')))
                finally:
                    await relay.close()
                    await server.close()

    async def test_negative_soa_minimum_is_aged_before_negative_cache(self):
        query = dns.message.make_query('missing.example.', 'A')
        async def handler(request):
            incoming = dns.message.from_wire(await request.read())
            answer = dns.message.make_response(incoming)
            answer.set_rcode(dns.rcode.NXDOMAIN)
            answer.authority.append(dns.rrset.from_text('example.', 400, 'IN', 'SOA',
                'ns.example. hostmaster.example. 1 3600 600 86400 60'))
            return web.Response(body=answer.to_wire(), headers={'Age': '50'}, content_type='application/dns-message')
        app = web.Application()
        app.router.add_post('/dns-query', handler)
        relay = DNSRelay()
        async with TestServer(app) as server:
            try:
                response = await relay.exchange_https(query, str(server.make_url('/dns-query')))
                self.assertEqual(response.authority[0].ttl, 10)
                self.assertEqual(DNSRelay.lifetime(response), 10)
                self.assertEqual(response.authority[0][0].minimum, 60)
            finally:
                await relay.close()

    async def test_oversized_age_saturates_and_duplicate_age_is_rejected(self):
        query = dns.message.make_query('large-age.example.', 'A')
        answer = dns.message.make_response(query)
        answer.answer.append(dns.rrset.from_text(query.question[0].name, 600, 'IN', 'A', '192.0.2.1'))
        async def handler(request):
            headers = [('Age', '9' * 5000)] if request.path == '/large' else [('Age', '5'), ('Age', '10')]
            return web.Response(body=answer.to_wire(), headers=headers, content_type='application/dns-message')
        app = web.Application()
        app.router.add_post('/{mode}', handler)
        relay = DNSRelay()
        async with TestServer(app) as server:
            try:
                response = await relay.exchange_https(query, str(server.make_url('/large')))
                self.assertEqual(response.answer[0].ttl, 0)
                with self.assertRaises(ValueError):
                    await relay.exchange_https(query, str(server.make_url('/duplicate')))
            finally:
                await relay.close()


if __name__ == '__main__':
    unittest.main()

