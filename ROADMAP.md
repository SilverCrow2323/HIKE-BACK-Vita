# Roadmap — HIKE BACK Vita port

## P0 — Preserve package identity
- [x] Track SFO metadata and LiveArea assets.
- [x] Document the upstream game source and user-supplied game files.
- [ ] Reconcile the published VPK with RENPYHIKE metadata and record its SHA-256.

## P1 — Package integrity
- [x] Add an offline SFO parser regression test with bounds checks.
- [x] Verify title ID, category, title and app version in CI.
- [x] Verify PNG signatures and parse the LiveArea XML.
- [x] Reject an accidentally committed original game/ payload.
- [ ] Pin the exact Ren'Py Vita tool/runtime revision for reproducible rebuilds.

## P2 — Physical qualification
- [ ] Record Vita model, firmware, storage layout and free space.
- [ ] Test install, first boot, game-file discovery, save/load, audio and suspend/resume.
- [ ] Record title-specific performance and rendering findings.

## P3 — Maintenance release
- [ ] Rebuild from a documented input game build.
- [ ] Compare generated metadata and asset hashes with the reviewed baseline.
- [ ] Publish notes/checksums only after physical-device qualification.

## Acceptance
CI passes; SFO remains RENPYHIKE; no original game payload is tracked; LiveArea assets are valid; a release candidate has a separate physical Vita report. CI does not equal hardware certification.

## Release target
Maintain existing port version 1.00; no version bump or release is part of this change.


## Additional automated gate — 2026-11-28

The integrity suite now checks that the LiveArea `image` and `startup-image`
references are unique plain filenames confined to `sce_sys/livearea/contents`.
It also verifies the PNG signature, IHDR marker and non-zero dimensions for
`icon0.png`, `pic0.png`, the LiveArea background and startup image.

These checks validate package structure only. They do not prove visual quality,
controller behaviour, runtime boot or gameplay on a physical Vita.

## Evening package-validation refinement — 2026-11-28

- The metadata suite checks the PNG IHDR chunk length (13 bytes) as well as signature, marker and dimensions. The `metadata-and-layout` workflow passed on the updated branch. This does not certify visual quality or runtime boot on a physical Vita.
- Workflow evidence: [#46181409300](https://github.com/SilverCrow2323/HIKE-BACK-Vita/actions/runs/46181409300).


## SFO metadata parser hardening — 2026-11-29

- [x] Bound the SFO index, key and data tables before decoding metadata.
- [x] Restrict key terminator searches to the key table and reject duplicate keys instead of silently overwriting an earlier value.
- [x] Add host regressions for duplicate `TITLE_ID` keys and a key whose NUL terminator exists only beyond the key-table boundary.
- [ ] Verify the updated Vita-port integrity suite on this PR head.
- The repository still requires physical PS Vita installation/launch validation; no VPK release or hardware claim is made.
