"""A forwarding cache must not extend the observed DNSSEC signature lifetime."""
import unittest
from unittest.mock import AsyncMock, patch

import dns.message
import dns.rrset

from dns_relay import DNSRelay


def signed_answer(query, expiration=1100, original_ttl=300):
    response = dns.message.make_response(query)
    response.answer.append(dns.rrset.from_text('signed.example.', 300, 'IN', 'A', '192.0.2.1'))
    response.answer.append(dns.rrset.from_text('signed.example.', 300, 'IN', 'RRSIG',
        f'A 8 2 {original_ttl} {expiration} 900 12345 example. AA=='))
    return response


class SignatureCacheTests(unittest.IsolatedAsyncioTestCase):
    async def test_signature_expiry_caps_cache_lifetime(self):
        query = dns.message.make_query('signed.example', 'A', want_dnssec=True)
        with patch('dns_relay.time.time', return_value=1000):
            self.assertEqual(DNSRelay.lifetime(signed_answer(query, expiration=1005)), 5)

    async def test_signature_original_ttl_caps_cache_lifetime(self):
        query = dns.message.make_query('signed.example', 'A', want_dnssec=True)
        with patch('dns_relay.time.time', return_value=1000):
            self.assertEqual(DNSRelay.lifetime(signed_answer(query, original_ttl=8)), 8)

    async def test_expired_signature_is_forwarded_without_retention(self):
        query = dns.message.make_query('signed.example', 'A', want_dnssec=True)
        relay = DNSRelay()
        relay.exchange = AsyncMock(return_value=signed_answer(query, expiration=999))
        with patch('dns_relay.time.time', return_value=1000):
            response, _ = await relay.resolve(query)
            await relay.resolve(query)
        self.assertTrue(query.is_response(response))
        self.assertFalse(relay.cache)
        self.assertEqual(relay.exchange.await_count, 2)

    async def test_wall_clock_jump_expires_signature_before_monotonic_ttl(self):
        query = dns.message.make_query('signed.example', 'A', want_dnssec=True)
        relay = DNSRelay()
        relay.exchange = AsyncMock(return_value=signed_answer(query, expiration=1100))
        with patch('dns_relay.time.time', return_value=1000):
            await relay.resolve(query)
        with patch('dns_relay.time.time', return_value=1101):
            _, state = await relay.resolve(query)
        self.assertEqual(state, 'miss')
        self.assertFalse(relay.cache)

    async def test_cached_rr_ttls_do_not_outlive_signature_window(self):
        query = dns.message.make_query('signed.example', 'A', want_dnssec=True)
        relay = DNSRelay()
        relay.exchange = AsyncMock(return_value=signed_answer(query, expiration=1005))
        with patch('dns_relay.time.time', return_value=1000):
            await relay.resolve(query)
            response, state = await relay.resolve(query)
        self.assertEqual(state, 'hit')
        self.assertLessEqual(response.answer[0].ttl, 5)
        self.assertLessEqual(response.answer[1].ttl, 5)

if __name__ == '__main__':
    unittest.main()
