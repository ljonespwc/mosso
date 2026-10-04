# Vivaldi: Winter, RV 297

Source checkpoint of all three complete movements for local review. Each movement has an independent recipe, recording, notes/credits panel, timing-correction file, and generated review. These movements are not yet published; the separate existing-player UI release does not promote them. See `docs/four-seasons-local-review.md` for final builds and the 4 October UI refresh.

| Movement | Written / performed bars | Meter | Complete source recording |
| --- | ---: | --- | ---: |
| I. Allegro non molto | 63 / 63 | 4/4 | 208.840 s |
| II. Largo | 18 / 18 | 4/4 | 132.333 s |
| III. Allegro | 153 / 153 | 3/8 | 193.000 s |

All three have five separate notated parts: solo violin, orchestral Violin I, Violin II, viola, and cello/bass. The Mutopia bass staff is labelled “Organo e Violoncello.” The score supplies no separate keyboard realization. Mosso preserves that single original bass line, without invented keyboard attacks or additional doubling rows. Free trills remain notation, not a fabricated performance. Winter I’s explicit numeric `:32` shorthand is expanded at its specified rate; the original notation and source addresses remain available.

## Preserved sources

- [Mutopia Winter, edition 2010/02/08-351](https://www.mutopiaproject.org/cgibin/piece-info.cgi?id=351), typeset by its credited anonymous contributor from Performers’ Facsimiles, **CC BY-SA 3.0**. `reference/winter-lys.zip` and `lilypond/` retain the unchanged notation. `reference/winter-mids.zip` and `reference/winter-a4-pdfs.zip` retain independent published MIDI and printed notation.
- `harrison-winter-1.oga`, `harrison-winter-2.ogg`, `harrison-winter-3.ogg`: John Harrison, violin; Wichita State University Chamber Players; Robert Turizziani, conductor. Recorded at Wiedemann Recital Hall, 6 February 2000. [Harrison’s source/license page](https://johnharrison.cc/the-four-seasons/) specifies **CC BY-SA 4.0**. Exact Commons pages and source hashes are in `provenance.json` and each information panel.
- Winter III’s current Commons file is **193 seconds**. Its 2011 upload history documents a lossless trim; the older descriptive text still says 3:28. The current file contains the complete 153-bar movement. Mosso makes no additional musical or silence cut.
- The seven-part MusicXML candidate from PDMX/MuseScore 4586066 was used only for an initial timing comparison in ignored scratch. Its separately realized keyboard and bass were not adopted. The canonical notation is Mutopia.
- Portraits reuse the approved `source/instrument-miniatures/imagegen` collection. No new imagery or synthesized soundtrack was generated.

## Checked import

`adapter_winter.py` selects the complete movement and verifies all preserved LilyPond hashes before importing. It reuses `source/vivaldi-spring/import_mutopia.py`, a checked, non-executing LilyPond reader. Every imported note/rest retains its original file and line, instrument, written measure, and source-note ordinal. The original sources remain unchanged; the derived MusicXML/viewing score is CC BY-SA 3.0. These recipes enable shared meter-aware beam generation (`preserve_beams: false`) because the reader does not supply MusicXML beams. The adapter rejects the contradictory setting so a future rebuild cannot silently turn every short note into an individual flag.

Run `.venv/bin/python source/vivaldi-winter/test_winter.py`. It independently parses Mutopia’s published MIDI, merges source tie chains, and compares the full multiset of pitch, onset, and duration for all five parts in all three movements. Every one of the fifteen tracks matches, allowing six-decimal rounding of rational tuplets. This checks the complete note sequence, not just opening/ending bars. Published MIDI is used only as an independent notation fixture, never as player audio.

Sounded MIDI spans after merging ties: I 3,255; II 851; III 2,696. These figures differ from displayed records where ties or measured repetitions have their own notation. The preparation pipeline independently validates MusicXML/event correspondence and all bar boundaries.

## Alignment and review

`movement-N/timing-corrections.json` is the durable alignment input. Opening/ending estimates use short-window RMS inspection and harmonic pitch evidence. Winter III also constrains the Lento at bar 101 (118.80 s) and return to rapid motion at bar 120 (155.60 s); without those tempo-region constraints a single opening-speed fit shortened the late movement incorrectly.

These are reviewed acoustic estimates, not performer-labelled or listener-approved timestamps. Notes near the quiet opening, the Winter I double-stop/tremolo passage, Winter II’s final held note, and the Winter III tempo changes deserve listening review. The recording tail remains in each browser file. Per-movement `review.md`/`review.json` reports retain weak-match bars, onset audit candidates, inputs, and stage results.

## Rebuild

From the repository root, choose a fresh output directory for each movement:

```sh
OPENBLAS_NUM_THREADS=1 DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib \
  .venv/bin/python app/tools/prepare_piece.py \
  source/vivaldi-winter/movement-1/recipe.json \
  --output scratch/four-seasons/winter/review-1 \
  --cache scratch/four-seasons/winter/cache-1 --port 8081
```

Use `movement-2`/`movement-3` and distinct output/cache directories for the others. Serve the generated `player` directory as instructed in its review report. Automated readiness is separate from browser and full listening acceptance. Do not promote these local builds into the library until that review is complete.
