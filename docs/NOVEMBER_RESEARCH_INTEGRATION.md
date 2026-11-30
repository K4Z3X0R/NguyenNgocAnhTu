# November 2026 DNS integration release

This release records the reviewed changes that are actually compatible with the
Singapore DoH service at `nguyenngocanhtu.duckdns.org`. The review covered the
workspace corpus, six supplied mobileconfig files, the supplied `g.txt` checklist,
the pinned GitHub export of `K4Z3X0R/NguyenNgocAnhTu`, and a dated public-repository
search. Source files were treated as untrusted data and were not executed.

## Published artifact

- Profile: [`LocketGold_AnhTu_Ultra_VIP.mobileconfig`](../LocketGold_AnhTu_Ultra_VIP.mobileconfig)
- Endpoint: `https://nguyenngocanhtu.duckdns.org/dns-query`
- Download: `https://nguyenngocanhtu.duckdns.org/LocketGold_AnhTu_Ultra_VIP.mobileconfig`
- SHA-256: `5a460cc628c0009960dd6afdf904bb1bd50ef8c5891b913e9161979e5c65e9a2`
- Size: 9,873 bytes
- Payloads: one `com.apple.dnsSettings.managed` payload and the service CA used by
  the existing deployment. No MDM, account, receipt, or entitlement payload was
  added.

## Integrated and tested

- RFC 8484 GET/POST parsing with strict media type, base64, class, and 65,535-byte
  wire limits, including chunked and compressed request limits.
- Bounded TTL/byte cache and request coalescing with a separate in-flight limit;
  cache entries age their TTLs and oversized replies are never retained.
- Bounded prefetch for eligible cache entries near expiry: at most four
  background refreshes, shared pending capacity, one attempt per entry, and
  preservation of a still-live answer when refresh fails. See
  [DNS_PREFETCH.md](DNS_PREFETCH.md).
- Last-resort HTTPS DoH after UDP/TCP failure, using verified TLS, literal-IP
  endpoints, a bounded shared session and strict response matching. Upstream
  HTTP `Age` reduces DNS record TTLs; malformed/duplicate values are rejected.
  See [DNS_HTTPS_AGE.md](DNS_HTTPS_AGE.md).
- Signed-answer retention is capped by each observed RRSIG expiration and original
  TTL. Cache hits recheck wall-clock expiry and cannot advertise a longer TTL than
  the remaining entry/signature lifetime. Five targeted regressions reproduce the
  old retention error and verify expiry, clock jumps and TTL bounds. This is cache
  hygiene, not DNSSEC cryptographic validation.
- Synthetic ad NXDOMAIN responses with SOA negative-cache semantics and exact
  Locket/Spotify/YouTube routing boundaries.
- Regional Spotify `spclient` recognition while preserving genuine dealer, login,
  CDN, and non-API answers; compressed upstream request normalization and safe
  retry only for read-like metadata requests.
- Bounded image/AI response sizes, bounded photobooth sessions, queue admission,
  cancellation deadlines, EXIF-aware rendering, and failure responses that never
  save a blank successful card.
- Firebase catalog validation and the two distinct festive catalog additions that
  have both mocked dispatch checks and real synthetic-image checks.
- TLS verification for normal upstreams, exact storage-authority allowlisting,
  path-containment checks, public-status privacy reduction, dedicated service-user
  isolation, and canonical CMS/profile verification.
- Bounded DoH client admission adapted independently from the reviewed CfDoH
  token-bucket design: 16 concurrent requests and 50 QPS per reverse-proxy
  client address, 4,096 tracked clients, idle pruning, and honest HTTP 429
  responses with `Retry-After`. Query names, transaction IDs and credentials are
  not retained by the limiter. See [DOH_CLIENT_LIMITER.md](DOH_CLIENT_LIMITER.md).
- Local sinkhole suffixes now pass a safety guard adapted independently from
  the reviewed Technitium blocklist builder: bare TLDs, special-use names,
  malformed labels and duplicates are rejected before matching. No remote
  blocklist feed is fetched or added. See [SINKHOLE_SAFETY_REVIEW.md](SINKHOLE_SAFETY_REVIEW.md).

## Reviewed but not imported

- Foreign Root CAs, private keys, subscriber databases, bearer tokens, receipt or
  entitlement mutations, MITM unlock scripts, and account/payment bots.
- Android LSPosed/Hermes hooks and desktop app-backup patchers; they cannot run in
  an iOS DNS profile or the Ubuntu resolver.
- Broad Spotify/Akamai parent interception, certificate-revocation blocking, and
  unverified “Premium” or ad-free claims.
- Cloudflare Workers TCP/AI demo code: useful framing ideas, but it is an
  authoritative TCP service with a different deployment model and is not enabled
  on the current DoH endpoint.
- Blocky's full DNSSEC validation and DNS64 pipeline: the current service does not
  perform DNSSEC validation. Only the independently implemented signed-answer cache
  lifetime guard was integrated after reproducing the defect.

## Verification scope

The latest VPS-runtime suite passed 131 tests against staged modules whose
SHA-256 hashes match production. This includes cache, protocol, signature,
HTTPS-fallback, HTTP `Age`, prefetch, transport, resource and privacy regressions.
The earlier browser DNS-wire/device suite passed 15 tests; four profile
regressions also passed independently. The release was checked with profile/CMS parsing,
local staged backend smoke tests, public HTTPS/DoH probes, route and MIME checks,
and byte-equality checks across the canonical, `dist`, deployment, and web copies.
The remaining evidence limits are physical iPhone installation/playback feedback,
visual acceptance of every individual generated filter, and full semantic recovery
of every malformed or vendor source in the reference corpus.

The public GitHub repository is source material and a release mirror only. It is
not an authorization to copy private keys or to claim that a DNS profile grants
third-party subscriptions.

## Upstream review evidence

- `0xERR0R/blocky` November 27 commit
  `55c102f2058628ffdcd0b315b65e740a628d2326` and
  `resolver/caching_resolver.go`: signed TTL aging and cache-lifetime review.
- `AdguardTeam/dnsproxy/proxy/cache.go` blob
  `6ad78ac0d6b07e3df1a6e9f094f845b41f116e8a`: byte-bounded cache review.
- `southpolesteve/workers-dns-tcp` November 20 head
  `9a5f9002079e3418eb77f9a02395ecc9d028a8a0`: MIT-licensed TCP framing and
  DNS wire/EDNS review. Two source files analyzed inertly by REA: 1,435 AST nodes,
  zero parse failures; 504 semantic unknowns remain. No Workers code deployed.
- `paulmillr/encrypted-dns`: signed-profile distribution and protocol separation
  review; the existing service profile and CMS identity were preserved.

Search evidence now includes pages 1–10 (100 results requested per page) for both dated queries, plus 16 Locket DNS matches. The deduplicated discovery set has 1,969 repositories. GitHub's 1,000-result ceiling, ranking changes, unexamined code and incomplete semantic review remain explicit limits. The release does not claim all November DNS repositories have been reviewed.


## November upstream provenance and license notes

The AdGuard DNS CLI candidate was separately checked at revision `91fb13cebed680e4df185122d0eeb1e200cfef0d`: its documented cache, pending-request, timeout and split-routing controls are already covered or outside the current DoH contract. The machine-readable disposition is `qa/november-research/adguard-dns-cli-review-20261130.json`; no Go daemon or installer was imported.\n\nThe November candidate review also recorded the license at each pinned source revision for the selected source revisions: m13253/dns-over-https (MIT, bb57124a), folbricht/routedns (BSD-3-Clause, 7cc4b65c), semihalev/sdns (MIT, 9e8b5dc), 0xERR0R/blocky (Apache-2.0, 520f598), AdguardTeam/dnsproxy (Apache-2.0, bc7deff), paulmillr/encrypted-dns (Unlicense, d604aa7), southpolesteve/workers-dns-tcp (MIT, 9a5f900), and NLnetLabs/unbound (BSD-style, 6031800). These were used as read-only design references and attribution evidence; their source files were not copied into the service.

Useful ideas were limited to independently implemented, tested behavior: bounded cache bytes and TTL aging, signed-answer expiry guards, request coalescing/admission limits, and strict DoH framing. Routedns/DoQ stream handling, authoritative Workers TCP framing, full DNSSEC validation, DNS64, and alternate server stacks remain excluded because the current iOS profile speaks DoH to the existing service and those changes would require a separate protocol and deployment contract.

The review remains bounded: metadata discovery found 1,969 distinct November repositories, while only selected candidate revisions received source/license inspection. No search result was treated as permission to import credentials, subscriptions, account data, or unverifiable premium behavior.


## CloudFunctions transport errors

An upstream transport failure now returns a sanitized `502 UNAVAILABLE` error with `Cache-Control: no-store`, replacing the fabricated HTTP 200 success. Genuine upstream application responses, including 403, are preserved. No mutation request is replayed. Two actual-router regressions cover transport failure/log privacy and application failure passthrough; the full 102-test VPS suite and stage/loopback/public smoke passed before deployment.

The deployed backend SHA-256 changed from `ad91899a26c011987a5c34ad0f85a18e747750869cd4ccc9d9593f5644d27b4a` to `753ab3360a1f5489dc635bf0fbb5f6d2a7d3c638aec48d213dc6354b528639a3`. The exact change is in `dns/patches/cloudfunctions-error-deployed.patch`. Integration tests require the separately deployed full gateway and live in `dns/integration/`; they are not part of the standalone relay CI. The profile bytes remain unchanged.

## Latest production checkpoint

The deployed relay SHA-256 is
`fcbca528e7042951a151cdf4445d1cb01316aa1fea4ffd8ee50314f3d4fd92fc`.
The prefetch release is commit
`e0e659c6999762e0f7000dbc97f783b4359fb2d7`; its CI, DNS regression, private-TLS
and Pages workflows passed. The current full gateway, filter engine and relay
passed the 122-test VPS suite again after the Python source review. Seven live
DoH routing smoke checks passed; the site, health and status routes returned
HTTP 200. The iPhone download returned the canonical 9,873-byte profile with the
Apple configuration MIME type and the SHA-256 listed above.

Direct inert Python review now binds all 41 indexed Python contents (10,434 lines) and all indexed symbols to 386 hash-bound decisions, with 0 inventory-only symbols. It includes duplicate Telegram bot copies, media bots, account databases/queues, the plist patcher, archive-analysis scripts, the legacy DNS/MITM server and the all-in-one payment-webhook server. These are static boundary decisions from inert source text, not full dynamic/runtime semantic completion. The public
[Python server review](PYTHON_SERVER_REVIEW.md) explains exclusions and useful
ideas. No account operation or new third-party application was deployed from
that review. Full-repository semantics, all effect visuals and physical iPhone
installation/playback remain unresolved; the overall research goal is active.

One additional reference profile, SHA-256
`45671ffe38ce6cf47a3fc07bf110e27337503b1bc73c1c3384ae0cb2e8703225`, has a
truncated CMS container and malformed embedded plist under independent OpenSSL
and plist checks. It remains forensic evidence only and was not repaired,
trusted, or installed.

The nine Photobooth entries whose configured frame is a transparent 1×1 asset
were also checked against 63 bounded public path candidates; every candidate
returned HTTP 404. Picker icons are present but are not compositing frames, so
no replacement was fabricated or deployed. See
[PHOTOBOOTH_ASSET_AUDIT.md](PHOTOBOOTH_ASSET_AUDIT.md).

The previously unavailable pinned JavaScript source
`dinhvankhoii__LocketGold_DVK/dvk-script-023.js` was also read directly. Its
hash-bound source is truncated and fails both REA and Node syntax parsing, but
the readable body clearly fabricates Gold/premium/filter/sticker state, rewrites
error responses as success, stores VIP identity and calls a mutable worker. It
was excluded as entitlement/proxy mutation; see
[JS_SOURCE_REVIEW.md](JS_SOURCE_REVIEW.md).

Two additional large sources were read directly: `iTunes.js` rewrites
`verifyReceipt` data and expiry fields, while `revenuecat.js` hooks receipts/
subscribers and fabricates future entitlement fields. Both are excluded as
subscription mutation; no remote script or client hook was executed. Details
and exact hashes are in [JS_SOURCE_REVIEW.md](JS_SOURCE_REVIEW.md).

The large-bundle continuation also read `Locket_30s.js`, `revenuecat_multi.js`
and `youtube.response.js` by exact hash. The first two fabricate or override
Locket/RevenueCat paid state, profile badges, media access and feature gates;
they were excluded. The YouTube bundle is a protobuf response transformer for
ad removal, background playback, captions and Shorts filtering; those are
client behaviors and cannot be represented by the DNS profile. No bundle was
executed, fetched from a mutable remote script, or copied into production.

The smaller primary JavaScript audit then covered the remaining 33 source files
by exact hash. All 37 primary Module JavaScript files pass Node syntax checking.
The only useful compatible idea found in that group was ad-network hostname
classification from `Ads.list`; subscription, receipt, Spotify entitlement and
browser DOM mutations were excluded. The resolver now sinkholes only a bounded
set of clearly ad-serving suffixes (for example AppLovin, Unity Ads, IronSource,
Vungle, Chartboost and Google adservice) and leaves measurement, crash,
authentication and ordinary application domains untouched. Exact suffix and
near-miss regressions pass locally, the full suite is now 124 tests with one\nskip, and the live service returns NXDOMAIN for the selected ad hosts. This
change does not grant a subscription or alter account/playback entitlements.

Current post-rollout checkpoint: `mock_server.py` is SHA-256
`26adde35534d312baaf890cbeed421d74c0c2c216b386c059574978f4f94e3a0`,
`dns_relay.py` remains `fcbca528e7042951a151cdf4445d1cb01316aa1fea4ffd8ee50314f3d4fd92fc`,
and `filter_engine.py` remains `5513aeb13adec5f1c2303ae6f4a003c7567432b7c858bed5e2d53f6c175d8753`.
The canonical profile remains 9,873 bytes with SHA-256
`5a460cc628c0009960dd6afdf904bb1bd50ef8c5891b913e9161979e5c65e9a2`.

The six supplied mobileconfig files and `g.txt` were audited by hash and
container type. Five profiles are CMS DER containers whose payload bytes pass
OpenSSL CMS integrity verification with `-noverify`; one is an unsigned XML
plist. Their endpoints, embedded CAs and scopes are reference evidence only.
The canonical profile already covers the compatible owned namespaces through
its existing `revenuecat.com`, `rc-backup.com`, Firebase, Spotify, YouTube and
ad domains, so no foreign endpoint or CA was imported. See
[ATTACHED_PROFILE_AUDIT.md](ATTACHED_PROFILE_AUDIT.md) and the accompanying
hash manifest for the exact evidence.





