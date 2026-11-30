# DoH client limiter review

The November review of `dengyie/cf-doh` commit `main` (source tree SHA-256
`c8992d55a639992bb1349d6caafbcbeab81dcf00814f812ad227ce49fa4669e5`) used REA
on ten JavaScript source files: 7,378 AST nodes, 103 findings, and zero parse
failures. Its `src/ratelimit.js` implements a per-IP connection cap, a token
bucket, idle pruning, and a maximum tracked-IP map. The source was analyzed as
inert data and was not copied or executed.

The compatible behavior was independently implemented at the existing aiohttp
DoH boundary in `mock_server.py` as `DoHClientLimiter`:

- 16 concurrent requests per client address;
- 50 tokens per second with bounded refill;
- at most 4,096 tracked clients and 120-second idle pruning;
- HTTP 429 with `Retry-After: 1` and `Cache-Control: no-store` on admission
  failure;
- only the reverse-proxy client address and bounded counters are retained;
  query names, transaction IDs, headers, credentials, and account data are not
  stored.

The client address comes from nginx's overwritten `X-Real-IP` header, with the
aiohttp remote address as fallback. The limiter wraps the complete request and
always releases its concurrency slot in `finally`, including malformed DNS,
upstream failure, cancellation, and normal responses.

## Verification

- Limiter unit tests: 3 passed.
- DoH protocol/cache regression tests after integration: 16 passed.
- Full workspace suite: 128 passed, 1 skipped.
- Production deployment: `mock_server.py` SHA-256
  `332613efe7c4907aec64506a97f2b2fc41ca6f1e5749f208886d76fd83315051`.
- Public burst probe: 80 concurrent requests from one source produced 429
  admissions while successful requests remained valid; connector saturation
  also produced expected client-side connection errors.
- Public DoH smoke: HTTP 200, `application/dns-message`, `NOERROR`, matching
  client transaction ID.
- Canonical profile remained unchanged: 9,873 bytes,
  SHA-256 `5a460cc628c0009960dd6afdf904bb1bd50ef8c5891b913e9161979e5c65e9a2`.

Rollback is retained on the VPS under the timestamped
`/var/backups/kazelab-dns/cf-doh-limiter-*/mock_server.py` directory.

The other reviewed CfDoH behaviors remain excluded: Cloudflare Worker/DoT
deployment, ECS rewriting, remote rule fetches, public JSON API, and upstream
concurrent racing require a different deployment or privacy contract. Existing
cache, wire-size, TLS, honest failure, and pending-capacity controls remain the
authoritative behavior for this service.

