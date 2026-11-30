# November Python server review

This note records the direct, inert review of the pinned Python server and service
files in the November reference corpus. It is a source review, not a claim that
the repositories are current upstream or that every behavior was exercised.

## Scope

The focused review records 168 function/class or module decisions across 52
Python paths, plus four deployment/configuration files. Duplicate copies retain
their occurrence paths and are matched by SHA-256. A decision on one function
does not establish full review of every function in that file.

The original inert Python index contains 41 distinct contents / 10,434 lines.
Every one of the 41 indexed contents now has at least one focused decision, but
161 symbols remain inventory-only and only 23 contents have decisions covering
all their indexed symbols. Family-level dispositions record whether those
remaining symbols are account bot, database, queue, plist patcher or legacy
server code; that is a boundary decision, not full semantic reconstruction. The
additional all-in-one server is outside that original index. No reference module
was imported, installed, executed, or connected to its services. Exact hashes,
locations and remaining symbols are retained in the
private QA reports `python-server-semantic-decisions.json`,
`python-semantic-coverage.json` and `python-symbol-family-dispositions.json`
under `qa/november-research/`. The 161 inventory-only symbols classify as
account database (28), bot UI/notification (25), account media (16), account
lookup (15), credential/session (13), account queue (11), account service helpers
(7), account bot UI (9), local GUI event helpers (4), legacy DNS helpers (3),
legacy HTTP/listener helpers (6), Telegram health/log helpers (6), local-file helpers
(3), entitlement mutation (4), and remaining account/archive helpers. These are
static boundary classifications, not dynamic semantic completion.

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
- An all-in-one payment webhook that reads an unbounded request body, logs
  transfer content and amount, and returns success without signature, replay or
  idempotency checks.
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

The supplied reference profile with SHA-256
`45671ffe38ce6cf47a3fc07bf110e27337503b1bc73c1c3384ae0cb2e8703225` was also
kept outside production: OpenSSL rejects the truncated CMS container, and the
embedded XML also fails plist parsing. Readable strings do not establish a valid
signature or a deployable configuration.

## Limits

The wider November discovery set contains 1,969 distinct repository results from
bounded GitHub search pages. Metadata discovery and AST/source parsing do not
prove full semantic coverage of every repository, dynamic script, malformed
artifact, generated visual effect, or physical iPhone playback. Those limits are
kept explicit in `docs/NOVEMBER_SOURCE_COVERAGE.md` and
`docs/NOVEMBER_RESEARCH_INTEGRATION.md`.

