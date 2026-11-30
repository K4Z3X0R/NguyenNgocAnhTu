# November mature DNS candidate review

This is a bounded, read-only review of mature DNS repositories that appeared in the November discovery set. GitHub metadata, SPDX license fields, dated November 2026 commits, and selected commit diffs were inspected. Source was not executed or copied into production.

| Repository | License | November evidence | Decision |
|---|---|---|---|
| AdguardTeam/dnsproxy | Apache-2.0 | Commit `bc7deff9ce8aec3a197ee7518dcf8e58e58c3e21` adds an explicit TLS handshake timeout to DoH transport and a hung-handshake regression. | Integrated independently as explicit aiohttp total/connect/socket-connect/TLS-handshake/read budgets. |
| mokeyish/smartdns-rs | GPL-3.0 | Commit `2ff10f0d5e47ad5d534eeb12531db632bb5e12b0` processes pipelined TCP queries concurrently and flushes in-flight answers after half-close. | Reviewed; not integrated because the iOS profile speaks DoH and the current TCP path is a per-query fallback. |
| CZ-NIC/knot-resolver | NOASSERTION in GitHub metadata | Commit `95011436e1d00383c341d12a5ef754d7870cdf1b` fixes LMDB cache preallocation sizing and RPZ canonicalization. | Reviewed; current relay uses a bounded in-memory cache and does not use LMDB/RPZ. |
| relekang/coredns-blocklist | license field absent | November dependency/security update `cac46f56baa9baea3dddcf5c43473023c1d95711`. | No new DNS behavior identified in the inspected commit; no integration. |
| AdguardTeam/AdGuardHome | GPL-3.0 | November service-group/hostlist registry work. | UI/hostlist metadata rather than a safe drop-in for the existing relay; no source copied. |
| pi-hole/FTL | NOASSERTION in GitHub metadata | November release and dnsmasq/FTL changes. | Full resolver stack and local database contract; no source copied. |
| DNSCrypt/doh-server | MIT | November certificate pinning documentation update. | Documentation/provisioning guidance only; existing profile/TLS identity preserved. |
| pymumu/smartdns | GPL-3.0 | November commits `1006f640` and `2d765e07` fix serve-expired global disable and nftset timeout handling; `591c44d9` fixes cached target address replacement. | Reviewed; stale-answer mode and kernel nftset side effects are excluded; current service keeps honest failure and no kernel-set mutation. |

The integrated timeout change is independently implemented in `dns/dns_relay.py` and covered by `dns/tests/test_dns_https_fallback.py`. It preserves verified TLS, literal-IP endpoints, no cookies, no inherited proxy environment, no redirects, response media/wire/query checks, and honest SERVFAIL fallback.

The current router also returns `Cache-Control: no-store` for forwarded zero-TTL and SERVFAIL GET responses, matching the reviewed Blocky max-age-zero behavior. An explicit regression now covers zero-TTL; the focused cache-policy suite passes 7 tests.

Verification for this continuation:

- Local suite: 124 tests, 1 skipped, OK.
- Cache-policy targeted suite: 7 tests, OK.
- DoH fallback targeted suite: 6 tests, OK.
- VPS production remains on relay SHA-256 `fcbca528e7042951a151cdf4445d1cb01316aa1fea4ffd8ee50314f3d4fd92fc`; the cache-policy change is a regression test only and does not alter runtime code.
- Rollback backup for the preceding runtime deployment: `/var/backups/kazelab-dns/research-transport-20261130T034842Z`.
- Canonical profile remains 9,873 bytes with SHA-256 `5a460cc628c0009960dd6afdf904bb1bd50ef8c5891b913e9161979e5c65e9a2`.

This candidate review is evidence for a bounded subset of the 1,969 November discovery results. It does not claim all repositories or all dynamic behavior were semantically reconstructed.
