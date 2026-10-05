# Accepted visual effects

Selected by Lance on 5 October 2026: **Filaments, Weave, and Ensemble**, together as the default throughout Mosso. Materials, Stillness, and Imprint were rejected. The original six ideas remain in [the discussion record](visual-art-direction.md).

The main shared player includes the three selected renderers. All fifteen current piece pages use that player, and the preparation workflow copies the modules into new or refreshed previews. There are no study buttons, Combine menu, study query parameters, or rejected renderers in the active app. No music, timing, portraits, piece pages, or recording assets changed.

Lance authorized committing, pushing, and verifying the production release on 5 October. Follow [the hosting runbook](hosting.md) and verify the deployed commit independently. Run `node scripts/serve.mjs --port 8057` from the project root for a local preview at http://127.0.0.1:8057/.

## Behavior

| Effect | Musical source and presentation | Bound per frame |
| --- | --- | --- |
| Filaments | Real attacks leave short curved afterimages. Ties do not create fresh attacks; chords and dense activity share brightness. | Up to 32 wakes per part over a 2.4-second look-back. |
| Weave | Each repeated-note attack adds a thread. A confirmed final attack unfurls the form; an unconfirmed excerpt boundary only settles. Replaces the old repeat charges/releases. | Two forms per part, up to 20 threads each; 1.05-second release. |
| Ensemble | Rare strong arrivals gather participating colors into one shared form. Selected from the existing ensemble cues, requiring at least 87.5% of parts and at least three parts. Replaces only those selected ensemble accents. | One form at a time, 2.4-second lifetime, at least 12 seconds and 16 bars between selections. |

The Octet has 11 shared arrivals, Mozart 4, and Beethoven 14. Vivaldi movements have zero to five; sparse music does not manufacture an ensemble event to satisfy a visual quota. Counts are properties of the current prepared scores, not hard-coded triggers.

`app/player.js` composes `luminous-wakes.mjs`, `woven-repeats.mjs`, and `ensemble-sculptures.mjs` behind the notation using the actual recording position. The accepted study geometry is preserved. Pattern detection exposes its existing `confirmedEnd` decision to the weave; musical interpretation is unchanged. V9 entrances, directional runs, held-note halos, unselected ensemble accents, and dynamics remain.

Filaments and weave stay inside their lanes and behind played notation. Shared forms may cross rows in that same played region; names and future notes remain clear. Focus shows the selected lane's filaments and weave, suppresses shared forms, and restores lane-local ensemble accents. The full recording continues. Reduced motion suppresses the new decoration. Seeking reconstructs the same image; ending fades leave no frozen artwork.

## Verification

Run the focused regression scripts:

```sh
node app/verify_wakes.mjs
node app/verify_weave.mjs
node app/verify_sculptures.mjs
node app/verify_visual_effects.mjs
```

The library script discovers all packaged piece pages and checks actual scores for deterministic replay, finite and bounded geometry, focus clipping, reduced motion, unchanged score/cue data, and clean endings. The individual scripts also cover ties, chords, unconfirmed repeat boundaries, delayed ensemble onsets, and synthetic dense workloads.

Integration checks completed on 5 October:

- All 15 movements passed pattern, runtime, and dynamics checks (45 runs); all four visual-effect scripts passed.
- Six 960 × 540 canvas frames across Octet, Mozart, and Beethoven matched the accepted three-effect study pixel for pixel, with background settings matched.
- Every player initialized in the browser and passed five seek/render checks, including the ending and a backward seek to the beginning. Instrument counts matched focus controls, no study controls appeared, and no browser errors were reported.
- Octet playback, pause, restart, focus, and reduced motion worked. Vivaldi Summer reached its natural recording end with Replay available and no residual decoration.
- The production package built successfully and included only the three accepted modules. Preference and all 17 share-metadata checks passed. Prepared music and source files have no changes.

Evidence is local and ignored under `scratch/visual-art-promotion/`: `library-effects.json`, `library-regressions.json`, `browser-verification.json`, and `main-octet.png`. These are technical checks and selected visual comparisons, not a new complete listening review.

## Experiment retirement

The study server on 8071 is stopped. The managed `visual-art-lab` worktree is archived through Codex, with a recoverable snapshot of its source and study notes attached to the original chat. Its rejected renderers and review UI are absent from the main app and static package. The discussion record remains available without keeping an experimental application running.
