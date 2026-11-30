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

On 30 November, a bounded read-only path probe tested 63 candidate public paths
for every UID: the configured overlay, common overlay suffixes, filter-level
paths, photobooth/upload/sticker paths, and the known icon path. All 63 returned
HTTP 404. There was no nontrivial HTTP 200 candidate to render or compare. The
known icon resources are picker artwork, not the missing compositing frames.

No replacement frame was fabricated, inferred from an icon, or copied from a
different effect. The nine entries remain explicitly flagged as unproven and are
not advertised as visually complete. The probe evidence is retained locally in
`qa/november-research/photobooth-asset-path-probe.json`; no network asset was
published or installed.

