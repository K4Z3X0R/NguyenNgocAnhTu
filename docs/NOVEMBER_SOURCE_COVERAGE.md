# November 2026 repository discovery coverage

Discovery used two GitHub queries, with pages 1–10 and 100 results requested on each page:

- `topic:dns pushed:2026-11-01..2026-11-30 archived:false`
- `dns created:2026-11-01..2026-11-30 archived:false`

The saved responses contain 1,998 result occurrences and 1,969 distinct repositories. GitHub limits repository search to the first 1,000 results for a query; ranking, visibility and concurrent changes can produce duplicates or omissions. This is a bounded discovery set, not every DNS repository on GitHub or the Internet.

The accompanying CSV enumerates the discovered repository names and public URLs. Metadata discovery does not mean source code, license, behavior, or compatibility has been fully reviewed. No deployment was triggered by a search result.

The pinned primary repository source at `c89ac1aa72b8de1bf574623213d5ba2c09d565c8` contains 37 Module JavaScript files. Thirty-six were analyzed inertly through REA in four bounded batches during this continuation; the remaining YouTube bundle matched a content hash in the previous corpus ledger. All 36 parsed without syntax errors. REA reports incomplete semantics and dynamic relationships; syntax coverage is not runtime acceptance.

No app receipt/subscription mutations were imported into the DNS backend. Confirmed compatible changes and exclusions are listed in [NOVEMBER_RESEARCH_INTEGRATION.md](NOVEMBER_RESEARCH_INTEGRATION.md). The exposed legacy keys were removed from the current tree in `373760fb4f8b2a28c76e1367e44bf900a2a343c3`; [PRIVATE_TLS_MIGRATION.md](PRIVATE_TLS_MIGRATION.md) explains the retained history and provisioning requirements.

Remaining work includes semantic and license reconciliation for relevant candidate sources, visual acceptance for all effects, and physical iPhone playback feedback. The full research goal remains active.
