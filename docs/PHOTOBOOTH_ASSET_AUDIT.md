# Photobooth source-asset audit

The nine catalog entries below were checked because their configured effect asset
is a transparent 1×1 placeholder:

`photobooth_idol_congb`, `photobooth_idol_congb_1_1`, `photobooth_idol_drt`,
`photobooth_idol_drt_1_1`, `photobooth_idol_gd`, `photobooth_idol_keonho`,
`photobooth_idol_martin`, `photobooth_idol_newspaper`, and
`photobooth_idol_quanghung`.

The local catalog points all nine to
`us-central1-locket-4252a.cloudfunctions.net/assets/filters/overlays/transparent.png`
with a 1×1 overlay. The local visual gallery and placeholder provenance reports
retain the exact per-effect render hashes and the separate picker icon URLs.

The current catalog audit records `status=rendered-local` for these entries only
because the bounded renderer can produce a JPEG fallback. It does not establish
that an original compositing frame exists. The nine fallback output hashes from
the reviewed visual sheet are:

| UID | QA output | SHA-256 | Assessment |
| --- | --- | --- | --- |
| `photobooth_idol_congb` | `090-76cfa407dd2c.jpg` | `8836352d9aa5905f8957648fe24c3da5e674ab84a6b2958b8577db9a3e642f96` | generic fallback only |
| `photobooth_idol_congb_1_1` | `091-7bb9113f020d.jpg` | `810712ba77d6efd3930e3d02db596fd7090a424742678b9fea1dede9648d480d` | generic fallback only |
| `photobooth_idol_drt` | `092-675d5ff66252.jpg` | `65d0b75cbf216f41989522318c0bf0bc4b95e2637425fac7c74f26316d5ded87` | generic fallback only |
| `photobooth_idol_drt_1_1` | `093-a1ec6eb90b32.jpg` | `ea87a486ddff48d13ac2fcb71d9d46dce1fc8645961cfd31665620d90df7f134` | generic fallback only |
| `photobooth_idol_gd` | `094-c9ae400523e9.jpg` | `081219e53139359e80112448745c929b46da573cb7fdd02107ec45d23246b2f3` | generic fallback only |
| `photobooth_idol_keonho` | `095-0f17d5299ddc.jpg` | `771c11b90e1b3363854f3a02acae9a0a7330bbe909232013925e40cde964c906` | generic fallback only |
| `photobooth_idol_martin` | `096-39e5c73b9668.jpg` | `cabaa58838f6d37ab0232b4897633bb553d3317cbc6d2769c010cf2eb977fbce` | generic fallback only |
| `photobooth_idol_newspaper` | `097-1e76aec7598e.jpg` | `cea8bac8bbb0312eb758f697dd2168c998618b50a0d5e7a98c2808266d1aa321` | generic fallback only |
| `photobooth_idol_quanghung` | `098-aefcba42b33c.jpg` | `019bfed9f73cfdedd6f826c327c90db026e29e2b1cd7e4a539b42e6c630c9b66` | generic fallback only |

The numbered JPEGs above are contact-sheet QA outputs and are not source
assets. A workspace-wide image inventory found no matching source file for any
of these nine output hashes and no nontrivial copy of the configured transparent
overlay. The catalog records a separate `icons/photobooth_*.png` URL for the
picker artwork; those icons are not compositing frames and remain excluded from
the renderer.

On 30 November, a bounded read-only path probe tested 63 candidate public paths
for every UID: the configured overlay, common overlay suffixes, filter-level
paths, photobooth/upload/sticker paths, and the known icon path. All 63 returned
HTTP 404. There was no nontrivial HTTP 200 candidate to render or compare. The
known icon resources are picker artwork, not the missing compositing frames.

No replacement frame was fabricated, inferred from an icon, or copied from a
different effect. The nine entries remain explicitly flagged as unproven and are
not advertised as visually complete. The probe evidence is retained locally in
`qa/november-research/photobooth-asset-path-probe.json`, and the consolidated
hash/source inventory is in
`qa/november-research/photobooth-source-evidence-20261130.json`; no network
asset was published or installed.

