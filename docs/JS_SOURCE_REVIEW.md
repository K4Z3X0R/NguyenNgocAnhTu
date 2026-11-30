# JavaScript source review continuation

The pinned November JavaScript ledger contains 276 unique target sources. Most
proxy-client scripts were already read as inert text and excluded because they
rewrite account, subscription or paid-feature state. This continuation added an
exact review of the previously unavailable `dvk-script-023.js` source.

## `dvk-script-023.js`

- Path: `Tai-Lieu-Tham-Khao/02_GitHub_Repositories/dinhvankhoii__LocketGold_DVK/dvk-script-023.js`
- SHA-256: `7b040bb3fc5a81ae492c4aa2e480353ec6a1e401ec8982314d2cd48ed0bf2e2b`
- Size: 9,569 bytes, 180 lines.
- REA evidence: the source was selected from the pinned directory; REA reports a
  syntax parse failure and 1,464 semantic graph unknowns. Node `--check` also
  reports `Unexpected end of input`, confirming the source is truncated.

Despite the truncation, the readable source is sufficient to establish its
boundary. It is a Shadowrocket-style response/request script that:

- rewrites request region/country/timezone headers;
- converts HTTP 400/402/403 or error bodies into a successful-looking response;
- sets Gold/premium/filter/sticker/unlocked flags and future capability fields;
- maintains a VIP username/UID allowlist and persistent self-identity store;
- recursively rewrites account/friend/filter/sticker objects; and
- references a mutable third-party worker endpoint.

This is account-entitlement and proxy-client mutation, not DNS transport. It was
not executed, repaired, fetched from its worker, copied into the relay, or added
to the mobileconfig. The incomplete source remains an explicit REA gap rather
than evidence of a safe feature.

## Boundary

The current DNS service keeps strict RFC 8484 parsing, verified upstream TLS,
bounded bodies/cache/in-flight work and honest upstream errors. Proxy scripts
that fabricate success, mutate subscription fields, depend on client-specific
globals or use mutable remote workers do not fit that boundary. The remaining
large JavaScript bundles retain their existing bounded REA/source limitations;
the overall research goal remains active.

## Additional pinned large-script checks

Two other exact sources from `phamnhatluong__LocketDNS-main` were read directly:

- `iTunes.js`, SHA-256
  `8d497ed97f7ef421401a06d713508f01b599596f2e4ee60f65f7e869ad7e749a`, is a
  `buy.itunes.apple.com/verifyReceipt` response script. It parses receipt JSON,
  selects product mappings, fills missing receipt fields and rewrites expiry and
  latest receipt data. It is receipt/subscription mutation and is excluded.
- `revenuecat.js`, SHA-256
  `9ab0d0c6490768c9b064806a1249c9fbaeb664b36f1fb62392420c87092e2746`, hooks
  RevenueCat receipts/subscribers, contains a large entitlement mapping and
  writes future expiry/subscription fields. It is excluded as direct entitlement
  fabrication and has mutable remote script references.

Neither source was executed, fetched from its remote script URL, or copied into
the DNS relay/profile. The existing bounded Spotify and DoH behavior remains
independently implemented and tested; these client proxy scripts do not supply a
safe DNS feature.

## Large bundle continuation (2026-11-30)

The following three hash-bound bundles were read as inert source. None was
executed, repaired, fetched from a remote URL, or installed into the profile.

### `Locket_30s.js`

- Path: `qa/november-research/primary-source/Module/js/Locket_30s.js`
- SHA-256: `20a612040ce6f76102336a392e934246ef9091d41bf0ee2b1e7c10f2041a77bd`
- Size: 161,620 bytes, 4,824 lines.
- The readable request/response handlers mock successful `photobooth` and
  `changeProfileInfo` calls, remap filter/sticker IDs, inject AI prompts,
  rewrite `generateFilteredImage` failures into HTTP 200 responses, recursively
  set Gold/subscriber/badge flags, replace blurred media URLs, and overwrite
  Firebase feature gates and remote-config values for long video, uploads,
  captions, frames, filters and other paid capabilities.
- The large catalog contains useful content ideas (caption names, filter IDs,
  prompt text and seasonal labels), but the transport mechanism is a client
  MITM/entitlement override. Content ideas cannot be made into DNS behavior,
  and the paid-state rewrites are excluded.

### `revenuecat_multi.js`

- Path: `qa/november-research/primary-source/Module/js/revenuecat_multi.js`
- SHA-256: `58c98b15b00e6033afc3891d794d57f86b2bbf55e2c6447f7fbfaf131473953c`
- Size: 61,795 bytes, 1,115 lines.
- The mapping covers Locket and hundreds of unrelated applications. Its
  response logic constructs or replaces RevenueCat subscriber records,
  entitlements, products, purchase dates and future expiry values (including
  lifetime/2099-style values), with fallback multi-entitlement behavior.
- This is direct subscription/entitlement fabrication. No mapping, product ID,
  receipt field, or remote hook was copied into the resolver, portal or profile.

### `youtube.response.js`

- Path: `qa/november-research/primary-source/Module/js/youtube.response.js`
- SHA-256: `921ddd41b7d714067b712d87655b2d96c1612b3c772d077ea4c5483c9113e74d`
- Size: 232,626 bytes, 5,559 lines. The separately archived copy under
  `phamnhatluong__LocketDNS-main` has SHA-256
  `02B50E16F8E23B71777B4F7815BFA820F7AAEFF48F77DEDAC1FB40F79E6D9E9A` and is
  the same kind of generated protobuf client bundle.
- The source decodes YouTube browse/player/watch protobuf messages and removes
  ad placements, enables mini/background playback flags, adds caption languages,
  filters Shorts/guide entries, and optionally calls Google Translate. Those are
  client response transformations, not DNS routing. No YouTube response body,
  playback entitlement, or third-party translation call was added to the DNS
  service. Existing DNS route/smoke coverage remains limited to transport and
  hostname behavior.

These reviews close the exact-source question for the three selected large
bundles while preserving the broader limitation: generated or malformed vendor
sources and the remaining 1,969-repository discovery set have not received full
dynamic semantic reconstruction.


## Smaller primary JavaScript audit

The remaining 33 small files in `qa/november-research/primary-source/Module/js`
were read as complete source and all 37 files in that directory pass Node
syntax checking. Their exact hashes and dispositions are recorded in
[`primary-js-small-source-audit-20261130.json`](../qa/november-research/primary-js-small-source-audit-20261130.json).

The 33 files are excluded for one of three explicit reasons: paid-feature,
subscription, receipt, balance or account-entitlement response mutation;
Spotify capability/protobuf mutation; or browser DOM/anti-adblock injection.
The selected REA batch produced evidence
`ev_1201d24970f89fa4ed764a0982cc4b7753c0ffa8f01c652ee040bd01c967c495` with
10 parsed sources, zero parse failures and 1,377 semantic unknowns. REA still
reports 39 inventoried files outside that selected batch; static analysis is
evidence of source structure, not proof of runtime behavior.
