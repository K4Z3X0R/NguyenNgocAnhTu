# DNS TTLs after HTTP caching

The HTTPS fallback accounts for the upstream HTTP `Age` header before serving or caching the DNS reply, as required by [RFC 8484 section 5.1](https://www.rfc-editor.org/rfc/rfc8484#section-5.1). For example, an answer with TTL 600 and `Age: 250` has at most 350 seconds remaining.

Age is subtracted from every RRset in Answer, Authority and Additional, with a floor of zero. For a negative answer, the SOA TTL is first bounded by SOA.MINIMUM, so an old NXDOMAIN response cannot gain a fresh negative cache lifetime. An absent Age preserves the wire TTL. Malformed or duplicate Age values are rejected; oversized decimal values saturate beyond all DNS TTLs without an unbounded integer conversion. Age adjustments are refused for TSIG messages because rewriting an authenticated message would invalidate it. DNSSEC RDATA and existing signature-expiry guards remain intact; this relay does not cryptographically validate DNSSEC.

Six actual-HTTP regressions cover positive and negative aging, cache insertion/hits, expired answers, absent/invalid/duplicate headers and a 5,000-digit Age. The pre-fix suite reproduced stale-TTL failures. The final VPS staging suite passed 114 tests plus a real staged backend smoke. Deployment also passed loopback/public smoke and preserved the canonical profile bytes.

The change applies to the existing last-resort HTTPS upstream path. It adds no listener, trust root, account or subscription mutation. Physical iPhone playback and the remaining source-review gaps are separate acceptance items.
