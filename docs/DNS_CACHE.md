# DNS relay source

`dns/dns_relay.py` is the bounded forwarding-cache component running in the
Singapore service. It can be studied independently of the application's proxy
and rendering handlers. It is not a complete standalone DNS server.

From the repository root:

```sh
python -m pip install 'dnspython==2.8.0' 'aiohttp==3.13.3'
PYTHONPATH=dns python -m unittest discover -s dns/tests -v
```

The TLS rejection regression also requires the `openssl` command (available in
the Ubuntu GitHub Actions runner).

The tests use synthetic DNS answers and do not query accounts or production
traffic. The relay uses two public upstream IPs by default, with bounded
UDP/TCP attempts. If both fail, it tries verified literal-IP HTTPS endpoints as a
last resort. The HTTPS pool is capped at eight connections and each request has a
two-second timeout. See [DNS_HTTPS_FALLBACK.md](DNS_HTTPS_FALLBACK.md). DNSSEC records are preserved and cache lifetimes are bounded by
observed signature metadata; signature cryptography is not validated here.

The signed mobileconfig at the repository root is the canonical web artifact.
Public certificates are included in that profile; no private signing or CA keys
are part of this release.

The repository's existing AGPL-3.0 license applies to this source contribution.
The November upstream review is described in
[`NOVEMBER_RESEARCH_INTEGRATION.md`](NOVEMBER_RESEARCH_INTEGRATION.md).
