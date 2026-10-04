# Summer I and II: complete local review builds

These two complete movements join the accepted Summer III without replacing it. They use the same John Harrison / Wichita State University Chamber Players / Robert Turizziani performance cycle. No new synthesized audio, combined parts, shortened music, homepage listing, or deployment.

| Movement | Bars | Quarter-note beats | Full recording |
| --- | ---: | ---: | ---: |
| I. Allegro non molto | 173 | 315 | 302.093333 seconds |
| II. Adagio — Presto | 22 | 88 | 107.720000 seconds |

Both retain five independent notated parts: solo violin, orchestral Violin I, Violin II, viola, and cello/bass. Figured bass is preserved in the source archive; a keyboard realization is not invented.

## Durable inputs

Recipes, complete audio, exact recording URLs/hashes, listening notes/credits, and acoustic alignment anchors are in `movement-1/` and `movement-2/`. `remaining-movements-provenance.json` pins the original Mutopia archive and unchanged extracted `lilypond/` files. The existing Summer III `recipe.json`, recording, MusicXML, correction map, and hosted assets are untouched.

[Mutopia edition 2010/02/08-336](https://www.mutopiaproject.org/cgibin/piece-info.cgi?id=336), typeset by smailliw from Performers’ Facsimiles, is CC BY-SA 3.0. The checked MusicXML/viewing score has the same license. [John Harrison’s recording page](https://johnharrison.cc/the-four-seasons/) identifies CC BY-SA 4.0. The audio files are complete historical Commons revisions, explicitly identified by their download URLs and hashes; no extra cut or fade is applied. Browser copies are AAC transcodes.

`adapter_summer_movements.py` uses the checked, non-executing `source/vivaldi-spring/import_mutopia.py`. Every event retains its source file, line, part, and written measure. Summer I changes 3/8 → 4/4 at bar 31 → 3/8 at bar 52; its final bar includes the explicitly notated cadenza, extending that bar to 4.5 quarter beats. Summer II preserves its final solo tie from beat 75.75 through 88 without another attack.

The derived engraving prints required accidentals under the fixed initial key, retains actual pitches, prints tuplet ratios, and places changing meters in the moving score. Original keys/meters remain in source MusicXML. Four Summer I grace notes remain visible with zero-duration timing; their performed attacks are not fabricated.

## Verification

Run `.venv/bin/python source/vivaldi-summer/test_remaining_movements.py`. All ten instrumental streams match Mutopia’s independently published MIDI on pitch, onset, and tied duration after normalizing only the four MIDI-realized grace-note windows to their written durations. The MIDI is a notation fixture, never the player soundtrack. Source preservation and the final Summer II tie chain have explicit checks.

The first unconstrained alignment compressed Summer I’s quiet opening and stretched Summer II’s fast interruptions. Durable `timing.json` anchors now constrain the actual tempo regions using harmonic pitch-template scans and short-window RMS/flux evidence. Summer I bar 31 is around 60.56 seconds, bar 52 around 100.84, and the final release around 297.5. Summer II’s four Presto interruptions begin around 15.34, 39.38, 77.38, and 95.84 seconds. The recordings retain their natural tails.

These are acoustic estimates, not listener-approved boundaries or a claim of exact independent instrumental timing. Review the long opening fermata, both meter changes, Summer I’s four grace notes, Summer II’s abrupt interruptions, and both final releases while listening. The generated reviews retain weak-match bars and independent onset-audit results.

## Rebuild

Use a fresh output folder and separate cache per movement:

```sh
OPENBLAS_NUM_THREADS=1 DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib \
  .venv/bin/python app/tools/prepare_piece.py \
  source/vivaldi-summer/movement-1/recipe.json \
  --output scratch/four-seasons/summer/new-review-1 \
  --cache scratch/four-seasons/summer/cache-1 --port 8060
```

Use `movement-2` and its own output/cache for II. Final preview paths and browser evidence are recorded in `docs/four-seasons-local-review.md`. Listening acceptance remains separate from automated preparation.
