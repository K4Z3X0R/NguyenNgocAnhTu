# Bounded ad-network DNS integration

The November Ads.list review found many hostname categories. Only names that
are clearly ad-serving networks were selected for the live DNS sinkhole. The
resolver uses exact domain or subdomain suffix matching and returns NXDOMAIN
with an SOA negative-cache record.

Selected examples include Google adservice, AppLovin/AppLovin CDN, Unity Ads,
IronSource/Supersonic, Vungle/Liftoff, Chartboost, InMobi, Mintegral, Rayjump,
Mobvista, AdColony, Digital Turbine, MoPub, Fyber, Smaato, Tapjoy, Pangle and
Amazon Ads.

Measurement, crash-reporting, authentication, storage, ordinary social and
application domains were deliberately kept out of this list. app-measurement,
Crashlytics, Sentry, Firebase auth/storage and broad social parent domains can
carry legitimate app behavior and are not safe to sinkhole from a text rule
classification alone.

Validation performed before deployment:

- exact ad suffixes return NXDOMAIN with SOA authority;
- applovin.com.evil.invalid and unrelated names are forwarded instead of
  matching by substring;
- the full local suite passes 123 tests with one skip;
- the focused ad-rule suite passes 5 tests;
- the live public DoH endpoint returns NXDOMAIN for selected ad hosts;
- the canonical profile remains byte-identical at SHA-256
  5a460cc628c0009960dd6afdf904bb1bd50ef8c5891b913e9161979e5c65e9a2.

The VPS deployment is bounded to hostname filtering. It does not rewrite
subscriber, receipt, entitlement, playback-license or account fields.
mock_server.py was deployed transactionally with rollback copy
/var/backups/kazelab-dns/ad-rules-20261130T0925Z/mock_server.py; the prior
runtime SHA-256 was
753ab3360a1f5489dc635bf0fbb5f6d2a7d3c638aec48d213dc6354b528639a3 and the
new runtime SHA-256 is
26adde35534d312baaf890cbeed421d74c0c2c216b386c059574978f4f94e3a0.
nginx, locket-gold and locket-portal are active after the rollout.