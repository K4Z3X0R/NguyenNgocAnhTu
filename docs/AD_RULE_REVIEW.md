# Bounded ad-network DNS integration

The November `Ads.list` review mixed clear ad hosts with analytics, crash reporting, authentication, storage and ordinary application domains. Only clear ad-serving suffixes were selected for the live DNS sinkhole. Matching is by exact domain or label-boundary suffix, and the response carries NXDOMAIN with an SOA negative-cache record.

Selected examples include Google adservice, AppLovin, Unity Ads, IronSource/Supersonic, Vungle/Liftoff, Chartboost, InMobi, Mintegral, Rayjump, Mobvista, AdColony, Digital Turbine, MoPub, Fyber, Smaato, Tapjoy, Pangle and Amazon Ads. Measurement, crash-reporting, authentication, storage and broad social parent domains remain untouched.

Validation: focused ad-rule suite 5 tests pass; full local suite 123 tests pass with one skip; public exact ad-host probes return NXDOMAIN; canonical profile stays 9873 bytes/SHA256 `5a460cc628c0009960dd6afdf904bb1bd50ef8c5891b913e9161979e5c65e9a2`. Production rollback is `/var/backups/kazelab-dns/ad-rules-20261130T0925Z/mock_server.py`; prior runtime SHA256 `753ab3360a1f5489dc635bf0fbb5f6d2a7d3c638aec48d213dc6354b528639a3`; new runtime SHA256 `26adde35534d312baaf890cbeed421d74c0c2c216b386c059574978f4f94e3a0`.

