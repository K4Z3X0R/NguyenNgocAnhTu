# November DNS repository coverage matrix

This matrix makes the research boundary explicit. The November discovery export contains 1,969 deduplicated repository results. All 1,969 received metadata discovery and name-based prioritization. Twenty-three mature/secondary DNS candidates received direct license, November-commit and selected-source review; the remaining 1,946 are metadata-only and were not treated as semantically reviewed.

## Counts

- Discovery rows: 1,969
- Deduplicated repositories: 1,969
- Mature/secondary candidates with direct source/commit/license review: 23
- Metadata-only repositories: 1,946
- Name-prioritized resolver/core candidates: 106
- Name-prioritized DoH candidates: 16
- Name-prioritized blocklist/adblock candidates: 129
- Name-prioritized monitoring/tool candidates: 28

Name buckets are prioritization aids only. A repository name does not prove its behavior, license, safety or compatibility.

## Directly reviewed mature candidates

AdGuard Home, AdGuard dnsproxy, Pi-hole FTL, docker-pi-hole, CoreDNS blocklist, Knot Resolver, SmartDNS-RS, SmartDNS, DNSCrypt doh-server, DNSCrypt dnscrypt-resolvers, Blocky, Unbound, Routedns, SDNS, m13253 dns-over-https, CoreDNS, PowerDNS, DNSCrypt proxy, Technitium and related secondary resolver candidates.

## Integration outcomes

- Integrated independently: explicit DoH connection/TLS-handshake/read timeout, based on the reviewed AdGuard dnsproxy transport fix.
- Already covered: byte-bounded cache, TTL/RRSIG retention bounds, prefetch, request coalescing, fixed connection timeout and zero-TTL no-store behavior.
- Excluded: SmartDNS serve-expired/stale-answer mode, nftset kernel side effects, alternate TCP/DoT/DoQ stacks, full DNSSEC/DNS64 resolver replacements, UI/hostlist metadata, installers and certificate documentation changes.

The current production profile, endpoint and runtime remain unchanged by this matrix. The matrix is evidence of coverage accounting; it does not claim that all 1,969 repositories received full semantic reconstruction.

Machine-readable evidence: [november-coverage-matrix-20261130.json](../qa/november-research/november-coverage-matrix-20261130.json).
