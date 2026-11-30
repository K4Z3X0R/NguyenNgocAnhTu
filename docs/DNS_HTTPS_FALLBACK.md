# Verified HTTPS fallback for DNS forwarding

When both configured UDP/TCP resolvers fail, DNSRelay now tries Cloudflare and Google DoH over HTTPS to literal IP addresses. Normal UDP/TCP success returns before any HTTPS request. Literal-IP HTTPS avoids bootstrap DNS during an outage and still verifies the public IP certificate. No certificate bypass or new trust root is added.

Fallback uses a separate pooled aiohttp session (8 connections, 2-second total timeout per request, no cookies or environment proxies), disables redirects, sends only DNS wire headers/body, bounds decoded DNS replies to 65,535 bytes and verifies the response question/transaction. Truncated/SERVFAIL/REFUSED replies are not accepted. All transport failures still yield honest SERVFAIL. Existing cache/coalescing/inflight controls also bound fallback work; cleanup closes the session.

Six regressions cover last-resort routing, no fallback on primary success, genuine SERVFAIL on failure, question mismatch, real HTTP media/wire-size parsing, and rejection of an untrusted TLS peer. The VPS-runtime suite passed 108 tests plus stage and public smoke. Both literal-IP endpoints were probed with real TLS verification. A synthetic unavailable-UDP call through the deployed module returned a genuine DoH answer then a cache hit, without changing host firewall rules. Canonical profile bytes remain unchanged.

RFC 8484 Age handling is now covered by six additional actual-HTTP regressions and 114 passing VPS-runtime tests. The upstream HTTP Age is subtracted before DNS reply/cache insertion, including negative SOA lifetime. Malformed/duplicate values are rejected and oversized decimal values saturate safely. See [DNS_HTTPS_AGE.md](DNS_HTTPS_AGE.md).

This implements a transport fallback idea found in the reviewed AdGuard/DoH infrastructure sources. No third-party source code was copied. HTTPS can itself fail; this does not promise universal availability or provide DNSSEC cryptographic validation.
