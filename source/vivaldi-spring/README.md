# Vivaldi: Spring, RV 269 — all three movements

Complete-movement source preparations checkpointed for local review. Hosted players and homepage entries for these movements are not yet published. See `docs/four-seasons-local-review.md` for the final builds and the 4 October UI refresh.

| Movement | Written coverage | Human recording | Imported note records |
| --- | --- | --- | --- |
| I. Allegro | Eighth-note pickup plus 82 complete bars; 83 displayed measures, 328.5 quarter beats | 215.28 s (3:35) | 3,200 |
| II. Largo e pianissimo sempre | 39 bars in 3/4, 117 quarter beats | 171.64 s (2:52) | 1,046 |
| III. Allegro pastorale | 89 bars in 12/8, 534 quarter beats | 254.16 s (4:14), including room decay and applause after the music | 2,160 |

All five notated parts stay separate: solo violin, Violin I, Violin II, viola, and cello. Spring II explicitly marks the cello tacet throughout; that row has 39 measure rests and no invented notes. The source supplies no independent keyboard realization. All sound is the John Harrison / Wichita State University Chamber Players human performance, conducted by Robert Turizziani.

## Preserved inputs

- `reference/spring-lys.zip` and its unchanged extracted `lilypond/` files are [Mutopia-2010/02/08-301](https://www.mutopiaproject.org/cgibin/piece-info.cgi?id=301), typeset by Anonymous from Performers’ Facsimiles, licensed **CC BY-SA 3.0**. The derived MusicXML and viewing notation carry that license.
- `reference/spring-a4-pdfs.zip` retains the independently published engraving. `reference/spring-mids.zip` is an independent pitch/timing reference compiled by Mutopia. MIDI is used only for tests; no MIDI soundtrack is generated or played.
- `harrison-spring-1.oga` and `harrison-spring-2.oga` are the original Commons files. The current and archived Commons Spring III downloads were rate limited; `harrison-spring-3.mp3` is the same complete Harrison/WSU performance from its [Free Music Archive mirror](https://freemusicarchive.org/music/John_Harrison_with_the_Wichita_State_University_Chamber_Players/The_Four_Seasons_Vivaldi/03_-_Vivaldi_Spring_mvt_3_Allegro_-_John_Harrison_violin/). That original 4:14 copy includes applause after the musical ending; it is not the later 4:04 Commons trim.
- Harrison's [primary recording page](https://johnharrison.cc/the-four-seasons/) licenses his WSU performance **CC BY-SA 4.0**. FMA separately labels its copy CC BY-SA 3.0. Each about panel credits the performer, ensemble, conductor, venue, recording date, source, and score license. Browser audio is a complete AAC transcode, without cuts.
- `provenance.json` and `recording-downloads.json` identify exact URLs, hashes, durations, and review evidence. Recipes reuse the approved instrument miniatures; no new artwork was generated.

## Checked conversion

`import_mutopia.py` reuses the bounded python-ly tree-walking method established for the Octet. It handles the constructs present in these editions: pickups, multiple voices, explicit measured tremolos, tuplets, ties, slurs, key and meter changes, and whole-measure rests. Unknown musical commands fail with the source location. Layout Scheme is never executed. Every event retains its original LilyPond file and line. Precisely specified tremolo rates become measured attacks; free trills and mordents remain ornaments with no guessed attacks.

The shared converter is also used by the other Four Seasons adapters. Each adapter pins its own edition, boundaries, and interpretation checks. MusicXML is generated into each preparation output under `prepared/assets/source-score.musicxml`; preserving the LilyPond originals avoids introducing a competing canonical transcription.

Spring I retains its half-quarter pickup as a separate short measure using explicit `bar_beats`. Tuplet ratios and visible triplet groups are preserved. Spring III retains two solo voices in one instrument lane and its original major/minor key changes. The viewing renderer normalizes the fixed key signature with explicit accidentals; the preserved source MusicXML retains the key changes.

One conversion compatibility issue needed a checked repair: python-ly's relative-pitch traversal does not follow this edition's `old-relative` parallel-voice behavior. `relative-pitch-corrections.json` restores 590 affected Spring III solo note records by one, two, or three octaves. No pitch class, onset, duration, rest, tie, or instrument assignment changes. Every repair checks its original generated ID, source file, line, and input pitch. The independently compiled Mutopia MIDI and printed solo part (pages 4–6, particularly the parallel voices in bars 22, 36–47, and 79) confirm the intended octaves.

`test_spring.py` verifies all 14 sounding MIDI tracks **exactly** on every onset, tied duration, and pitch (six-decimal rational conversion tolerance); the fifteenth track is the correctly silent cello. It also checks every generated MusicXML pitch against event data, complete movement coverage, original-file hashes, and provenance. All original source bytes remain unchanged.

## Timing and acceptance

Each movement uses the shared harmonic score-to-recording aligner and independent onset audit. `movement-*/timing-corrections.json` constrains reviewed openings, final notes, and releases. These are estimates from pitch features, short-window spectral flux, and RMS-envelope inspection; they are not performer-labelled ground truth or a claim of per-player synchronization.

Spring III's last score event releases near 240.84 s, before the later applause. The original recording remains complete through 254.16 s. No score notes are assigned to the applause.

`REVIEW.md` summarizes the final preparation outputs and listening priorities. Automated `ready-for-review` does not mean browser or listening acceptance. Root coordination performs browser review and collects user feedback separately.

## Rebuild

From the repository root, use a fresh output folder for each movement:

```sh
OPENBLAS_NUM_THREADS=1 DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib \
  .venv/bin/python app/tools/prepare_piece.py \
  source/vivaldi-spring/movement-1/recipe.json \
  --output scratch/four-seasons/spring/new-movement-1 \
  --cache scratch/four-seasons/spring/cache --port 8061

.venv/bin/python source/vivaldi-spring/test_spring.py
```

Select `movement-2/recipe.json` or `movement-3/recipe.json` for the other movements. Output includes the complete local player, source and display MusicXML, recording alignment, generated assets, `review.md`, `review.json`, and verification results. Serve only the generated player folder; do not overwrite the accepted app assets.
