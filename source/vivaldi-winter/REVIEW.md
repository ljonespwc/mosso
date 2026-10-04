# Winter local preparation review

All three complete movements are prepared separately for local browser and listening review. No changes were made to hosted player assets, the homepage, or production.

## Source evidence

The preserved Mutopia sources contain 63, 18, and 153 measures respectively, in each of five independent parts. All 15 imported tracks match the independently published Mutopia MIDI exactly in pitch, note onset, and duration, after merging ties and rounding rational tuplets to six decimals. Source addresses are retained on every pitched note and rest. This proves conversion against this edition; it does not establish that this historical edition is free of editorial errors.

Original pitched records/rests: I 3,262/140; II 868/10; III 2,792/359. Tie continuations: I 7; II 17; III 96. Winter I has 46 precisely specified numeric `:32` or inherited `:` shorthand records. The viewing score expands those measured repetitions to 3,728 displayed notes. Trills are retained without invented attacks. Winter II and III display 868 and 2,792 note records.

Full human recording lengths are 208.840, 132.333, and 193.000 seconds. Browser transcodes keep the entire current source files, including the natural beginning and tail. The shorter current Winter III Commons file was losslessly trimmed by its uploader in 2011; the score coverage remains all 153 bars. This distinction is recorded in provenance.

## Timing evidence and limits

Each movement uses harmonic recording-to-score alignment plus durable acoustic constraints. Edge values are estimates from short-window RMS envelopes and pitch matching. Final notated releases are placed at 204.82, 128.00, and 190.84 seconds, leaving each source recording’s tail audible.

Winter III needed explicit timing regions. A single opening-tempo fit ended at 169.68 seconds, missing the slowing central passage. Constraints at bar 101 (118.80 seconds) and bar 120 (155.60 seconds) retain the full Lento and return to Allegro. Strong local pitch-pattern fits constrain the orchestral entry and later distinct phrases at bars 21, 25, 40, 51, and 70. `scratch/four-seasons/winter/section-fit.txt` preserves the candidate-fit evidence; `audio-edges.png` shows the recording edges. These are acoustic estimates, not listening acceptance or ground truth for individual performers.

Review especially:

- I: the quiet staggered opening; exposed solo passages around bars 29–31; the double-stop/measured-tremolo passage in bars 47–56; final fermata.
- II: melody trills, plucked accompanying violins, and the held ending. The onset audit has 98 isolated matches with median 25 ms and p90 65 ms, with five unmatched candidates.
- III: first orchestral entry at bar 21; the slow stepping passage at bar 25; the rapid return at bar 51; ice-breaking passage near bars 89–100; Lento at bar 101; Allegro at bar 120; final fermata.

Successful automated stages are preparation evidence. Browser playback, seeking, focus, fullscreen, and a full listening pass remain separate acceptance checks by the coordinating agent and Lance.

## Local builds

- I: `scratch/four-seasons/winter/final-beamed-1/player`
- II: `scratch/four-seasons/winter/final-beamed-2/player`
- III: `scratch/four-seasons/winter/final-beamed-3/player`

Each build includes `review.md` and `review.json`. Earlier Winter III attempts remain ignored diagnostics: v1 correctly stopped after a provenance-file change during preparation; v2 was playable and then superseded by the stronger internal timing constraints in v3. The final builds retain those timing inputs and add the shared explicit accidental and tuplet-number engraving fixes. All source-event data is unchanged.

Run `node app/verify_patterns.mjs <player>/assets/score.json`, `node app/verify_runtime.mjs <player>/assets/score.json`, and `node app/verify_dynamics.mjs <player>/assets` for each generated player. Run `.venv/bin/python source/vivaldi-winter/test_winter.py` for source/MIDI parity.

## Final engraving verification

Fresh final builds contain 124, 24, and 239 actual accidental glyphs respectively; Winter III has all 15 printed tuplet numbers. Earlier exports omitted some accidental signs and tuplet labels even though pitches/durations were correct. Parsed source-event arrays match the previous complete builds exactly, and all 15 independent MIDI tracks still match. `scratch/four-seasons/winter/engraving-comparison.json` records the before/after glyph counts; `final-tool-hashes.json` pins the shared converter and notation exporter used for these rebuilds.

## Beam rendering correction

Browser review caught individually flagged notes in the earlier final builds: these LilyPond-derived MusicXML files contain no supplied beam elements, so preserving source beams skipped the shared beaming stage. All three recipes now set `preserve_beams: false`; the checked adapter rejects `true` and a regression test covers that contract. Fresh `final-beamed-N` builds contain 890, 251, and 420 rendered SVG beam groups, respectively. Source-event data is unchanged. `scratch/four-seasons/winter/final-beam-verification.json` records XML and SVG counts. The earlier `final-N` folders are superseded.
