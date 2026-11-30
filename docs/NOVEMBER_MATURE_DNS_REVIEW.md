# Mature DNS candidate review

A bounded November review covered AdGuard dnsproxy, AdGuard Home, AdGuard DNS CLI, Pi-hole FTL, CoreDNS blocklist, Knot Resolver, SmartDNS-RS, SmartDNS, DNSCrypt DoH, Blocky, Unbound, Routedns, SDNS and m13253 DoH. Only the AdGuard dnsproxy explicit TLS handshake timeout was a compatible drop-in; it was independently implemented as 2-second aiohttp total/connect/socket-connect/socket-read budgets, tested and deployed. The AdGuard DNS CLI configuration was also reviewed: its cache bounds, duplicate-request coalescing, timeout separation and split-routing controls are already present in the current relay or deliberately outside the existing public DoH contract. Other diffs concerned alternate stacks, TCP pipelining, LMDB/RPZ, hostlist metadata, installers or certificate guidance.

Evidence: [mature-dns-repository-review-20261130.json](../qa/november-research/mature-dns-repository-review-20261130.json) and [adguard-dns-cli-review-20261130.json](../qa/november-research/adguard-dns-cli-review-20261130.json). No reference source was executed or copied.

