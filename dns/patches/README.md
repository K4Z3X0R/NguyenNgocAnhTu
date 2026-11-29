# Deployed DoH HTTP patch

`doh-http-deployed.patch` records the exact server-side HTTP/EDNS change deployed on November 30, 2026 (Asia/Bangkok).

- Before: `mock_server.py` SHA-256 `90a1c4bd83b9c3923251050ae5f1e819607c3328889176bef6942f0d1fbc2124`
- After: `mock_server.py` SHA-256 `ad91899a26c011987a5c34ad0f85a18e747750869cd4ccc9d9593f5644d27b4a`
- Tests: 100 production-runtime staging regressions, six HTTP/EDNS integration cases and actual staged/loopback/public wire smoke.
- Profile: unchanged, SHA-256 `5a460cc628c0009960dd6afdf904bb1bd50ef8c5891b913e9161979e5c65e9a2`.

This patch targets the stated deployment baseline, which is not bundled as the full gateway in this repository. Check the baseline digest and use `git apply --check` in an isolated copy before considering application. The patch contains only DNS HTTP freshness, EDNS validation and error-cache headers. It includes no keys, subscription mutations or user data. The repository's existing AGPL-3.0 license applies to the contribution.
