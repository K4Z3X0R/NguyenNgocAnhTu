# November Python server review

This note records the direct, inert review of the pinned Python server and service
files in the November reference corpus. It is a source review, not a claim that
the repositories are current upstream or that every behavior was exercised.

## Scope

The review covered 11 Python source files (58 function/class decisions) and four
deployment/configuration files. The files were decoded and parsed with Python's
AST machinery; they were not imported, installed, executed, or connected to the
referenced services. Exact source hashes and line locations are retained in the
private QA report `qa/november-research/python-server-semantic-decisions.json`.

## Compatible ideas retained

- Explicit request deadlines and bounded response bodies are appropriate for an
  independent DNS service.
- A correct Apple configuration MIME type is useful for the existing profile
  download route.
- Reuse of an existing resolver profile is a reasonable operational idea only
  when the status and resulting rules are verified. The production service uses
  its owned endpoint, signed canonical profile, and its own tests.
- Queue admission, expiry, cancellation, and privacy boundaries are required for
  public services. The production relay and image workers implement bounded
  versions independently.

## Excluded behavior

The reviewed Locket applications contain account login, captured bearer/AppCheck
headers, RevenueCat receipt and entitlement operations, profile/account mutation,
subscriber-history retrieval, raw user-state output, Telegram notifications,
unbounded account queues, and profile/moment scraping. These are not DNS
features. No credentials, private keys, user rows, receipts, or entitlement
mutations were copied into the service or public repository.

Specific examples excluded from integration include:

- Receipt injection, entitlement revocation, and “transfer Gold” flows.
- Static or unverified subscription status and fabricated premium responses.
- Shared email/password token creation and captured authorization headers.
- Public account lookup/status routes and raw subscriber JSON.
- NextDNS rule writes that ignore POST status or report success without an
  independent readback.
- Unbounded HTML/media reads, unbounded `gather`, and caller-controlled account
  queues without expiry or ownership binding.
- Docker/server launchers that replace the existing Nginx/TLS/listener contract.

## Result

No new account or subscription feature was added. The compatible transport work
already deployed to Singapore remains the safe integration boundary: bounded
TTL/LRU cache and prefetch, RFC 8484 validation, HTTPS DoH fallback with TLS
verification, HTTP `Age` handling, DNSSEC signature-expiry guards, honest errors,
and resource/privacy limits. The canonical
`LocketGold_AnhTu_Ultra_VIP.mobileconfig` remains byte-for-byte unchanged.

## Limits

The wider November discovery set contains 1,969 distinct repository results from
bounded GitHub search pages. Metadata discovery and AST/source parsing do not
prove full semantic coverage of every repository, dynamic script, malformed
artifact, generated visual effect, or physical iPhone playback. Those limits are
kept explicit in `docs/NOVEMBER_SOURCE_COVERAGE.md` and
`docs/NOVEMBER_RESEARCH_INTEGRATION.md`.

