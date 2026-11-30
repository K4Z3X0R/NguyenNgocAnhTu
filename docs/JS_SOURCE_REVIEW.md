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

