# Secondary November resolver review

A second bounded candidate pass covered CoreDNS, BIND9, PowerDNS, Technitium, DNSCrypt proxy and Knot source families that appeared in the November discovery export. Metadata, license fields and November commit history were inspected; selected commit diffs were read inertly and no source was executed.

## Decisions

- `m13253/dns-over-https` commit `99bbaefac2198348547d2e32227c7003b3ec1fd4` bounds HTTP DNS response/request bodies at the DNS wire maximum; commit `a248ef2ac2cc7a45c4b4ff7314d4fb899abc9708` hardens IDNA/domain validation. The current router already enforces 65,535-byte wire limits and uses dnspython validation; added a regression proving a GET query parameter wins over an HTTP body, matching the PowerDNS GET-body hardening contract.
- `PowerDNS/pdns` commit `ce7b0b79f8ee3dbeba267e98b30a394ba633bfba` prevents dnsdist from processing an HTTP body on GET requests. The current aiohttp handler already reads only the query parameter on GET; the new regression covers this behavior.


- CoreDNS commit `a0606842e8fa7136e8157494d92d4beb098221e1` shares cache entries across DNSSEC DO modes while preserving CD isolation and DNSSEC failure isolation. Excluded because the current relay deliberately preserves DO/ECS/cookie query identity and does not claim DNSSEC validation; cross-mode stripping requires a resolver-wide DNSSEC contract.
- PowerDNS commit `daa1f3989ae18eaaaa15661cf6773751a7f99e4d` hardens dnsdist DoH payload handling. Excluded as an alternate dnsdist stack; the current router already bounds decoded DNS wire bodies at 65,535 bytes.
- DNSCrypt proxy commit `f3a2b314403f4713a763d00c9f3ce2d23b88e162` covers cache, UDP retry, probing and shutdown. Those behaviors are already independently bounded by the current relay or belong to the alternate stack.
- DNSCrypt proxy commit `44337b996595a112f5d119c0cc0b19146a6dee42` adds forwarding validation, hop deadlines, strict reload and randomized upstream IDs. Response matching, per-hop deadlines and upstream query identity are already supplied by the current dnspython/aiohttp relay; strict config reload is outside the deployed contract.

No new runtime behavior was accepted from this secondary pass. The current profile and production relay remain unchanged.

Machine-readable evidence: [`november-secondary-resolver-review-20261130.json`](../qa/november-research/november-secondary-resolver-review-20261130.json).
