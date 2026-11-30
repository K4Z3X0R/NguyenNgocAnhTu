import asyncio
import time
import unittest
from unittest.mock import AsyncMock, patch

import dns.message
import dns.rrset

from dns_relay import DNSRelay


class DNSPrefetchTests(unittest.IsolatedAsyncioTestCase):
    def answer(self, query, ttl=30, address='192.0.2.10'):
        response = dns.message.make_response(query)
        response.answer.append(dns.rrset.from_text(query.question[0].name, ttl, 'IN', 'A', address))
        return response

    async def test_nearly_expired_hit_schedules_one_bounded_refresh(self):
        query = dns.message.make_query('prefetch.example.', 'A')
        relay = DNSRelay(servers=('192.0.2.53',), prefetch_trigger=10, prefetch_capacity=1)
        fresh = self.answer(query, 60, '192.0.2.11')
        try:
            with patch.object(relay, 'exchange', AsyncMock(return_value=fresh)) as exchange:
                key = relay.key(query)
                wire = self.answer(query, 30).to_wire()
                now = time.monotonic()
                relay.cache[key] = (now - 26, now + 5, wire)
                relay.cache_bytes = len(key) + len(wire) + 256
                response, state = await relay.resolve(query)
                self.assertEqual(state, 'hit')
                self.assertEqual(response.answer[0][0].address, '192.0.2.10')
                await asyncio.sleep(0.02)
                self.assertEqual(exchange.await_count, 1)
                self.assertEqual(relay.prefetching, set())
                cached, cached_state = await relay.resolve(query)
                self.assertEqual(cached_state, 'hit')
                self.assertEqual(cached.answer[0][0].address, '192.0.2.11')
        finally:
            await relay.close()

    async def test_prefetch_is_not_started_when_entry_has_long_lifetime(self):
        query = dns.message.make_query('stable.example.', 'A')
        relay = DNSRelay(prefetch_trigger=10)
        try:
            with patch.object(relay, 'exchange', AsyncMock()) as exchange:
                key = relay.key(query)
                wire = self.answer(query, 30).to_wire()
                now = time.monotonic()
                relay.cache[key] = (now, now + 20, wire)
                relay.cache_bytes = len(key) + len(wire) + 256
                response, state = await relay.resolve(query)
                await asyncio.sleep(0.01)
                self.assertEqual(state, 'hit')
                self.assertEqual(exchange.await_count, 0)
        finally:
            await relay.close()

    async def test_prefetch_capacity_bounds_background_refreshes(self):
        relay = DNSRelay(prefetch_trigger=10, prefetch_capacity=1)
        queries = [dns.message.make_query(f'cap{i}.example.', 'A') for i in range(3)]
        gate = asyncio.Event()
        async def blocked(query):
            await gate.wait()
            return self.answer(query, 30)
        try:
            with patch.object(relay, 'exchange', AsyncMock(side_effect=blocked)) as exchange:
                now = time.monotonic()
                for query in queries:
                    key = relay.key(query); wire = self.answer(query, 30).to_wire()
                    relay.cache[key] = (now - 26, now + 5, wire)
                    relay.cache_bytes += len(key) + len(wire) + 256
                for query in queries:
                    await relay.resolve(query)
                await asyncio.sleep(0)
                self.assertEqual(exchange.await_count, 1)
                self.assertEqual(len(relay.prefetching), 1)
                gate.set()
                await asyncio.sleep(0.02)
        finally:
            await relay.close()

    async def test_failed_refresh_keeps_live_entry_and_does_not_retry_per_hit(self):
        query = dns.message.make_query('failed-refresh.example.', 'A')
        relay = DNSRelay()
        key = relay.key(query); wire = self.answer(query, 60).to_wire()
        now = time.monotonic()
        relay.cache[key] = (now - 26, now + 5, wire)
        relay.cache_bytes = len(key) + len(wire) + 256
        try:
            with patch.object(relay, 'exchange', AsyncMock(side_effect=RuntimeError('fixture'))) as exchange:
                await relay.resolve(query)
                await asyncio.sleep(0.01)
                response, state = await relay.resolve(query)
                await asyncio.sleep(0.01)
                self.assertEqual(exchange.await_count, 1)
                self.assertEqual(state, 'hit')
                self.assertTrue(response.answer)
                self.assertIn(key, relay.prefetch_attempted)
                relay.discard(key)
                self.assertNotIn(key, relay.prefetch_attempted)
        finally:
            await relay.close()

    async def test_short_original_ttl_and_disabled_prefetch_do_not_refresh(self):
        for trigger, original_lifetime in [(10, 5), (0, 60)]:
            relay = DNSRelay(prefetch_trigger=trigger)
            query = dns.message.make_query('short.example.', 'A')
            key = relay.key(query); wire = self.answer(query, 60).to_wire()
            now = time.monotonic()
            relay.cache[key] = (now + 5 - original_lifetime, now + 5, wire)
            relay.cache_bytes = len(key) + len(wire) + 256
            try:
                with patch.object(relay, 'exchange', AsyncMock()) as exchange:
                    await relay.resolve(query)
                    await asyncio.sleep(0.01)
                    exchange.assert_not_awaited()
            finally:
                await relay.close()

    async def test_expired_entry_joins_refresh_and_restores_callers_id(self):
        relay = DNSRelay()
        query = dns.message.make_query('join.example.', 'A')
        key = relay.key(query); wire = self.answer(query, 60).to_wire()
        now = time.monotonic()
        relay.cache[key] = (now - 56, now + 4, wire)
        relay.cache_bytes = len(key) + len(wire) + 256
        gate = asyncio.Event()
        async def refresh(q):
            await gate.wait()
            return self.answer(q, 60, '192.0.2.99')
        try:
            with patch.object(relay, 'exchange', AsyncMock(side_effect=refresh)) as exchange:
                await relay.resolve(query)
                await asyncio.sleep(0)
                inserted, _, cached_wire = relay.cache[key]
                relay.cache[key] = (inserted, time.monotonic() - 1, cached_wire)
                second = dns.message.from_wire(query.to_wire())
                second.id = (query.id + 1) % 65536
                waiting = asyncio.create_task(relay.resolve(second))
                await asyncio.sleep(0)
                self.assertFalse(waiting.done())
                gate.set()
                response, state = await waiting
                self.assertEqual(state, 'coalesced')
                self.assertEqual(response.id, second.id)
                self.assertEqual(response.answer[0][0].address, '192.0.2.99')
                self.assertEqual(exchange.await_count, 1)
        finally:
            await relay.close()

    async def test_shutdown_cancels_refresh_and_releases_pending_capacity(self):
        relay = DNSRelay()
        query = dns.message.make_query('shutdown.example.', 'A')
        key = relay.key(query); wire = self.answer(query, 60).to_wire()
        now = time.monotonic()
        relay.cache[key] = (now - 56, now + 4, wire)
        relay.cache_bytes = len(key) + len(wire) + 256
        started = asyncio.Event()
        async def refresh(q):
            started.set()
            await asyncio.Event().wait()
        with patch.object(relay, 'exchange', AsyncMock(side_effect=refresh)):
            await relay.resolve(query)
            await started.wait()
            await relay.close()
        self.assertFalse(relay.pending)
        self.assertFalse(relay.prefetching)

    async def test_refresh_servfail_retains_original_live_answer(self):
        relay = DNSRelay()
        query = dns.message.make_query('servfail.example.', 'A')
        key = relay.key(query); wire = self.answer(query, 60).to_wire()
        now = time.monotonic()
        relay.cache[key] = (now - 56, now + 4, wire)
        relay.cache_bytes = len(key) + len(wire) + 256
        failed = dns.message.make_response(query)
        failed.set_rcode(2)
        try:
            with patch.object(relay, 'exchange', AsyncMock(return_value=failed)) as exchange:
                response, state = await relay.resolve(query)
                await asyncio.sleep(0.01)
                response, state = await relay.resolve(query)
                self.assertEqual(response.answer[0][0].address, '192.0.2.10')
                self.assertEqual(state, 'hit')
                self.assertEqual(exchange.await_count, 1)
        finally:
            await relay.close()


if __name__ == '__main__':
    unittest.main()
