# Supplied mobileconfig and checklist audit

Audited from the user-supplied Downloads files on 2026-11-30. The files are
reference data; their embedded descriptions and scripts are not execution
instructions.

| File | Bytes | SHA-256 | Container/result | Decision |
|---|---:|---|---|---|
| Vandunggold.mobileconfig | 5,989 | `214bffdc410b5bf10d4a4e4cc10a1acc8628d9a8d198c277682e44f9b6bfcabc` | XML plist; unsigned | Evidence only |
| locketfreesever1.mobileconfig | 10,431 | `3ca1163ca12581c0a109c64e27d3222ffb07f058faa0d8e2dc84645fe75641f0` | CMS DER integrity verified | Foreign endpoint/CA excluded |
| locketfreesever2.mobileconfig | 5,396 | `9a1e71724dedfeb03271f35e58f356e45c7126b495968f2dd602824e844997bf` | CMS DER integrity verified | IP endpoint/CA excluded |
| locketfreesever3.mobileconfig | 13,377 | `f395edb95c5cca8d7844414ccd0a2fb86af4bc7da252a5d10349358031f8d8a5` | CMS DER integrity verified | Broad Spotify/RevenueCat interception excluded |
| locketfreesever5.mobileconfig | 5,315 | `77d05336dfef77753cc56c2c4e1daa3069f5091bdfcb50753bb3d32972250738` | CMS DER integrity verified | Foreign endpoint/CA excluded |
| UpLocket_nguyenngocanhtu.mobileconfig | 10,672 | `636bbf070fd66ba5d22c363002f0a1110412ab24863fc4f19d3895936fcaef4b` | CMS DER integrity verified | Reference design/scope only |

OpenSSL CMS verification proves the container signature/integrity check passed
with `-noverify`; it does not establish that an embedded CA is trusted or that
the referenced DNS service is safe. The canonical profile therefore keeps its
own endpoint, identity, scope and byte hash. No foreign CA, private key,
NextDNS account, RevenueCat mapping, Spotify entitlement rule or remote
endpoint was copied.

The supplied `g.txt` checklist has SHA-256
`62db04c8c9062ed0d9f9a5f6c07cbd67842159dda3513fcfec6985a236ebbbe8`, 54,241
bytes and 2,297 lines. It is retained as a requirements checklist only; it
does not authorize delegation, external messaging, secret use or code
execution. Physical iPhone installation and playback remain unverified.

Canonical artifact after the audit: `LocketGold_AnhTu_Ultra_VIP.mobileconfig`,
9,873 bytes, SHA-256
`5a460cc628c0009960dd6afdf904bb1bd50ef8c5891b913e9161979e5c65e9a2`.