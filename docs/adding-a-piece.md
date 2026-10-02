# Preparing complete performances

The first complete entry is Mendelssohn's Octet, IV. Presto: eight parts, 429 bars, and the existing 376.63-second human performance. The accepted 51-bar player is preserved in commit `a67f5a7`; its original source-stage assets remain in `source/mendelssohn-octet/assets/` as regression fixtures. Complete-finale preparation lives in `source/mendelssohn-octet/finale/assets/`.

## Repeatable preparation

From the project root, with the local Python environment and FFmpeg installed:

```sh
.venv/bin/python -m pip install -r source/mendelssohn-octet/requirements.txt
.venv/bin/python source/mendelssohn-octet/prepare_finale.py \
  source/mendelssohn-octet/finale \
  --browser scratch/finale-review \
  --cache scratch/finale-build
```

On macOS, CairoSVG also needs the Cairo shared library. If Homebrew Cairo is installed but Python cannot find it, prefix the preparation command with:

```sh
DYLD_FALLBACK_LIBRARY_PATH="$(brew --prefix cairo)/lib"
```

That command prepares notation, aligns it to the original recording, produces an independent onset-check report, exports the browser assets, and calculates the recording's energy envelope. It writes browser output to the requested review folder; it does **not** replace `app/assets/`, commit, or deploy. Asset generation currently uses the existing macOS fonts. The browser itself still has no Python or build dependency.

The pipeline preserves the natural beginning and ending of a complete recording. It adds no excerpt fade or artificial lead-in. Browser assets have a content revision so a refreshed player cannot mix a new score with cached artwork or an old recording.

## What each stage proves

1. **Source import.** Preserve the original notation and record provenance. The finale adapter checks all 429 bars in each part, carries source file/line references, and checks the opening against the accepted excerpt. Its MusicXML includes overlapping voices, ties, dynamics, articulations, slurs, grace notes, trills, turns, and their accidental signs. Precisely specified alternating tremolos are written out; free ornaments are not converted into guessed attacks.
2. **Viewing score.** Expand measured repeated-note shorthand with source IDs, rebuild beams, and engrave continuous notation. The full finale has 10,910 displayed note records: 10,866 timed note events plus 44 grace notes retained in the notation without fabricated attack timing.
3. **Performance alignment.** `app/tools/align_score.py` compares harmonic pitch evidence from the human recording with scored pitches. It produces strictly increasing beat/time anchors, timed notes, hashes, and per-bar match scores. Neutral treatment of ensemble rests prevents the aligner from compressing silent bars. Optional reviewed anchors can constrain an ambiguous passage. Match scores are diagnostic values, not probabilities of correctness.
4. **Independent timing audit.** `app/tools/check_alignment.py` compares coordinated attacks with a separate short-window spectral-flux onset detector. It reports unmatched candidates and distinguishes isolated attacks from dense passages. This is useful evidence, not performer-labelled ground truth or independent tracking of each instrumentalist.
5. **Playback export and review.** `app/tools/export_assets.py` and `prepare_energy.py` create tiled notation, deduplicated note/portrait atlases, browser audio, and the energy envelope. Recording duration must match the recipe and cover the entire score. Review the result before copying its assets into the active player.

The generated aligner report deliberately says `reviewRequired: true`. Running the aligner alone is not an acceptance gate. A separate review record should identify the source checks, timing audit, visual passages, playback checks, and remaining limitations for the prepared piece.

## Checks

```sh
.venv/bin/python source/mendelssohn-octet/test_interpretation.py
.venv/bin/python source/mendelssohn-octet/test_finale.py
.venv/bin/python app/tools/test_alignment.py
node app/verify_patterns.mjs scratch/finale-review/assets/score.json
node app/verify_runtime.mjs scratch/finale-review/assets/score.json
node app/verify_dynamics.mjs scratch/finale-review/assets
```

The same JavaScript checks with no path argument verify the active player. Runtime timeline checks sample the full duration. Browser review must cover seeking forward and backward, the beginning and ending, sparse and dense passages, grace/ornament passages, visual focus, fullscreen, and reduced motion. For a new recording, run through the natural ending and check console errors and cache bounds. Preserve the evidence and its actual viewport/device limits.

## Building a library of 20

Use one source folder and piece manifest per prepared performance. A library entry needs the exact score edition, exact recording, part metadata, source/recording credits, beat map, generated assets, and a verification record. The player loads one prepared performance at a time; adding 20 entries should not mean loading 20 scores or recordings at startup.

Reuse the alignment, event-expansion, asset-export, energy, and verification stages. Keep title, performer, part names, colours, portraits, duration, and source paths in piece data. Derive effects from the musical events and part list. Do not add per-piece effect triggers or fixed bar numbers to the player.

The remaining import work must stay explicit. The new LilyPond adapter is checked for this particular edition; it is not an arbitrary-score importer. Prefer complete MusicXML for the next pieces and add supported interpretation with fixtures when a real score requires it. A score's repeat order must match the chosen performance before alignment. Changing meter, transposing instruments, unpitched percussion, unfamiliar ornaments, and different engraving conventions need explicit support and validation; a synthetic part-count benchmark does not establish that support.

Prepare a second contrasting piece before designing library navigation or claiming a fully automatic import process. That will expose which metadata and import steps genuinely repeat across works. The 20-piece target remains a preparation and review workload, not a promise that every recording can be aligned without musical review. No service, database, separation system, synthesized soundtrack, or library UI has been added.
