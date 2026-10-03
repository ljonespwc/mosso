# Summer finale: local preview review

Checked 3 October 2026. Latest build: `scratch/vivaldi-preview-v7/`; asset revision `dbaef6b5864bc329`; local preview <http://127.0.0.1:8056/>. Earlier builds are superseded. Recheck the listener before claiming the preview remains running.

## Automated evidence

- All nine preparation stages passed, including source completeness, alignment, engraving, input integrity, and the prepared player's pattern/runtime/dynamics checks.
- Five Vivaldi tests passed: original preservation, complete source-address coverage and exact pitch repairs, solo double-stop ownership, sustained tie chains, and the opening tempo glyph.
- The existing eight MusicXML, seven Mozart, and nine preparation tests passed. Mozart's existing trill-extension warnings remain its own review item.
- Active-player pattern and runtime checks passed. `git diff --check` passed.
- The corrected import contains all 130 bars in all five parts, 5,172 pitched records, and 251 rests. Its 5,165 attacks exclude seven tied continuations.
- The independent onset check matched 889 dense candidates and left 16 unmatched. There were no isolated candidates. Dense matches can select adjacent attacks; this is not proof of individual-note accuracy. See the generated `review.md` for weak-match passages.

## Browser evidence

The in-app browser loaded the complete player at a 1532 × 1446 CSS-pixel viewport. Playback advanced, seeking worked in both directions, and the five separate instrument labels and portraits rendered. Checks covered the opening, the solo double-stop passages around 0:59 and 1:28, and the cello passage around 1:52.

Solo/cello focus highlighted the intended instrument while the same unmuted audio continued. The information panel showed the Vivaldi context, More scrolled, and Recording, score & sources expanded. Northern light loaded as a score background. Playback from 2:30 continued through the natural recording tail to 2:39, Bar 130, and Replay; the audio element reported `ended: true` with no error. Those interaction/ending checks used build v6; v7 changes only the opening tempo glyph and was reloaded and checked for playback, seeking, focus, panel layout, and the corrected symbol. No browser console warnings or errors were captured.

Fullscreen activation did not enter fullscreen in this in-app browser session. No fullscreen implementation was changed; this run does not establish fullscreen or physical-device coverage. Reduced-motion behavior passed the pattern checks, not a separate browser emulation.

Screenshot: `scratch/vivaldi-work/player-review.jpg`. It shows the final build with the opening effects and information panel. Acoustic review informed four explicit timing anchors; a full human listening acceptance is still needed.

## Isolation

Mendelssohn's score/audio and the existing Mozart/Beethoven prepared score hashes match their pre-task values. Homepage files changed independently during the work and were not edited here. Existing dirty work remains in place. No commit, promotion, homepage listing, or deployment was performed.
