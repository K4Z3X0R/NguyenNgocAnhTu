# Upstream DNS transaction-ID hardening

The DoH relay now gives each non-TSIG upstream exchange a cryptographically random DNS transaction ID, rejects replies that do not match that upstream query, and restores the original client ID before returning the validated response. TSIG-signed queries retain their original wire identity.

This protects against response cross-talk and ID reuse while preserving RFC 8484 client behavior. The implementation applies the same validation to UDP, TCP after truncation, and HTTPS fallback.

Verification on 30 November 2026:

- Workspace regression suite: 125 tests passed, 1 skipped.
- Public DNS test suite: 31 tests passed.
- Public DoH smoke: `https://nguyenngocanhtu.duckdns.org/dns-query` returned HTTP 200, `application/dns-message`, and a matching client transaction ID.
- Production relay hash: `8ec44b3dad42e843d44bc0955babcbdf7d3d5a75ad3e7c7be43494862c0342c7`.
- Rollback backup retained on the VPS under `/var/backups/kazelab-dns/random-id-20261130T...`.

The canonical profile remains unchanged at 9,873 bytes with SHA-256 `5a460cc628c0009960dd6afdf904bb1bd50ef8c5891b913e9161979e5c65e9a2`.