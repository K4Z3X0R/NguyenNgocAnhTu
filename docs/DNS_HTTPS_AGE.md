# DNS HTTPS upstream freshness and handshake bounds

The HTTPS fallback accounts for the upstream HTTP `Age` header before serving or caching the DNS reply, as required by [RFC 8484 section 5.1](https://www.rfc-editor.org/rfc/rfc8484#section-5.1). For example, an answer with TTL 600 and `Age: 250` has at most 350 seconds remaining.

Age is subtracted from every RRset in Answer, Authority and Additional, with a floor of zero. For a negative answer, the SOA TTL is first bounded by SOA.MINIMUM, so an old NXDOMAIN response cannot gain a fresh negative cache lifetime. An absent Age preserves the wire TTL. Malformed or duplicate Age values are rejected; oversized decimal values saturate beyond all DNS TTLs without an unbounded integer conversion. Age adjustments are refused for TSIG messages because rewriting an authenticated message would invalidate it. DNSSEC RDATA and existing signature-expiry guards remain intact; this relay does not cryptographically validate DNSSEC.

The DoH fallback also sets explicit 2-second total, connection, socket-connect/TLS-handshake, and socket-read budgets. This follows the reviewed November `AdguardTeam/dnsproxy` change at commit `bc7deff9ce8aec3a197ee7518dcf8e58e58c3e21`, which added a TLS handshake timeout to its upstream transport. The implementation is independent and keeps the existing verified TLS, literal-IP, no-cookie, no-proxy, no-redirect contract.

Six actual-HTTP regressions cover positive and negative aging, cache insertion/hits, expired answers, absent/invalid/duplicate headers and a 5,000-digit Age. The fallback suite now also asserts each timeout field. The full local suite passed 123 tests with one skip after the timeout change; staged loopback/public smoke passed before deployment. Deployment created rollback backup `/var/backups/kazelab-dns/research-transport-20261130T034842Z`; the canonical profile bytes remained unchanged.

The change applies to the existing last-resort HTTPS upstream path. It adds no listener, trust root, account or subscription mutation. Physical iPhone playback and the remaining source-review gaps are separate acceptance items.
