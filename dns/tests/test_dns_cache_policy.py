"""HTTP cache policy for zero-TTL and error DNS answers."""

import base64
import unittest
from unittest.mock import AsyncMock, patch

import dns.message
import dns.rcode
import dns.rrset
from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer

import mock_server as server


class DNSCachePolicyTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        app = web.Application()
        app.router.add_get("/dns-query", server.handle_doh)
        app.router.add_post("/dns-query", server.handle_doh)
        self.client = TestClient(TestServer(app))
        await self.client.start_server()

    async def asyncTearDown(self):
        await self.client.close()

    async def test_forwarded_zero_ttl_get_is_no_store(self):
        query = dns.message.make_query("zero-ttl.example.", "A")
        answer = dns.message.make_response(query)
        answer.answer.append(
            dns.rrset.from_text("zero-ttl.example.", 0, "IN", "A", "192.0.2.9")
        )
        token = base64.urlsafe_b64encode(query.to_wire()).rstrip(b"=").decode()
        with patch.object(
            server.DNS_RELAY, "resolve", AsyncMock(return_value=(answer, "miss"))
        ):
            response = await self.client.get("/dns-query", params={"dns": token})
            await response.read()
        self.assertEqual(response.status, 200)
        self.assertEqual(response.headers.get("Cache-Control"), "no-store")

    async def test_servfail_get_is_no_store(self):
        query = dns.message.make_query("failure.example.", "A")
        answer = dns.message.make_response(query)
        answer.set_rcode(dns.rcode.SERVFAIL)
        token = base64.urlsafe_b64encode(query.to_wire()).rstrip(b"=").decode()
        with patch.object(
            server.DNS_RELAY, "resolve", AsyncMock(return_value=(answer, "busy"))
        ):
            response = await self.client.get("/dns-query", params={"dns": token})
            await response.read()
        self.assertEqual(response.status, 200)
        self.assertEqual(response.headers.get("Cache-Control"), "no-store")


if __name__ == "__main__":
    unittest.main()
