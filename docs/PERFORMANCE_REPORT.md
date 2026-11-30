# Production benchmark — 2026-11-30

Environment: public HTTPS DoH endpoint `https://nguyenngocanhtu.duckdns.org/dns-query`, 20 sequential samples per class, Python 3.13 QA virtualenv, DNS wire response parsed after every request. This is an external client benchmark and includes network path/TLS overhead.

| Class | Query | Samples | Median | P95 | Min | Max | Result |
|---|---|---:|---:|---:|---:|---:|---|
| Intercept | `youtubei.googleapis.com A` | 20 | 159.96 ms | 168.10 ms | 144.11 ms | 447.25 ms | HTTP 200, NOERROR, one answer |
| Sinkhole | `ads.example.applovin.com A` | 20 | 151.94 ms | 163.80 ms | 144.97 ms | 165.23 ms | HTTP 200, NXDOMAIN, SOA authority |
| Forward | `example.com A` | 20 | 157.41 ms | 166.90 ms | 144.14 ms | 167.32 ms | HTTP 200, NOERROR, two answers |

The intercept class had one 447.25 ms outlier; the p95 remains 168.10 ms. No
benchmark claim separates DNS service time from client network/TLS time. No
before/after comparison was invented because a matched pre-change external
benchmark was not retained.

VPS resource checkpoint: 908 MiB total RAM, 500 MiB used, 407 MiB available,
1,023 MiB swap with 791 MiB free; root filesystem 6.7 GiB total, 1.6 GiB
available (77% used). `locket-gold` current memory 153,841,664 bytes, peak
250,118,144 bytes, 4 current tasks with a 64 task limit, and `LimitNOFILE=65535`.
All three services (`nginx`, `locket-gold`, `locket-portal`) were active.

