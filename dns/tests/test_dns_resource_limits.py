"""Bound real retained wire bytes independently of cache entry count."""
import asyncio
import unittest
from unittest.mock import AsyncMock

import dns.flags
import dns.message
import dns.rcode
import dns.rrset

from dns_relay import DNSRelay


def response_for(query):
    response=dns.message.make_response(query)
    response.answer.append(dns.rrset.from_text(query.question[0].name,60,'IN','TXT','"'+'x'*200+'"'))
    return response


class DNSResourceLimitTests(unittest.IsolatedAsyncioTestCase):
    async def test_large_records_are_evicted_by_bytes_before_entry_limit(self):
        relay=DNSRelay(capacity=100,byte_capacity=1500)
        relay.exchange=AsyncMock(side_effect=response_for)
        for i in range(12):
            await relay.resolve(dns.message.make_query(f'name{i}.example','TXT'))
        self.assertLess(relay.cache_bytes,1501)
        self.assertLess(len(relay.cache),12)
        latest=dns.message.make_query('name11.example','TXT')
        response,state=await relay.resolve(latest)
        self.assertEqual(state,'hit')
        self.assertTrue(latest.is_response(response))

    async def test_uncacheable_oversized_response_still_reaches_caller(self):
        relay=DNSRelay(byte_capacity=64)
        relay.exchange=AsyncMock(side_effect=response_for)
        query=dns.message.make_query('large.example','TXT')
        first,_=await relay.resolve(query)
        second,_=await relay.resolve(query)
        self.assertTrue(query.is_response(first))
        self.assertEqual(first.answer,second.answer)
        self.assertEqual(relay.cache_bytes,0)
        self.assertFalse(relay.cache)
        self.assertEqual(relay.exchange.await_count,2)

    async def test_inflight_limit_is_separate_and_coalesced_queries_still_work(self):
        relay=DNSRelay(capacity=4096,pending_capacity=2)
        release=asyncio.Event()
        async def exchange(query):
            await release.wait()
            return response_for(query)
        relay.exchange=AsyncMock(side_effect=exchange)
        queries=[dns.message.make_query(f'name{i}.example','TXT') for i in range(3)]
        running=[asyncio.create_task(relay.resolve(query)) for query in queries[:2]]
        await asyncio.sleep(.01)
        coalesced=asyncio.create_task(relay.resolve(queries[0]))
        busy,state=await relay.resolve(queries[2])
        self.assertEqual(state,'busy')
        self.assertEqual(busy.rcode(),dns.rcode.SERVFAIL)
        release.set()
        results=await asyncio.gather(*running,coalesced)
        self.assertEqual(results[-1][1],'coalesced')
        self.assertEqual(relay.exchange.await_count,2)
        await relay.close()

    async def test_expiry_releases_accounted_bytes(self):
        import time
        relay=DNSRelay()
        relay.exchange=AsyncMock(side_effect=response_for)
        query=dns.message.make_query('ttl.example','TXT')
        await relay.resolve(query)
        key=relay.key(query)
        inserted,_,wire=relay.cache[key]
        before=relay.cache_bytes
        relay.cache[key]=(inserted,time.monotonic()-1,wire)
        await relay.resolve(query)
        self.assertEqual(relay.cache_bytes,before)


if __name__=='__main__':unittest.main()
