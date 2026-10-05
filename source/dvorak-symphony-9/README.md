# Dvořák: New World Symphony, complete finale

Local preparation of Symphony No. 9 in E minor, Op. 95, IV. Allegro con fuoco. Lance selected it on 5 October 2026 to review the accepted visual effects with a larger orchestra. Lance confirmed permission to publish the DuPage recording and authorized committing, pushing, and deploying Dvořák, its homepage card/shared player, and all selected background defaults on 5 October 2026.

## Local homepage and shared player, 5 October 2026

Review [the homepage card](http://127.0.0.1:8057/#dvorak-piece) and [the shared player](http://127.0.0.1:8057/pieces/dvorak-symphony-9/). The 98 files in `app/pieces/dvorak-symphony-9/assets/` match the final v4 preparation byte-for-byte. The HTML uses the shared app's current runtime, brand assets, and controls. Amber auditorium is the declared default; saved visitor choices still override it. The original standalone preview at port 8061 remains available.

The card identifies the complete finale, 11:14 duration, and full orchestra. Its generated trombone macro follows the accepted homepage artwork style; master, exact prompt, references, and WebP export are under `../homepage-art/`. `about.html` is the source of truth for listening guidance, composer context, and credits. The local packaged player and standalone preview contain the same panel.

Release preparation replaces local-preview/noindex with the canonical `/pieces/dvorak-symphony-9/` URL and a dedicated social card. Its score poster uses seconds 647–649, staves 15–24, and the accepted still-image colour treatment. Source metadata is in `../share-cards/cards.json`. After permission confirmation, the credit line was changed from “Local evaluation” to “Complete finale”; only `backdrop.webp`, `foreground.webp`, the credit text in `score.json`, and the asset revision changed. All notes, timing, tiles, atlases, energy, and audio remain identical to v4. The new revision is `d12b35fe0d0218f6`. The MIT source notice is included in the expandable player credits.

## Inputs

- **348 written/performed bars, 4/4, 24 independent parts.** Two flutes, two oboes, two clarinets, two bassoons, four horns, two trumpets, three trombones, timpani, cymbals, and five string parts. Instruments absent from this movement are not invented as empty lanes. This is the complete finale, not the complete four-movement symphony.
- **MusicXML:** `Dvorak_Op95_4.musicxml`, preserved byte-for-byte from [S3 Symbolic Symphony Set](https://github.com/iis-mctl/mctl-symphony-dataset), commit `f845a46314fc603259bbe9bdf773a7bb2d235295`, path `symbolic_symphony_set/dv4/sheet.xml`. SHA-256: `c000fce48720291a25ba0aebdf68a46da26226816e98a161d67635fb7bd7abbf`. The repository's MIT license is preserved in `S3-LICENSE.txt`. Its supplied PDF uses combined orchestral staves; the XML has separate players.
- **Printed reference:** `Simrock-reference.pdf`, [IMSLP #405834](https://imslp.org/wiki/Special:ImagefromIndex/405834), a reprint of the original Simrock edition. The complete symphony is included; the finale begins at PDF page 55 (printed page 233). `S3-reference.pdf` is the research repository's supplied rendering.
- **Recording:** DuPage Symphony Orchestra / Barbara Schubert, Wentz Concert Hall, 12 February 2012; recorded by Eric Pancer. [Archive item](https://archive.org/details/dso20120212), file `dso20120212-005-dvorak-symphony-no9-mvtIV.mp3`, preserved as `dupage-finale.mp3`. Duration 673.690476 seconds (11:14), stereo 44.1 kHz. SHA-256: `4e0896827fe17a84409915bbfd980bcb19d3f79d5bf3c0945ae6456a257ec8c1`.
- **Publication permission:** the archive declares CC BY-SA 3.0 US and notes that the recording is unofficial and presented for educational purposes. Lance explicitly confirmed permission to publish on 5 October 2026 after this discrepancy was raised. That is user-confirmed permission, not an independently obtained clearance document. Original archive metadata remains in `recording-metadata.json`; the source license, Eric Pancer attribution, and no-endorsement statement remain in the player.

## Checked interpretation

`adapter_dvorak.py` is pinned to the original XML hash. It preserves the source, corrects a derived copy, and records every changed source address in `import-report.json`.

1. **Timpani octaves:** 74 written B3 and 64 G3 notes in S3 become B2/G2. The independent mike320/PDMX transcription agrees at matching onsets. Printed reference examples: bar 9, printed p. 234 / PDF 56 (B2), and bars 91–92, printed p. 240 / PDF 62 (G2). The 138-address correction is confined to the pinned timpani part; it is not a global pitch-range rule.
2. **Both flutes, bar 91:** printed p. 240 / PDF 62 has a whole-note D6 trill under the continuing `a2` indication. S3 puts flute I an octave too high and gives flute II overlapping events extending beyond the measure. Both are restored to the printed whole-note trill. Original flute II note addresses remain attached to the derived note. No trill oscillations are fabricated.
3. **Measured repetition:** explicit one/two-stroke unflagged shorthand uses the shared importer. This edition's 584 one-stroke eighth-note symbols additionally expand to measured sixteenths. Every expanded interval and pitch is checked against its source event, including chords and tuplets.
4. **Rolls and unmeasured ornaments:** all timpani roll symbols remain unexpanded, including the three two-stroke symbols. Three-stroke free string tremolos and other ornaments stay written. These are long written events, not claimed individual bow or mallet attacks.
5. **Cymbals:** three notated events in bars 64–66 form one tie chain and one attack. MusicXML `<unpitched>` remains unpitched in the event data. Its one-line staff and percussion clef remain visible.
6. **Transposition:** sounding pitches drive alignment; written pitches, clefs, and original transposition are retained. The source's two clarinets have different written transpositions, so their written unisons need not look identical. As with existing players, the viewing score uses fixed initial clefs/keys and prints the needed accidentals.

All four horn players and all three trombone players remain separate. No combined staff is split by guessing chord order. The original PDF, XML, correction record, and source IDs make the viewing score reviewable.

## Rebuild and review

```sh
DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/opt/cairo/lib .venv/bin/python app/tools/prepare_piece.py \
  source/dvorak-symphony-9/recipe.json \
  --output scratch/prepared-dvorak-finale-next --port 8061
```

Use a fresh output folder. The command produces its own player, copies the current accepted effects, and preserves the existing hosted pieces. Start the generated `player/serve.py` on an available local port. Keep recording corrections in `timing-corrections.json`, not in the player.

Automated source checks: `DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/opt/cairo/lib .venv/bin/python app/tools/test_dvorak.py`. Also run the shared preparation, notation, alignment, pattern, and runtime checks.

The first alignment pass placed the opening at 1.44 seconds and score end at 668.56 seconds. Its independent spectral-flux audit found 183 coordinated attack candidates (median nearest-onset difference 47.6 ms) and 31 isolated candidates (53.4 ms), but missed the final chord. A wider onset inspection found the bar-347 attack at 658.992 seconds and the final chord at 660.249 seconds, roughly 0.39 seconds earlier than the automatic map. These two waveform-derived anchors are recorded in `timing-corrections.json` and constrain the rebuilt map. They are acoustic evidence, not performer-labelled ground truth. Priority listening passages remain bars 62–72 (about 1:46–2:06), 152–156 (4:26–4:35), 313–324 (9:41–10:14), and the final chord (11:00 onward). Read the final generated review for the current timing statistics.

Instrument generation uses the built-in Image Generation tool. The first trombone was rejected by Lance; `imagegen/trombone.png` is the revised long-slide portrait. Exact prompts, attached references, original paths, dimensions, alpha bounds, and hashes for it and the cymbals are in `../instrument-miniatures/dvorak-prompts.json`. Original generated pixels are unchanged. The tiny playing/resting comparison is in ignored `scratch/dvorak-preparation/portrait-review.png`.

## Final local preview and verification

The complete corrected build is `scratch/prepared-dvorak-finale-v4/`, with `review.json` marked `ready-for-review`. Its standalone player is served at http://127.0.0.1:8061/. It exports 21,189 timed notes, plus 40 grace notation events, across 84 score tiles and nine sprite atlases. The original recording tail remains intact. Its subsequent local integration is described above; existing players and public routes are untouched.

The final onset audit matched 184 coordinated attacks (median absolute nearest-onset difference 45.4 ms, 90th percentile 92.3 ms) and 32 isolated attacks (44.6 ms / 81.6 ms). Bar 347 maps to 659.00 seconds and bar 348 to 660.24 seconds, each within 10 ms of its detected peak. These nearest-onset statistics are a diagnostic, not proof of exact tracking of every instrument. Listening review remains necessary; the agent's browser playback checks were muted.

Passing checks: 49 shared Python preparation tests, ten Octet interpretation tests, the Dvořák source suite, existing pattern/runtime regressions, and all fifteen packaged players' visual-effect checks. The generated build's pattern/runtime/dynamics checks passed, and its visual-effect suite was run separately after export (37 representative frames, eight shared arrivals, bounded geometry, deterministic seeking, focus, reduced motion, and clean endings). Future preparation runs include this effect check automatically.

Browser review verified all 24 rows and controls at 1440×900 and 1920×1080, seeks across the movement, trombone and cymbal focus, reduced motion, panel scrolling and source disclosure, and muted playback through the natural 11:14 end. No page console warnings/errors were reported. Fullscreen entry and viewport bounds worked; its emulated-viewport screenshot was distorted by the in-app browser and is not a visual pass. The fit-all layout is deliberately unchanged: with 24 lanes, notation is small on laptops and smaller again with the panel open. Audio range requests return HTTP 206.

Evidence: ignored `scratch/dvorak-preparation/`, including `player-1920.jpg`, `panel-1440.jpg`, and `browser-review.json`. The final browser state is paused at 0:00, unmuted, with no focus and temporary test overrides removed. Nothing has been committed, pushed, or deployed for this task.
