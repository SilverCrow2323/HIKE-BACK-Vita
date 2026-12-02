# HIKE BACK Vita — Release Qualification

## Product boundary

This repository tracks the Vita package metadata and LiveArea assets for HIKE BACK. The original game payload is not included; users must provide the game files according to the README. This repository does not include a reproducible Ren'Py Vita runtime/toolchain snapshot yet.

## Automated acceptance

- SFO signature, bounded index/key/data tables, unique keys and exact title ID RENPYHIKE.
- Required category, title and application version metadata.
- LiveArea XML parses and has exactly one local background and startup-image filename.
- PNG signature, 13-byte IHDR, IHDR CRC, positive specification-bounded dimensions, valid bit-depth/color-type, compression, filter and interlace fields.
- Original game payload remains absent from the repository.
- The complete unittest discovery suite and direct test-file invocation include the SFO parser hardening tests.

## Physical Vita acceptance

Record Vita model, firmware, VitaShell version, exact package hash and Ren'Py Vita runtime revision. Verify install, LiveArea display, user-supplied game-file discovery, first boot, audio, save/load, suspend/resume and clean exit.

## Release blockers

- Unreconciled VPK hash or title ID mismatch.
- Missing runtime/toolchain provenance.
- Invalid SFO, PNG or LiveArea metadata.
- Original game payload accidentally tracked.
- Missing physical Vita report.

## Target

Maintain the existing port version 1.00; no version bump or release is authorized. A maintenance VPK candidate may be prepared only after package provenance and physical-device qualification are complete.
