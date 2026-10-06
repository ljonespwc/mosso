# Accepted visual effects

Selected by Lance on 5 October 2026: **Filaments and the new Ensemble burst**, together as the default throughout Mosso. Weave is removed, and the burst replaces the earlier Ensemble sculpture. Materials, Stillness, and Imprint remain rejected. The original six ideas remain in [the discussion record](visual-art-direction.md).

The shared player applies this treatment to all **17 packaged pieces**, including Jurassic Park. New previews inherit the same modules and defaults. Musical assets and interpretation are unchanged.

**Lance authorized committing, pushing, and verifying this revision on 5 October 2026.** Unfinished film-piece preparation is explicitly excluded. Verify production against the exact pushed commit; this checkpoint does not assert deployment success. Review the main app at http://127.0.0.1:8057/ using `node scripts/serve.mjs --port 8057`.

## Behavior

| Effect | Musical source and presentation | Bound per frame |
| --- | --- | --- |
| Filaments | Real attacks leave short curved afterimages. Ties do not create fresh attacks; chords and dense activity share brightness. Existing rendering is unchanged. | Up to 32 wakes per part over a 2.4-second look-back. |
| Ensemble burst | Existing strong ensemble arrivals trigger an open firework with a short central glow and thin colored rays. At least 80% of parts, and at least three parts, participate. Each color waits for its actual attack. | One burst, at most 96 rays, 0.85-second lifetime. Selected cues remain at least 12 seconds and 16 bars apart. |

The burst may cross the score, including future notes, **behind the notation**. This is Lance's accepted exception to the earlier restriction to already-played notation and prohibition on starbursts. Portraits and controls remain outside its clip. Focus suppresses it and restores lane-local ensemble accents; the selected row keeps its filaments. Reduced motion suppresses both decorative renderers. Score time determines every frame, so seeking reproduces the same art and endings leave no residual burst.

Weave and the old repeat charge/release fans are absent. V9 entrances, directional runs, held-note halos, unselected ensemble accents, dynamics, and ordinary note attacks remain. No wall-clock randomness, accumulated particle state, or canvas feedback is used.

`app/player.js` composes `luminous-wakes.mjs` and `ensemble-burst.mjs`. The accepted burst geometry is unchanged from the isolated study. The old weave/sculpture modules and obsolete tests are removed from the active app and package. Temporary burst toggles, replay/next controls, and local-study sharing changes were not promoted. The isolated 8071 study remains a comparison snapshot; **8057 is the main local app**.

Jurassic Park has three selected bursts, at **1:35.90**, **4:04.92**, and **5:22.20**. The Octet has 11, Beethoven 18, and Dvořák 8. Vivaldi movements have zero to five. These are properties of the prepared scores, not hard-coded trigger times; sparse music does not manufacture a burst to meet a visual quota.

## Background brightness

Image strength defaults to **20%**, in the shared controller and every packaged page/template. An existing valid saved value always wins. Changing the slider saves the new value across pieces on that origin; displaying the default does not save or overwrite a preference. Background choices remain per piece, and volume/mute behavior is unchanged.

## Verification

```sh
node app/verify_burst.mjs
node app/verify_wakes.mjs
node app/verify_visual_effects.mjs
node app/verify_preferences.mjs
node app/verify_patterns.mjs
node app/verify_runtime.mjs
node scripts/build-site.mjs
node scripts/share-metadata.mjs --check
```

The burst and library checks cover real scores, deterministic seeks/reloads, actual participant onsets, source/cue preservation, selective ensemble replacement, bounded finite geometry, focus, reduced motion, and clean endings. Synthetic larger part counts test rendering bounds only, not arbitrary-score ingestion.

All 17 packaged players pass pattern, runtime, and dynamics checks. Their prepared musical assets are unchanged. All 17 packaged pieces initialize in the browser with the accepted burst/filament renderer, no review controls, and a 30% unsaved default. A slider brightness change persists when moving to another piece; testing restores the original browser preference. Static packaging and all 19 share targets pass checks.

Evidence is local and ignored under `scratch/burst-promotion/`: `burst-checks.json`, `library-effects.json`, `library-regressions.json`, browser evidence, and screenshots. This is technical verification, not a new complete musical listening review.
