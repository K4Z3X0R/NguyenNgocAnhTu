# Security and secret exposure audit — 2026-11-30

The public GitHub tree was inspected recursively for private-key filenames,
secret-like filenames, and common key/token patterns. The public tree contains
no `.pem` or `.key` path. The historical repository checkout has tracked-file
deletions for legacy `.key`/certificate paths; those are not reintroduced.

The local workspace and reference corpus do contain private operational material
and third-party research artifacts, including the local VPS key and reference
private keys/API-like literals. These are classified as local/reference findings
and were not copied into the public release. The scan output intentionally omits
secret values. The public CI Private TLS workflow passes on the current master
head.

Production controls rechecked: service user isolation, `NoNewPrivileges`,
`ProtectHome`, `ProtectSystem=strict`, private-key `InaccessiblePaths`, bounded
body/cache/in-flight limits, verified upstream TLS, no environment proxy/cookie
inheritance in DoH fallback, path containment, and transactional rollback.

Residual risks: the workspace still contains reference secrets and should remain
outside public packaging; physical iPhone trust/install behavior is unverified;
public benchmark coverage is a sample rather than a capacity guarantee.

