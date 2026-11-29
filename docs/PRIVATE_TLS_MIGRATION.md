# Private TLS credentials — November 30, 2026

The legacy repository tracked a CA private key, a server private key, and another
copy of the server private key inside `.github/scripts/server.py`. Those keys are
compromised. Removing them from the current tree does not erase Git history,
forks, caches, releases, or prior downloads.

This revision removes the key files and embedded fallback, removes the obsolete
public certificates from the default `certs` directory, and prevents the legacy
server/profile builder from using the known compromised CA. Two obsolete sample
profiles containing that CA are also removed; the canonical signed profile at
the repository root is retained. It does not rewrite
history or rotate keys on a running deployment automatically.

Operators of the legacy server must create a new private CA and server certificate
outside the checkout, replace the old CA on their clients, and set
`ANHTU_CERTS_DIR` to the directory containing `server.crt`, `server.key`, `ca.crt`
and `ca.der`. Keep the directory private to the service administrator, with the
private key readable only by its service user. A certificate's SANs must match the
HTTPS hostnames actually used by that installation.

Startup and the updater require nonempty provisioned files, verify the TLS
certificate/private-key pair, check PEM/DER CA equality, and reject the known
compromised CA fingerprint. They do not mint replacement credentials from shared
key material. The updater preserves existing credentials and no longer kills
listeners or rewrites firewall rules as part of a source update.

The current Singapore production CA SHA-256 is
`4886509541bd2f5cf9f37401c950c468e1f7c207da9e8e458881004f022b84aa`.
It differs from the retired repository CA
`3133647944b2bf47e42999559c53c3364209782fa38a31224beb8235e5d511df`.
The deployed `locket-gold` service and canonical signed
`LocketGold_AnhTu_Ultra_VIP.mobileconfig` do not use the legacy server files changed
in this cleanup. Their hashes and live health were checked separately.

CI scans the current tracked tree for PEM private-key headers and exercises the
edited credential gate with ephemeral local TLS fixtures. This is a prevention
gate for this concrete leak class, not a complete secret-discovery guarantee.
