undefined

## CloudFunctions transport error behavior

The deployed transport patch also removes a false-success path: when the upstream CloudFunctions connection fails, the gateway returns a sanitized `502 UNAVAILABLE` response with `Cache-Control: no-store` instead of a fabricated HTTP 200 result. A real upstream application response (including 403) is preserved unchanged. The staged suite now passes 102 tests, including two regressions for this boundary, followed by transactional deployment, loopback smoke, and public smoke. The backend digests are recorded in the deployment evidence; the canonical profile hash remains unchanged.
