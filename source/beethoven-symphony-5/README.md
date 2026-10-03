# Beethoven — Symphony No. 5, I. Allegro con brio

Checkpoint note, 3 October 2026: Lance authorized a local commit of these complete source inputs, recipes, and player support. Earlier preparation-only scope statements below describe the original build stage. The homepage now links to the separate local player; generated preview outputs remain ignored. Musical review and reuse limitations remain as documented. No deployment is included.

A separate preparation preview, authorized by Lance as Mosso's contrasting second piece on 2 October 2026. The accepted Mendelssohn assets and homepage are not replaced. Nothing is deployed or committed by this preparation.

## Preserved inputs

- `Beethoven_Op.67_1.mxl`: complete OpenScore Orchestra / Hauptstimme transcription, 18 individual parts and 502 written bars. Source revision and SHA-256 are in `provenance.json`. The source declares score CC0 1.0 Universal and annotations CC BY-SA (no version specified in the source declaration). Analytical lyric labels and colours are removed only in the derived score.
- `beethoven-5-1-fulda.ogg`: complete 436.022-second human recording by the Fulda Symphonic Orchestra, Simon Schindler, 10 March 2002. Original Wikimedia Commons file, released under EFF Open Audio License v1. See the exact source link in `about.html` and the original URL/hash in `provenance.json`.
- `performance-order.json`: bars 1–124, then 1–502. The recorded exposition return is supported by the opening pitch fingerprint around 1:26. There are 626 performed bars.
- `recipe.json`: part names, clefs, colours, portraits, written-bar map, and quarter-beat measure boundaries. Written bar 268 is a ten-quarter-beat cadenza in this transcription. It remains one bar; the complete performance spans 1,260 notated quarter beats.
- `timing-corrections.json` and `timing-review.md`: initial acoustic landmarks and the limits of that review. No visual effect is triggered by these bar numbers.
- `portraits/`: eight new built-in imagegen instrument assets, plus the four existing string portrait files. Exact generated prompts are in `portraits/prompts.json`. These are first-pass portraits for preview review; the winds and double bass retain a soft generated edge halo.

## Prepare and run

From the project root, using the existing environment and a fresh output folder:

```sh
OPENBLAS_NUM_THREADS=1 DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib \
  .venv/bin/python app/tools/prepare_piece.py \
  source/beethoven-symphony-5/recipe.json \
  --output scratch/beethoven-preview-v4 --cache scratch/beethoven-study
python3 scratch/beethoven-preview-v4/player/serve.py --port 8054 --no-open
```

The separate preview is http://127.0.0.1:8054/. The accepted Mendelssohn player remains http://127.0.0.1:8051/player.html.

The import preserves the original source, verifies every note/rest duration and sounding pitch, and gives each repeat pass unique event IDs. Clarinet, horn, and double-bass transpositions affect alignment pitches without altering written notes. Viewing notation is re-engraved in each lane's initial clef, including bassoon/cello passages originally using tenor clef, because the player uses fixed clefs. The original clef changes remain in the source MusicXML. Source beams are preserved. The 217 measured-repeat groups, including 53 chord groups, become 1,080 written-out note events. Incoming ties connect to the first subdivision without a new attack; outgoing ties attach to the last subdivision. Every expanded pitch retains its source ID and exactly covers its original duration. The complete viewing score has 13,150 note events.

## Review boundary

This is **ready for a preparation review only when its generated checks pass**, not an accepted second library entry. Before promoting it:

1. Listen through with the score, especially the opening pauses, exposition return, cadenza around 4:31–4:44, low-confidence passages, and final cadence.
2. Check readability of 18 individual lanes at the intended screen sizes. Pairing orchestral parts is not silently substituted for individual lanes.
3. Review ornaments in context. The timpani roll at written bar 479 retains its source trill/roll notation; no exact roll rate is inferred from its four strokes. Trills remain unexpanded. The import report identifies the retained roll.
4. Review the engraving's dotted expression extensions: Verovio reports unclosed MusicXML dashes in this source. Words and supported hairpins remain; the original MXL preserves the complete notation.
5. Review the new portraits in context before treating them as final library art.

Source checks: `.venv/bin/python app/tools/test_musicxml.py`. Shared preparation/alignment checks: `test_preparation.py`, `test_alignment.py`. Player checks are included in preparation; use the generated `review.json` for the exact run's results. `REVIEW.md` records verified source, acoustic, and browser evidence with its limits. No claim of perfect synchronization or isolated instrument audio is made.
