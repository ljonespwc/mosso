# Preparing complete performances

The first complete entry is Mendelssohn's Octet, IV. Presto: eight parts, 429 bars, and the existing 376.63-second human performance. The full-finale checkpoint is `7fc4e30`; the excerpt remains in `a67f5a7`. Original source-stage assets remain in `source/mendelssohn-octet/assets/` as regression fixtures. The maintained recipe is `source/mendelssohn-octet/finale/recipe.json`.

## Repeatable preparation

From the project root, with the local Python environment, FFmpeg/FFprobe, and Node.js installed:

```sh
.venv/bin/python -m pip install -r source/mendelssohn-octet/requirements.txt
.venv/bin/python app/tools/prepare_piece.py \
  source/mendelssohn-octet/finale/recipe.json \
  --output scratch/prepared-octet
```

On macOS, CairoSVG also needs the Cairo shared library. If Homebrew Cairo is installed but Python cannot find it, prefix the preparation command with:

```sh
DYLD_FALLBACK_LIBRARY_PATH="$(brew --prefix cairo)/lib"
```

That command prepares notation, aligns it to the original recording, produces an independent onset-check report, exports the browser assets, and calculates the recording's energy envelope. It writes browser output to the requested review folder; it does **not** replace `app/assets/`, commit, or deploy. Asset generation currently uses the existing macOS fonts. The browser itself still has no Python or build dependency.

The pipeline preserves the natural beginning and ending of a complete recording. It adds no excerpt fade or artificial lead-in. Browser assets have a content revision so a refreshed player cannot mix a new score with cached artwork or an old recording.

Use a **new or empty output folder** for each run. Output and cache cannot overlap inputs or the active app. A failed build retains its diagnostic report and has no completed playable index. Fix the original inputs, then choose another output folder. Invalid recipe/output arguments are rejected before creating output.

Audio features and score tiles are reused by content hash from `scratch/preparation-cache`; override it with `--cache PATH`. Input checks, alignment, audit, and verification still run. Whole stages are not skipped based on a recipe cache.

Output contains `review.md`, detailed `review.json`, `prepared/assets/`, and a complete `player/` folder. Open the review, then start the separate preview:

```sh
python3 scratch/prepared-octet/player/serve.py --port 8054 --no-open
```

Visit http://127.0.0.1:8054/. The player on port 8051 continues independently. Serve only the generated `player` folder. Its runtime is copied automatically. Status `ready-for-review` means automated preparation passed; listening and browser acceptance remain separate.

## Recipe and timing corrections

All paths resolve relative to the recipe, regardless of the process's working directory.

| Field | Purpose |
| --- | --- |
| `id` | Stable name for this prepared performance. |
| `source.adapter` | Tested reader; currently `mendelssohn-octet-finale`. |
| `source.directory` | Preserved files required by that reader. |
| `recording` | Exact human recording to align. |
| `portraits` | Folder of existing PNG instrument portraits. |
| `reviewed_anchors` | Timing-correction JSON; an empty array is valid. |
| `about` | Trusted local HTML for the piece-information slot: an optional listening guide and background, plus the complete recording/score credits disclosure. Listening text is piece-specific and static. |
| `piece` | Titles, composer, performer, bars, constant meter, credit line, and ordered parts with names, clefs, colours, and portrait filenames. |

Edit the timing-correction file, not generated timing or visual effects. Each entry has `beat` (quarter-note beats from zero, even in cut time) and `time` (recording seconds). Use reviewed values on half-quarter positions, within the score/recording, increasing strictly in both fields. Every entry constrains alignment and survives rebuilding into a new output folder.

The edition adapter is `source/mendelssohn-octet/adapter_finale.py`. A new checked adapter supplies input-file discovery, piece validation, and source import with fixtures. It produces source MusicXML, note/rest events, and an import report in the existing format. Recipes select from an explicit registry, not arbitrary code paths. Shared engraving retains the proven cut-time beaming; other meters need validation. The older `prepare_finale.py` remains compatible; the recipe command is the supported complete-preview workflow.

## What each stage proves

1. **Source import.** Preserve the original notation and record provenance. The finale adapter checks all 429 bars in each part, carries source file/line references, and checks the opening against the accepted excerpt. Its MusicXML includes overlapping voices, ties, dynamics, articulations, slurs, grace notes, trills, turns, and their accidental signs. Precisely specified alternating tremolos are written out; free ornaments are not converted into guessed attacks.
2. **Viewing score.** Expand measured repeated-note shorthand with source IDs, rebuild beams, and engrave continuous notation. The full finale has 10,910 displayed note records: 10,866 timed note events plus 44 grace notes retained in the notation without fabricated attack timing.
3. **Performance alignment.** `app/tools/align_score.py` compares harmonic pitch evidence from the human recording with scored pitches. It produces strictly increasing beat/time anchors, timed notes, hashes, and per-bar match scores. Neutral treatment of ensemble rests prevents the aligner from compressing silent bars. Optional reviewed anchors can constrain an ambiguous passage. Match scores are diagnostic values, not probabilities of correctness.
4. **Independent timing audit.** `app/tools/check_alignment.py` compares coordinated attacks with a separate short-window spectral-flux onset detector. It reports unmatched candidates and distinguishes isolated attacks from dense passages. This is useful evidence, not performer-labelled ground truth or independent tracking of each instrumentalist.
5. **Playback export and review.** `app/tools/export_assets.py` and `prepare_energy.py` create tiled notation, deduplicated note/portrait atlases, browser audio, and the energy envelope. Recording duration must match the recipe and cover the entire score. Review the result before copying its assets into the active player.

The generated aligner report deliberately says `reviewRequired: true`. The combined `review.md` lists completeness, retained ornaments, weak pitch-match passages with bars/timestamps, unmatched onset candidates, and stage results. Detailed `review.json` includes every ornament location, onset candidate, input hash, dependency version, and correction used. Listening and browser checks remain separate evidence.

## Checks

```sh
.venv/bin/python source/mendelssohn-octet/test_interpretation.py
.venv/bin/python source/mendelssohn-octet/test_finale.py
.venv/bin/python app/tools/test_alignment.py
.venv/bin/python app/tools/test_preparation.py
node app/verify_patterns.mjs scratch/prepared-octet/player/assets/score.json
node app/verify_runtime.mjs scratch/prepared-octet/player/assets/score.json
node app/verify_dynamics.mjs scratch/prepared-octet/player/assets
```

The same JavaScript checks with no path argument verify the active player. Runtime timeline checks sample the full duration. Browser review must cover seeking forward and backward, the beginning and ending, sparse and dense passages, grace/ornament passages, visual focus, fullscreen, and reduced motion. For a new recording, run through the natural ending and check console errors and cache bounds. Preserve the evidence and its actual viewport/device limits.

## Building a library of 20

Use one source folder and piece manifest per prepared performance. A library entry needs the exact score edition, exact recording, part metadata, source/recording credits, beat map, generated assets, and a verification record. The player loads one prepared performance at a time; adding 20 entries should not mean loading 20 scores or recordings at startup.

Reuse the alignment, event-expansion, asset-export, energy, and verification stages. Keep title, performer, part names, colours, portraits, duration, and source paths in piece data. Derive effects from the musical events and part list. Do not add per-piece effect triggers or fixed bar numbers to the player.

The remaining import work must stay explicit. The new LilyPond adapter is checked for this particular edition; it is not an arbitrary-score importer. Prefer complete MusicXML for the next pieces and add supported interpretation with fixtures when a real score requires it. A score's repeat order must match the chosen performance before alignment. Changing meter, transposing instruments, unpitched percussion, unfamiliar ornaments, and different engraving conventions need explicit support and validation; a synthetic part-count benchmark does not establish that support.

Prepare a second contrasting piece before designing library navigation or claiming a fully automatic import process. That will expose which metadata and import steps genuinely repeat across works. The 20-piece target remains a preparation and review workload, not a promise that every recording can be aligned without musical review. No service, database, separation system, synthesized soundtrack, or library UI has been added.
