"""Bounded, TTL-aware forwarding cache for the existing DoH handler."""
import asyncio
import math
import secrets
import time
from collections import OrderedDict

import dns.asyncquery
import dns.exception
import dns.flags
import dns.message
import dns.rcode
import dns.rdatatype
from aiohttp import ClientError, ClientSession, ClientTimeout, DummyCookieJar, TCPConnector


class DNSRelay:
    def __init__(self, servers=("1.1.1.1", "8.8.8.8"), capacity=4096,
                 byte_capacity=8 * 1024 * 1024, pending_capacity=128,
                 doh_servers=("https://1.1.1.1/dns-query", "https://8.8.8.8/dns-query"),
                 prefetch_trigger=10, prefetch_capacity=4):
        self.servers = servers
        self.doh_servers = tuple(doh_servers)
        self.doh_session = None
        self.capacity = capacity
        self.byte_capacity = byte_capacity
        self.pending_capacity = min(capacity, pending_capacity)
        self.prefetch_trigger = max(0, int(prefetch_trigger))
        self.prefetch_capacity = max(0, min(int(prefetch_capacity), self.pending_capacity))
        self.prefetching = set()
        self.prefetch_attempted = set()
        self.cache_bytes = 0
        self.cache = OrderedDict()
        self.pending = {}

    def discard(self, key):
        self.prefetch_attempted.discard(key)
        entry = self.cache.pop(key, None)
        if entry is not None:
            self.cache_bytes -= len(key) + len(entry[2]) + 256

    @staticmethod
    def key(query):
        # Preserve flags, question case, class, EDNS DO/ECS/cookies and options.
        # Only the transaction ID is shared; it is restored per caller below.
        wire = query.to_wire()
        return b"\x00\x00" + wire[2:]

    @staticmethod
    def lifetime(response):
        if response.flags & dns.flags.TC or response.rcode() not in (dns.rcode.NOERROR, dns.rcode.NXDOMAIN):
            return 0
        records = [rr for section in (response.answer, response.authority, response.additional) for rr in section]
        ttls = [rr.ttl for rr in records]
        has_answer = any(rr.rdtype == response.question[0].rdtype for rr in response.answer)
        if response.rcode() == dns.rcode.NXDOMAIN or not has_answer:
            soa = [min(rr.ttl, item.minimum) for rr in response.authority
                   if rr.rdtype == dns.rdatatype.SOA for item in rr]
            # Never cache empty synthetic negatives without an authoritative SOA.
            if not soa:
                return 0
            ttls.extend(soa)
        lifetime = min([300] + ttls) if ttls else 0
        # A DNSSEC signature can expire before the RR TTL.  The forwarding
        # cache does not validate DNSSEC, but it must never serve a signed
        # answer beyond the signature's advertised validity window.
        now = int(time.time())
        for section in (response.answer, response.authority, response.additional):
            for rrset in section:
                if rrset.rdtype != dns.rdatatype.RRSIG:
                    continue
                for rdata in rrset:
                    remaining = int(rdata.expiration) - now
                    lifetime = min(lifetime, remaining, int(rdata.original_ttl))
        return max(0, lifetime)

    async def exchange(self, query):
        # Give each non-TSIG upstream exchange an unpredictable transaction ID,
        # then restore the client's ID before returning the validated response.
        # This prevents cross-request ID reuse while preserving RFC response
        # semantics at the DoH boundary. Signed TSIG messages are left intact.
        upstream_query = query
        if not query.had_tsig:
            upstream_query = dns.message.from_wire(query.to_wire())
            upstream_query.id = secrets.randbits(16)
            while upstream_query.id == query.id:
                upstream_query.id = secrets.randbits(16)
        for server in self.servers:
            try:
                response = await dns.asyncquery.udp(upstream_query, server, timeout=1.0)
                if response.flags & dns.flags.TC:
                    response = await dns.asyncquery.tcp(upstream_query, server, timeout=1.5)
                if not upstream_query.is_response(response):
                    continue
                if response.rcode() in (dns.rcode.SERVFAIL, dns.rcode.REFUSED):
                    continue
                response.id = query.id
                return response
            except (OSError, EOFError, dns.exception.DNSException):
                continue
        # Literal-IP HTTPS avoids a bootstrap DNS dependency during an outage.
        # Public IP certificate identities are still verified, with no cookies,
        # redirects, inherited request headers or environment proxy settings.
        for endpoint in self.doh_servers:
            try:
                response = await self.exchange_https(upstream_query, endpoint)
                if not upstream_query.is_response(response):
                    continue
                if response.flags & dns.flags.TC:
                    continue
                if response.rcode() in (dns.rcode.SERVFAIL, dns.rcode.REFUSED):
                    continue
                response.id = query.id
                return response
            except (OSError, EOFError, ValueError, ClientError, dns.exception.DNSException):
                continue
        response = dns.message.make_response(query)
        response.set_rcode(dns.rcode.SERVFAIL)
        return response

    async def exchange_https(self, query, endpoint):
        if self.doh_session is None or self.doh_session.closed:
            self.doh_session = ClientSession(
                connector=TCPConnector(ssl=True, limit=8, limit_per_host=8),
                cookie_jar=DummyCookieJar(),
                # Bound connection/TLS establishment separately from response
                # reads. A peer that accepts TCP but stalls during the TLS
                # handshake must not consume the whole upstream budget.
                timeout=ClientTimeout(total=2.0, connect=2.0, sock_connect=2.0,
                                      sock_read=2.0),
                trust_env=False,
            )
        async with self.doh_session.post(
            endpoint, data=query.to_wire(), allow_redirects=False,
            headers={"Content-Type": "application/dns-message", "Accept": "application/dns-message"},
        ) as result:
            if result.status != 200 or result.content_type != 'application/dns-message':
                raise ValueError('Invalid DoH response')
            ages = result.headers.getall('Age', [])
            age = 0
            if ages:
                if len(ages) != 1 or not ages[0].isascii() or not ages[0].isdigit():
                    raise ValueError('Invalid DoH response age')
                digits = ages[0].lstrip('0') or '0'
                # Saturate beyond every possible wire TTL without converting
                # an arbitrarily long HTTP integer to a Python integer.
                age = 4294967295 if len(digits) > 10 else min(int(digits), 4294967295)
            data = bytearray()
            async for chunk in result.content.iter_chunked(8192):
                if len(data) + len(chunk) > 65535:
                    raise ValueError('DoH response exceeds DNS wire limit')
                data.extend(chunk)
            response = dns.message.from_wire(bytes(data))
            if not query.is_response(response):
                raise ValueError('DoH response does not match query')
            if age:
                if response.had_tsig:
                    raise ValueError('Cannot adjust age of signed DNS message')
                negative = response.rcode() == dns.rcode.NXDOMAIN or not any(
                    rr.rdtype == query.question[0].rdtype for rr in response.answer)
                for section in (response.answer, response.authority, response.additional):
                    for rrset in section:
                        ttl = rrset.ttl
                        if negative and section is response.authority and rrset.rdtype == dns.rdatatype.SOA:
                            ttl = min([ttl] + [item.minimum for item in rrset])
                        rrset.ttl = max(0, ttl - age)
            return response

    async def fill(self, key, query):
        response = await self.exchange(query)
        lifetime = self.lifetime(response)
        if lifetime > 0 and not response.had_tsig:
            now = time.monotonic()
            wire = response.to_wire()
            cost = len(key) + len(wire) + 256
            if cost <= self.byte_capacity:
                self.discard(key)
                self.cache[key] = (now, now + lifetime, wire)
                self.cache_bytes += cost
                self.cache.move_to_end(key)
                while len(self.cache) > self.capacity or self.cache_bytes > self.byte_capacity:
                    self.discard(next(iter(self.cache)))
        return response.to_wire()

    def _schedule_prefetch(self, key, query):
        """Refresh a nearly expired cache entry without unbounded background work."""
        if (self.prefetch_trigger <= 0 or self.prefetch_capacity <= 0 or
                key in self.pending or key in self.prefetch_attempted or
                len(self.prefetching) >= self.prefetch_capacity or
                len(self.pending) >= self.pending_capacity):
            return
        task = asyncio.create_task(self.fill(key, query))
        self.prefetching.add(key)
        self.prefetch_attempted.add(key)
        self.pending[key] = task
        def done(completed):
            self.prefetching.discard(key)
            if self.pending.get(key) is completed:
                self.pending.pop(key, None)
            # Background refreshes have no waiter while the cached answer is
            # still valid. Retrieve failures without leaking query/error data.
            if not completed.cancelled():
                completed.exception()
        task.add_done_callback(done)

    async def resolve(self, query):
        if query.had_tsig:
            return await self.exchange(query), "bypass"
        key = self.key(query)
        entry = self.cache.get(key)
        if entry:
            inserted, expires, wire = entry
            now = time.monotonic()
            if now < expires:
                self.cache.move_to_end(key)
                response = dns.message.from_wire(wire)
                # Recheck absolute signature expiry in case the wall clock
                # advanced while the monotonic cache deadline is still live.
                if self.lifetime(response) > 0:
                    response.id = query.id
                    age = math.ceil(now - inserted)
                    remaining = min(math.floor(expires - now), self.lifetime(response))
                    for section in (response.answer, response.authority, response.additional):
                        for rr in section:
                            rr.ttl = max(0, min(rr.ttl - age, remaining))
                    if (expires - inserted >= 30 and self.prefetch_trigger and remaining > 0 and
                            remaining <= self.prefetch_trigger):
                        self._schedule_prefetch(key, query)
                    return response, "hit"
            self.discard(key)
        task = self.pending.get(key)
        state = "coalesced" if task else "miss"
        if task is None:
            # Bound outstanding work as well as stored cache entries.
            if len(self.pending) >= self.pending_capacity:
                response = dns.message.make_response(query)
                response.set_rcode(dns.rcode.SERVFAIL)
                return response, "busy"
            task = asyncio.create_task(self.fill(key, query))
            self.pending[key] = task
            task.add_done_callback(lambda done: self.pending.pop(key, None))
        wire = await asyncio.shield(task)
        response = dns.message.from_wire(wire)
        response.id = query.id
        return response, state

    async def close(self):
        tasks = list(self.pending.values())
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        if self.doh_session is not None and not self.doh_session.closed:
            await self.doh_session.close()

