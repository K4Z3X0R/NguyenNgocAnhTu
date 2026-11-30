# Sinkhole safety review

The November follow-up reviewed three additional blocklist-oriented candidates:

- `DEVOLOPER-1/technitium-blocklist` (`main`): its builder normalizes domains,
  rejects hazardous entries, protects critical suffixes, applies an allowlist,
  and compacts only parent-subsumed entries. Its source catalogue contains many
  remote feeds, including optional and retired feeds, so the feeds were not
  imported into the live service.
- `Luzifer/named-blacklist` (`master`): its generator supports blacklist and
  whitelist providers and `min_matches` consensus thresholds before emitting a
  BIND RPZ. It targets BIND/RPZ, not the current aiohttp DoH service; the
  consensus design was recorded but no remote provider data was copied.
- `dibdot/DoH-IP-blocklists` (`master`): it publishes regularly regenerated
  public DoH domain/IP inventories. Those domains identify resolvers rather than
  ad or malware hosts, and blocking them would interfere with encrypted DNS, so
  they were excluded.

The compatible part was independently implemented as
`sinkhole_safety.validated_sinkhole_domains`. It protects the existing local,
manually reviewed ad suffix set by dropping bare TLDs, RFC special-use names,
empty labels, malformed hyphen labels and duplicates. It does not fetch feeds,
change the existing reviewed suffixes, or broaden sinkhole behavior.

The module is applied at server startup before `is_domain_match` is used. A
future local edit that accidentally adds `com`, `net`, `localhost`, `bad..label`
or `-bad.example` therefore cannot turn into a global NXDOMAIN rule.

Verification:

- Safety/protocol/limiter focused tests: 12 passed.
- Full workspace suite after integration: 131 passed, 1 skipped.
- Production `mock_server.py` SHA-256:
  `2a17e26cd640f5b44ae4395791a9d3ea1b3a560d8b2899316a9489fc1b70a6b8`.
- Production `sinkhole_safety.py` SHA-256:
  `9e26e73495194ac4ed24de865b80d28e367fac0b71353b505ce8ff5fb9bc4e97`.
- Live DoH normal query: HTTP 200, `NOERROR`, matching transaction ID.
- Live reviewed ad suffix: HTTP 200 DNS response with `NXDOMAIN` and SOA.
- Canonical profile remained 9,873 bytes with SHA-256
  `5a460cc628c0009960dd6afdf904bb1bd50ef8c5891b913e9161979e5c65e9a2`.
- Nginx syntax and all three services remained healthy.

The timestamped pre-change module is retained under
`/var/backups/kazelab-dns/sinkhole-safety-module-*/` on the VPS.

