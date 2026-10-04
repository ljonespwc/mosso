# Vivaldi: Autumn, all three movements

Local preparation for review. Accepted players and production remain unchanged. Original human recordings and notation are preserved.

| Movement | Written / played bars | Meter | Complete recording | Viewing notes |
| --- | --- | --- | --- | --- |
| I. Allegro | 115 / 115 | 4/4 | 304.226644 seconds (5:04) | 3,129 |
| II. Adagio molto | 45 / 45 | 3/4 | 152.693333 seconds (2:33) | 276 |
| III. Allegro | 157 / 157 | 3/8 | 201.16 seconds (3:21) | 3,000 |

Solo violin, orchestral Violin I, Violin II, viola, and cello/continuo bass remain five independent parts. This edition indicates no repeats. Solo double-stops stay within their own row. The bass staff includes the written continuo line; no independent keyboard realization is invented. Portraits reuse the approved Mosso miniatures.

## Preserved sources

- `reference/autumn-lys.zip` and byte-identical extracted files in `lilypond/`: [Mutopia-2010/02/08-350](https://www.mutopiaproject.org/cgibin/piece-info.cgi?id=350), maintained by smailliw, based on Performers' Facsimiles. CC BY-SA 3.0. Original files remain unchanged.
- `reference/autumn-mids.zip`: independently compiled, published MIDI from the edition, used only to verify pitch/onset/duration coverage, never as the soundtrack.
- `reference/autumn-a4-pdfs.zip`: printed score and parts, including the solo part used to check the octave normalization below.
- `harrison-autumn-{1,2,3}.oga`: John Harrison, violin; Wichita State University Chamber Players; Robert Turizziani, conductor. Complete live performances at Wiedemann Recital Hall on 6 February 2000. The copyright holder confirms CC BY-SA 4.0 on [his source page](https://johnharrison.cc/the-four-seasons/). Original Commons URLs, durations, and hashes are in `provenance.json`. Browser files are full-length AAC transcodes with original beginning and room decay.
- `about-{1,2,3}.html`: individual listening guides, composer/context notes, links, and credits. Context follows the preserved sonnet/score and the linked LA Phil/New Jersey Symphony program notes.

The whole-cycle PDMX MusicXML candidate was not adopted because its dataset row flags a license conflict. These builds derive MusicXML from the openly licensed Mutopia originals through the checked family converter in `source/vivaldi-spring/import_mutopia.py`.

## Conversion and musical checks

`adapter_autumn.py` enforces complete movement counts, meter, five parts, clefs, and preserved source hashes. Every derived note retains its LilyPond filename and line. Generated `prepared/assets/source-score.musicxml` contains the imported score; `display.musicxml` is its viewing derivative.

The shared reader preserves ties, multiple solo voices, rests, slurs, fermatas, and tuplets. Trill glyphs retain their notation without guessed attacks. Autumn III has explicit LilyPond `:32` tremolos and inherited `:` rates. Those precisely specified 32nd-note repetitions expand deterministically: 2,604 source records become 3,000 viewing notes. This does not infer a rate from an ambiguous three-stroke MusicXML glyph.

The viewing score prints accidentals from the preserved written pitches, including cancellations within each measure; source courtesy signs remain. This matters because pitch alterations alone do not produce visible accidental glyphs in Verovio. Explicit tuplet boundaries follow the source's rhythmic spans, including mixed note values. Final engraving checks confirm 165/51/83 visible accidental signs and 28/0/84 visible tuplet numbers across movements I/II/III.

One bounded converter correction is necessary in Autumn I. Python-ly's relative-pitch conversion reads the old simultaneous-voice syntax in solo bars 24-27 an octave too low. `conversion-corrections.json` lists all 48 affected notes, expected pitches, original locations, and corrected pitches. Only generated XML/events are normalized. The higher octave is confirmed by printed solo page 1 and independently compiled MIDI; the original source is untouched.

`test_autumn.py` checks all fifteen parts against published MIDI, merging tied continuations. Pitch/onset/duration multisets match exactly: 3,111 attacks for I, 187 for II, and 2,582 for III before shorthand expansion. Tests also verify immutable source bytes, XML/event agreement, complete separate parts, source addresses, the explicit tremolo rate, and all eight first-movement trill marks.

## Timing review

Reproducible acoustic corrections live in `timing-{1,2,3}.json`; their basis is recorded in `provenance.json`.

- **I:** unconstrained alignment compressed the sleepy Larghetto and missed the final Allegro return. Anchors now constrain bar 89 (3:23.46), bar 106 (4:38.18), final chord (4:57.76), and release (4:59.26). The full 5:04 recording remains. The audit matched 328 ensemble candidates, including 267 isolated candidates: median absolute difference 24 ms, p90 48.76 ms.
- **II:** muted held strings offer little sharp onset evidence: only two isolated ensemble candidates match. Harmonic-pitch inspection covers successive entries and late chord changes. The final release anchor is 2:30.36, leaving the complete room tail. Slow ties and audible continuo particularly need human listening review.
- **III:** opening/ending anchors preserve the performance, final fermata, and room decay. The audit matched 347 ensemble candidates, 168 isolated: median absolute difference 26.95 ms, p90 62.51 ms. Dense solo repetitions, tuplets, and final slowing still need listening review.

These are heuristic correspondences, not performer-labelled timing or independent tracking of every player. Source editorial questions, including an accidental in I and a passing note in III, remain as printed rather than being silently resolved.

## Rebuild

From the repository root, choose a fresh output directory:

```sh
OPENBLAS_NUM_THREADS=1 DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib \
  .venv/bin/python app/tools/prepare_piece.py \
  source/vivaldi-autumn/recipe-1.json \
  --output scratch/four-seasons/autumn/new-preview-1 \
  --cache scratch/four-seasons/autumn/cache-1 --port 8059
```

Use `recipe-2.json` and `recipe-3.json` with independent output/cache folders. Source regressions:

```sh
OPENBLAS_NUM_THREADS=1 .venv/bin/python source/vivaldi-autumn/test_autumn.py
```

Current local builds:

- `scratch/four-seasons/autumn/preview-1-v2/player/`
- `scratch/four-seasons/autumn/preview-2-v3/player/`
- `scratch/four-seasons/autumn/preview-3-v2/player/`

Each parent directory has `review.md` and `review.json` with stages, hashes, weak-match passages, and audit limitations. Browser/listening acceptance remains separate from automated `ready-for-review`. The coordinating agent collects the playable pages into one local review surface. No commit or deployment is included.
