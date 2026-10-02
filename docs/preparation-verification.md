# Recipe preparation verification — 2 October 2026

The Octet finale was saved as milestone `7fc4e30` before this work. Its active player, runtime modules, original source assets, and browser assets were not changed by the preparation refactor.

## Rebuild evidence

The shared command ran twice from `source/mendelssohn-octet/finale/recipe.json`, without manually editing or copying generated files:

- Fresh cache: `scratch/prepared-octet`, 313.46 seconds across recorded stages.
- Reused cache: `scratch/prepared-octet-rebuild`, 102.19 seconds.
- Both produced ready-for-review reports and complete standalone player folders.
- All generated browser asset files, including `score.json`, were byte-identical between the two runs. Asset revision: `f2dc3121d73b0884`.
- Compared with the active finale checkpoint, all 62 image/audio/energy files were byte-identical. All 10,866 animated musical events matched. Maximum start/end floating-point difference was 5.69e-14 seconds after the existing frame-boundary alignment correction. Piece source-path metadata differs because the preview lives in a different directory.
- The command checked original-input hashes again before creating the runnable preview. Both builds passed pattern, runtime, and dynamics verification against their generated assets.

These are local measurements, not speed guarantees on other machines. The cache reuses audio analysis and score tiles; sprite preparation and final export still run. Detailed stage times, input hashes, corrections, and acoustic review candidates are in each output's `review.json`.

## Tests

All 27 Python tests passed: nine preparation checks, five alignment checks, eight original interpretation checks, and five full-finale source checks. Coverage includes refusing existing/protected output, validating relative paths, rejecting invalid metadata and timing anchors, preserving input files, reporting failed preparation without a playable index, checking MusicXML timing/pitch against events, and proving that reviewed anchors constrain exported timing identically across rebuilds.

The source reader remains specific to this Mutopia edition. New meters, instruments, repeat structures, and notation need checked adapters/fixtures. The workflow does not claim arbitrary MusicXML ingestion or automatic musical acceptance.

## Browser evidence

The generated preview was served separately on port 8054; the original tab/player on 8051 was untouched. The preview loaded 429 bars and 6:17 with no console errors. Muted playback advanced beyond 24 seconds and paused correctly. Forward/backward seeks covered 20, 60, 180, 315, 350, and 375.9 seconds. Seeking to the audio endpoint displayed 6:17 / 6:17 and Bar 429 / 429. Focus and fullscreen toggled correctly. Tile caches held two or three tiles, with no pending loads after seeks; the effect cache remained bounded at 256.

Six exact-time frames matched when redrawn after readback warm-up. Initial unforced pixel captures at 20 and 60 seconds differed on the first pass, including in a fixed 1440 × 1000 viewport; those initial hashes are not evidence of pixel-identical cold rendering. Raw results are retained in `scratch/prepared-octet-rebuild/browser-checks.json` and `fixed-frame-checks.json`. No animation code was changed in response; the asset comparison above independently establishes that preparation preserved the accepted rendering inputs.

The screenshot is `scratch/prepared-octet-rebuild/preview.png`. Temporary browser sizing was restored and the preview left paused at the beginning at its normal URL. This pass did not repeat the full six-minute run: the unchanged recording/runtime's natural-completion evidence is in `source/mendelssohn-octet/finale/REVIEW.md`.
