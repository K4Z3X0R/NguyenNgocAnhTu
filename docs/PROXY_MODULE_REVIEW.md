# Reference proxy-module review

The supplied Shadowrocket/Surge-style corpus was read as configuration data. The bounded directive inventory found **226 occurrences**, **114 unique contents**, **1,270 script directives**, **749 response hooks**, **422 request hooks** and **75 cron directives**.

The inventory also found 536 directives with an unbounded body setting (`max-size=-1` or `max-size=0`), 990 hooks requiring response/request bodies, and 985 script URLs hosted on `raw.githubusercontent.com`. Many modules combine YouTube, Spotify, RevenueCat, Firebase, Locket, payment or unrelated application targets in one broad MITM scope. Several use remote mutable scripts, catch-all response hooks, cron synchronization, global URL rewrites or entitlement/account response mutation.

No reference module was executed, fetched, installed or copied. The following patterns were excluded from the DNS service:

- client-side premium, receipt, account or entitlement rewriting;
- broad MITM hostname lists and global body interception;
- remote script and cron execution;
- unbounded binary response handling;
- foreign profile IDs, certificates, tokens and private keys;
- rules that bind or replace the existing Nginx 443 listener.

Compatible ideas are already implemented independently in the service: exact Apple split-DNS scope, verified upstream TLS, strict DoH media/wire limits, bounded image and response bodies, request admission limits, cancellation deadlines, cache byte limits, and honest upstream error handling. The current Spotify path recognizes the measured regional `spclient` namespace while forwarding dealer/login/CDN and other non-API traffic genuinely. No new proxy-module behavior was added from this inventory because doing so would require a separate client MITM contract and runtime acceptance.

This inventory is a directive-level review, not proof that every referenced remote script works or that every module has been semantically reconstructed. Sensitive-looking lines are recorded only as locations in the private QA report; no secret value is published.
