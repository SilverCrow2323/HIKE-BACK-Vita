# Project definition — HIKE BACK Vita

## Product and boundary
A PS Vita Ren'Py package shell for the short visual novel **HIKE BACK**. It provides Vita application metadata, LiveArea assets and installation guidance; it does not replace the original PC game.

## Upstream and runtime
- Original game: [HIKE BACK on itch.io](https://clowndream.itch.io/hikeback).
- Runtime/tool lineage: [Ren'Py PSVita Distribution Tool](https://github.com/SonicMastr/renpy-vita).
- The original `game/` folder is user-supplied. Keep the original author attribution and do not mirror game content without permission.

## Users and target
PS Vita users installing through VitaShell. The README notes possible text lag and suggests overclocking as a workaround; this is not a performance guarantee.

## Install contract
The README specifies `ux0:app/RENPYHIKE/` for the original game's `game/` directory. Keep this aligned with SFO metadata.

## Architecture and dependencies
Static package shell: SFO, icon/pic artwork, LiveArea XML/background/startup assets and documentation. Requires the original game files and Ren'Py Vita runtime.

## Security and quality
Validate package paths and image/XML structure. Keep performance caveats visible; do not claim that overclocking resolves all slow sections. English install instructions are maintained.

## Verified baseline
Package metadata and wiki source are tracked; the original game payload is not. Automated validation covers static structure only, not Vita runtime performance.

## Release acceptance
Valid SFO/LiveArea package, accurate app ID/path and attribution, plus physical Vita tests for install, boot, text timing, save/load and suspend/resume.