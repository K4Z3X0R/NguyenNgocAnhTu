# DoH HTTP contract

The Singapore resolver serves RFC 8484 wire messages at
`https://nguyenngocanhtu.duckdns.org/dns-query`.

- `POST` requests with `application/dns-message` are `no-store`.
- `GET` responses use private HTTP freshness bounded by the shortest DNS TTL and
  the SOA MINIMUM for negative answers.
- Requests carrying `Authorization` or `Cookie`, errors, SERVFAIL and unsupported
  EDNS versions are `no-store`.
- EDNS version 0 is supported. Other versions return `BADVERS` before split-DNS
  interception or upstream forwarding.
- The decoded DNS wire body remains bounded at 65,535 bytes. Malformed and
  non-standard queries are rejected; non-IN classes retain their actual upstream
  forwarding behavior.

The contract is exercised by the staged 100-test runtime suite, six dedicated
HTTP/EDNS tests, and public HTTPS wire probes after each transactional deployment.
The profile is unchanged; these are server-side protocol headers and validation.

The dedicated HTTP integration tests under `dns/integration/` require the deployed
gateway's `mock_server.py` and runtime dependencies. They are retained as evidence
for that deployment and are separate from the self-contained relay tests in
`dns/tests/`. This repository does not bundle the full gateway application.

