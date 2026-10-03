# Mozart: Piano Concerto No. 21, K.467 — II. Andante

Checkpoint note, 3 October 2026: Lance authorized a local commit of these complete source inputs, recipes, and player support. Earlier preparation-only scope statements below describe the original build stage. The homepage now links to the separate local player; generated preview outputs remain ignored. Musical review and reuse limitations remain as documented. No deployment is included.

Complete **104-bar** preparation preview with the **495.28-second human recording** by Robert Casadesus, the Philharmonic-Symphony Orchestra of New York, and Charles Munch. Local evaluation only; not promoted to the library, committed, or deployed.

## Presentation and sources

There are **13 independently selectable instruments and 14 staves**: flute; oboe I/II; bassoon I/II; horn I/II; piano; violin I/II; viola; cello; double bass. The piano alone spans two connected staves, with one colour, portrait, centred label, activity state, and focus region. The full ensemble recording continues during focus. The current fit-all layout is retained.

The first native MusicXML candidate combined wind pairs. Lance explicitly rejected carrying those combinations into the player. The final assembly uses six separately encoded wind parts, not copies of a shared row or guesses based on chord pitch order.

- `Mozart_K467_2.mxl`: original Yiako187 transcription from the official PDMX archive. PDMX metadata assigns CC0 to this file; original bytes and checksum are preserved.
- `winds/02.md2`–`07.md2`: original separate oboe, bassoon and F-horn parts from the pinned MuseData Mozart repository, revision `51c534f8deebe0dceb91e7bba76dea97aed73bca`. Its transfer document identifies the DWP/NMA encoding. Redistribution terms are not verified; these files are **not** covered by PDMX's CC0 claim.
- `winds/*.musicxml`: checked conversion of those six single-staff parts. `winds/conversion.json` records hashes and every parsed source event. `winds/convert.py` reproduces them using isolated music21 10.5.0. Normal preparation does not require music21. Seven explicit opening-of-bar grace notes ignored by the parser are restored from the raw MuseData records and included in the comparison. The attempted multi-staff piano conversion lost staff identity and was rejected; native MusicXML supplies the piano instead.
- `casadesus-andante.mp3`: complete Taju archive track, without synthesized replacement or a side join. The archive dates the release approximately 1953–1956 and marks it Public Domain Mark 1.0. IMSLP lists this recording as non-public-domain in the US. The archive claim does not establish worldwide distribution permission.
- `provenance.json`: exact URLs, original hashes, archive claims, conversion provenance, and the 1878 Breitkopf & Härtel printed-score comparison reference.

## Reviewed derivation

`adapter_mozart.py` is pinned to the original archive hash. It retains source part, measure, note ordinal, staff and voice, including source ordinals joined into a visible sustain. The original archive is never edited.

- Measured triplet shorthand expands at its explicit ratio. Chords stay simultaneous; ties attach only at their boundaries. Tuplet numbers and brackets survive retiming.
- Hidden MIDI trill attacks are omitted. Explicitly tied hidden continuations join their visible parent. Printed closing notes remain grace notation without invented timed attacks. No pedal resonance is fabricated.
- Six confirmed pitch errors are corrected through `notation-corrections.json`: piano bars 66 and 87, violin I bar 40, and three violin II shorthand heads in bar 19. Each entry names the unchanged source position, expected original pitch, corrected pitch, and printed-score evidence; the MuseData comparison agrees.
- Horn conversion restores written pitches a perfect fifth above sounding pitches and records the MusicXML transposition. Complete per-note checks cover rests' spacing, grace notes, durations and ties.
- Viewing notation retains the existing player's fixed-clef convention. Original clef changes remain in the archive and imported source; pitches are re-engraved into fixed treble/bass clefs. Changing-clef playback from the original plan is **not implemented**.

## Rebuild a separate preview

From the project root with the existing source-stage environment:

```sh
OPENBLAS_NUM_THREADS=1 DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib \
  .venv/bin/python app/tools/prepare_piece.py \
  source/mozart-piano-concerto-21/recipe.json \
  --output scratch/mozart-preview-next --cache scratch/mozart-cache --port 8055
python3 scratch/mozart-preview-next/player/serve.py --port 8055 --no-open
```

Use a new output folder for each build. Stop only the preceding Mozart server before reusing its port. The report names the port but does not start a server. Mendelssohn and Beethoven remain separate. No homepage entry is added.

The new piano portrait and its generation prompt are in `portraits/`. Other portraits reuse existing orchestral artwork.

## Review boundary

This is for listening and presentation review, not a verified critical edition or a claim of perfect per-note synchronization. Import integrity establishes correspondence with the chosen inputs. Alignment uses mixed ensemble audio and requires listening acceptance.

Review the lower-staff piano entrance in bar 23 and melody entrance in bar 24 (approximately 1:47 and 1:52), the ornaments, bar 71's low pitch-match region around 5:33, and the final slowing/release. `timing-corrections.json` remains empty until a correction is supported by acoustic or listening evidence. The generated report lists exact times and weak matches.

Edition differences still to review against the performance:

- Opening piano continuo notes occur in MuseData but not the native edition or the 1878 printed orchestral opening. This preview follows the native solo entry in bar 23.
- Piano bar 37's opening duration and bar 44's ornament rhythm differ between encodings. No speculative alteration was made.
- Bassoon I bar 55 is C3 in its independent MuseData part versus E3 in the combined transcription/1878 scan. The preview retains the independent part pending musical review.
- The reference comparison counted duplicate viola unisons in bars 19 and 44. The native edition is retained rather than adding duplicate attacks.
- Verovio reports three unresolved trill-extender endpoints. Trill symbols survive; extension lines are not fully supported, and no guessed attacks are added.

## Checks

```sh
DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib .venv/bin/python app/tools/test_mozart.py
.venv/bin/python app/tools/test_musicxml.py
.venv/bin/python app/tools/test_alignment.py
.venv/bin/python app/tools/test_preparation.py
.venv/bin/python source/mendelssohn-octet/test_interpretation.py
node app/verify_patterns.mjs
node app/verify_runtime.mjs
node app/verify_dynamics.mjs
```

The preparation command also checks patterns, runtime and dynamics against the new piece. Grand-staff tests cover separate wind events, source identity, transposition, independent piano voices, simultaneous staves, tuplets, reviewed corrections, geometry and shared activity. Musical acceptance and distribution review remain separate.
