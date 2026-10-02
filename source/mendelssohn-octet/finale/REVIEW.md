# Complete-finale verification — 2 October 2026

Status: implemented and mechanically verified; Lance's listening acceptance remains pending. Active browser asset revision: `e7bab928806016a9`. The accepted excerpt is preserved in commit `a67f5a7`, and its source-stage assets are unchanged.

## Source and preparation

- Eight parts, each with all 429 bars. The opening matches the accepted excerpt's pitch, duration, tie, and measured-repeat interpretation.
- 9,806 imported source note records become 10,910 viewing-score note records: 10,866 timed notes and 44 grace notes preserved as notation without guessed attacks. Measured-repeat expansion covers 368 groups.
- The source MusicXML retains voices, ties, slurs, dynamics, articulations, grace notes, trills, turns, and their accidental signs. Explicit alternating tremolos retain source-line and iteration provenance.
- The original human recording is 376.630958 seconds; the browser transcode is 376.631 seconds. No artificial lead-in or excerpt fade is added. The score's final written rest ends at aligned time 375.90 seconds.
- Original audio SHA-256: `e6c3c3680a6822d970f12c1990b44502e97d29b884047434d1c45bc4b84ceb0c`.
- The documented source-to-browser build completed successfully. Import, expansion, alignment, and onset reports are in `assets/`; runtime reports are beside this file.

## Automated checks

All 17 Python tests passed: eight legacy interpretation checks, five complete-score checks, and four reusable alignment checks. Pattern, runtime, and dynamics JavaScript verification passed against the full finale. Source event fields were checked against browser events, and original source-stage assets have no Git changes.

The separate onset detector matched 654 coordinated attacks. Its 152 isolated candidates had a median absolute difference of 21.5 ms and a 90th percentile of 61.21 ms. Dense passages are more ambiguous: the full matched set's 90th percentile was 101.5 ms. Seventeen candidates had no detected match. These are heuristic correspondences within a 120 ms search window, not performer-labelled ground truth or a per-note accuracy guarantee. See `assets/onset-checks.json` for every candidate and `assets/alignment-report.json` for weak pitch-match regions.

## Browser checks

The local in-app browser loaded all 429 bars and showed 6:17. Forward/backward seeks covered the opening, middle, later ornament passages, and final bar. Nine sampled exact-time frames were identical when revisited in reverse order. Focus and fullscreen controls worked. Reduced-motion preference detection was checked, with effect suppression covered by the pattern checks. No console errors or warnings were observed.

The full recording ran from the beginning to its natural end at normal playback rate. This was a muted playback/runtime check, not a listening review. Waiting/stalled event instrumentation began at 29.145 seconds and recorded zero events thereafter. At completion, the effect cache remained capped at 256, two score tiles were retained, and no tile requests remained pending.

That full run and the nine-frame replay check preceded the final ornament-artwork and endpoint-label rebuild; the recording and timed musical events were unchanged. The rebuilt asset revision was subsequently checked at the opening, a later ornament passage, and the end. The final position displayed 6:17 / 6:17 and Bar 429 / 429. At the final inspection, the player was already running in fullscreen on the final revision with no console errors; it was left uninterrupted.

A final Retina draw sample used a 1530 × 1103 viewport at device pixel ratio 2 with an actual 2960 × 1665 canvas. Across 80 samples near three minutes, JavaScript draw time was 0.2 ms median and 1.6 ms at the 95th percentile. This measures draw submission on this machine, not complete rendering frame rate. Three tiles were retained and none pending. Temporary viewport and motion overrides were restored.

Raw local browser measurements and screenshots are retained in ignored `scratch/full-finale/`. These checks demonstrate the real eight-part, six-minute performance; they do not establish arbitrary-score ingestion, larger real ensembles, or perfect musical synchronization.

## Next review

Listen through the complete finale and note any visually early/late passages. Use reviewed beat/time anchors for corrections where needed. Choose a contrasting second piece before generalizing the edition-specific importer or adding library navigation. The reusable preparation workflow is documented in `docs/adding-a-piece.md` at the project root.
