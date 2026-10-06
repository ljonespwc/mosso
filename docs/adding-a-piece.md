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

Player files are a snapshot of the app at preparation time. To bring later UI changes into an already prepared preview without rerunning notation, alignment, or audio export:

```sh
.venv/bin/python app/tools/prepare_piece.py \
  source/mendelssohn-octet/finale/recipe.json \
  --output scratch/prepared-octet --refresh-player
```

Refresh requires a successful matching recipe/report under `scratch/` and updates the UI, brand assets, and backgrounds only. It preserves the movement's information panel and every file in `player/assets/`. Review players carry an explicit local-preview marker: sharing on loopback copies the current local URL and says **Copy local link**; hosted players continue copying their canonical public URLs. Previews never inherit the Octet's public URL or share card. Their feedback link opens the real Mosso feedback page.

Visit http://127.0.0.1:8054/. The player on port 8051 continues independently. Serve only the generated `player` folder. Its runtime is copied automatically. Status `ready-for-review` means automated preparation passed; listening and browser acceptance remain separate.

## Recipe and timing corrections

All paths resolve relative to the recipe, regardless of the process's working directory.

| Field | Purpose |
| --- | --- |
| `id` | Stable name for this prepared performance. |
| `source.adapter` | Checked edition reader selected from `app/tools/prepare_piece.py`. Existing player readers and the complete Four Seasons readers are explicit registry entries. |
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

## Second-piece coverage: Beethoven's Fifth

The [Beethoven source folder](../source/beethoven-symphony-5/README.md) exercises a complete MusicXML edition and a separate human recording with 18 parts. The importer distinguishes written pitches from sounding pitches for transposing clarinets, horns, and double bass. Its explicit performance order unfolds the exposition repeat while preserving written-bar labels. Source note references identify part, original measure, and note ordinal; repeat passes get distinct event IDs.

Two optional piece fields describe irregular measures and performance order: `bar_beats` contains all measure-start quarter beats plus the final boundary, and `source_measures` maps each played measure to a written bar (`written_bars` is the source total). Beethoven's written bar 268 contains ten quarter beats of cadenza, without changing the surrounding 2/4 meter. The validator, alignment reports, tile barlines, and transport use these boundaries. Constant-meter recipes still work without these fields.

The new edition sets `preserve_beams` to retain its MusicXML beams. Viewing notation uses each part's initial clef consistently; later source clef changes are re-engraved without changing written pitches. Fermata events permit longer alignment intervals; explicit acoustic anchors constrain difficult passages. The pitch-analysis range now includes MIDI 24–100 and uses a new cache key, covering Beethoven's low D (26).

This remains a bounded importer, not arbitrary MusicXML support. One or two staves per instrument are supported when the recipe declares `staff_clefs`. E.T. source preparation now supports explicitly opted-in changing-meter MusicXML against checked measure boundaries, described below. Local polymeter still requires a separate checked adapter. Dvořák's finale adds checked unpitched percussion support, described below. Explicitly measured chords expand as simultaneous pitch groups. Ties attach only to their first/last subdivisions, preserving the continuation without another attack. Free rolls and trills stay written; their individual attacks are not guessed. Dotted expression extensions have source/engraver warnings. See the piece README before promoting the preview.

Run `.venv/bin/python app/tools/test_musicxml.py` alongside the existing checks. The current tests cover the real edition's 18 parts, repeat equivalence, sounding/written pitches, complete event coverage, the extended cadenza, and source preservation.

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

## Piano and independent orchestral parts

The checked Mozart Andante adapter is in `source/mozart-piano-concerto-21/`. Its 13 instruments occupy 14 staff positions. Optional `staff_clefs` distinguishes staff positions from instrument identity; `PART_BOUNDS` gives one focus/activity region per instrument. Legacy assets need no regeneration. Both piano staves retain source voice/staff identifiers and one colour. Do not combine separate wind players just because an edition prints them on one staff: use verified individual parts or stop for source review.

Measured triplet repetitions require an explicit MusicXML ratio. Engraved tuplet numbers and brackets survive retiming. Hidden playback realizations are normalized only by the checked edition adapter, with original source references retained. Unsupported ornament timing is not invented. Initial clefs remain fixed in the viewing score; later clef changes stay in the preserved source.

For concurrent previews, pass `--port 8055` (or another available local port) to the preparation command. It changes the generated instructions, not running servers. Existing projects and homepage listings remain separate from preparation.

An approved scene can be recorded as optional `piece.default_background` in the recipe. The slug must contain only lowercase letters, digits, and hyphens and have a corresponding `app/backgrounds/<slug>.webp` file. Preparation and `--refresh-player` emit that player's `data-default-background` and add its option to that player's picker if absent from the template. Use optional `piece.default_background_label` for a readable label. Existing players' pickers are unchanged; recipes without a selection stay on No background. This does not persist a visitor choice or change the shared image-strength preference. See [the approved Dvořák/Vivaldi assignments](background-recommendations.md) and [film selections](../source/film-artwork-study/README.md).

For an approved height-driven player, set optional `piece.score_fit` to `"height"` in its recipe. Both generation and `--refresh-player` emit `data-score-fit="height"` and the required `score-attribution` element inside the score window. This uses the shared layout and proportional portrait/name implementation; it does not rebuild or reinterpret musical data during a UI-only refresh. The three film recipes retain this choice. Recipes without it preserve their existing fitted presentation.

## Vivaldi: checked source corrections

The [Summer finale](../source/vivaldi-summer/README.md) uses the same five-part preparation path with an explicit edition correction map. Original MusicXML remains unchanged. A derived score corrects verified pitches, restores solo double-stops to their actual player, and preserves missing tie chains. Moved notes retain the original part/bar/note address through `data-source-part` and `data-source-note`. Regression coverage verifies every pitched event against that original address, including the exact set of repaired pitches.

The player still derives effects from musical data. Corrections belong in the edition adapter and timing anchors, never in per-piece animation rules. The metronome glyph is outlined from the bundled notation font during artwork export because Cairo does not render SVG-embedded text fonts. No font installation is needed.

## Complete Four Seasons preparation

The eleven additional movements use the preserved Mutopia LilyPond editions and complete recordings from the Harrison performance cycle. See [local review and exact recipes](four-seasons-local-review.md). Summer III retains its existing MusicXML adapter and accepted assets.

`source/vivaldi-spring/import_mutopia.py` is the shared, checked edition reader. It never executes LilyPond or Scheme. Its derived MusicXML/events retain source file and line references. The source checks compare every instrumental stream against independently published Mutopia MIDI, used only as a notation fixture. Two documented old-relative octave maps are checked against MIDI and the printed edition. Written grace notes remain separate from MIDI's performed grace timing.

This path covers the actual editions' pickups, changing meters, explicitly delimited final cadenzas, overlapping voices, tie chains, and compound-meter tuplets. It does not establish arbitrary LilyPond or changing-meter MusicXML ingestion. Precisely specified LilyPond numeric tremolo subdivisions expand; unsupported ornament attacks are not invented.

These converted sources do not contain prebuilt beams: their recipes must use `preserve_beams: false`. Shared engraving groups notes by the notated beat and measure, preserves tuplet numbers, and prints required accidentals explicitly. As with fixed clefs, later key changes are re-engraved under the fixed opening signature without changing pitches; original key changes remain in source MusicXML. Changing meters appear beside the moving score rather than leaving a misleading fixed opening meter.

Run `app/tools/test_notation.py` for meter, rest-led beaming, tuplets, accidental state, ties, and actual rendered accidental glyph coverage, plus each concerto's source tests. A valid pitch event alone does not prove that the printed notation is correct. Browser review must inspect the actual glyphs as well as playback, seeking, focus, and score coverage.

## Dvořák: independent brass and unpitched percussion

The [New World finale](../source/dvorak-symphony-9/README.md) exercises 24 independent parts, including four horns, three trombones, timpani, and one cymbal part. Its pinned S3 edition is preserved unchanged. Explicit corrections in the edition adapter repair verified timpani octaves and the two flute parts at bar 91; see the printed-reference locations and import report. One-stroke eighth-note shorthand expands to sixteenths in this checked edition. Timpani rolls remain written, with no fabricated subdivisions.

Unpitched MusicXML notes retain `unpitched: true`, `pitch: null`, and their source `display_step`/`display_octave`. They participate in timed activity and attack effects, but do not enter harmonic pitch matching, pitched sustained halos, or melodic direction detection. A cymbal tied across bars 64–66 therefore has one attack. Never assign a fictional MIDI pitch to get percussion through validation. The fixed staff furniture now uses the engraved one- or five-line staff geometry, including the percussion clef. Rehearsal marks remain visible with the retimed notation.

Run `app/tools/test_dvorak.py` for source preservation, all 348 bars and 24 part identities, correction fixtures, full repetition coverage, and the unpitched tie/alignment contract. A successful local preview does not approve the recording for public distribution; this source folder records Lance’s 5 October permission confirmation separately from musical preparation.

Prepared players also run `node app/verify_visual_effects.mjs <player/assets/score.json>` before joining the library. With no argument, that command checks all packaged movements. It verifies the accepted effects' deterministic seeks, bounded geometry, focus, reduced motion, and clean endings against the actual prepared score.


## Film sources: recorded players and checked preparation

Lance supplied E.T. and Test Drive MusicXML and authorized local source preparation alongside Superman digitization on 5 October 2026. Complete-recording local E.T. and Test Drive players are now available, with new portraits and information panels. E.T.'s wind/brass assignments are checked against the conductor score; Test Drive retains disclosed grouped parts and orchestration gaps. Lance later authorized their combined release with Superman and Jurassic Park’s approved shared layout. Preparation checks remain separate from full listening feedback and complete source proofreading. See [film-source readiness](film-music-readiness.md).

E.T.'s [checked source adapter](../source/et-flying-theme/README.md) preserves the acquired original and normalizes only explicitly notated septuplet/nonuplet rounding. Its 89 bars switch among 2/2, 3/2, and 4/4. The shared MusicXML reader accepts this only when `musicxml_variable_meter: true` and explicit `bar_beats` are supplied. Every part's local meter must equal each declared measure span; missing/mismatched boundaries and staff-specific meters fail. Constant-meter behavior remains the default. This does not support Superman's simultaneous 4/4 and 12/8 merely by removing a guard.

Test Drive's [source preparer](../source/test-drive/README.md) preserves all 71 bars and produces original-addressed events, a roster of unresolved combined parts, and optional notation excerpts. A successful parse does not justify splitting twelve horns by pitch order, duplicating unisons into players, or inventing the omitted guitar part. Source corrections require musical evidence.

Superman's [complete preparation](../source/superman-march/README.md) now covers all 124 bars, 35 rows, and the complete 4:54 recording. Its manual Flute I/Horn I pilot remains an independent regression reference. MusicXML retains each part's local notated units; a checked pulse adapter aligns 12/8 and 4/4. Use the complete source recipe rather than feeding mixed-meter notation into the ordinary common-quarter importer.

Run the source checks independently of audio:

```sh
.venv/bin/python app/tools/test_et.py
.venv/bin/python source/test-drive/test_source.py
.venv/bin/python source/superman-march/test_pilot.py \
  --proof-dir scratch/film-repertoire-readiness/superman-pilot/build-v3
```

E.T. and Test Drive have registered diagnostic adapters for local source-staff listening review. Registry presence does not establish source fidelity or accepted independent-player presentation. Their source-folder READMEs document reproducible commands and remaining reference, timing, and engraving review work. Do not promote generated raw combined-staff assets to the accepted independent-player presentation.

The film diagnostic builds exercise sounding pitches through MIDI 105. Acoustic analysis now covers MIDI 24–108, using a new `acoustic-v3` cache so older, narrower data cannot be silently reused. The notation exporter preserves harp glissandi, octave lines, chord arpeggios, laissez-vibrer marks, and caesuras. Glissando endpoints follow both retimed notes and changed staff spacing; unresolved open-ended source glissandi move with their source start without an invented end. Laissez-vibrer marks keep their printed shape attached to their starting note; they do not define an exact release. None of these notation signs creates guessed attacks. The notation tests cover preserved rotations, chord references, and cross-staff geometry.

Superman's checked mixed-meter bridge is `source/superman-march/pulse_adapter.py`. It imports each part on its written clock, preserves exact local onset/duration fractions, and maps a complete 4/4 or 12/8 bar to four shared pulses. Optional adapter `validate_source` and `prepare_notation` hooks provide the independent source audit and local-clock engraving; ordinary adapters retain the established shared stages. Only explicitly tagged mixed-meter events use per-part geometry warps. Actual source fixtures test ties, tuplets, local meter signatures, and measured repetition. This is edition-specific support, not arbitrary polymeter ingestion; see `PULSE-ADAPTER.md` and the full-score preparation status before use.

Diagnostic recipes can explicitly mark missing instrument artwork with `portrait_missing: true` and a transparent source PNG. The exporter emits a blank sprite while the exact source label remains visible. Empty unmarked portraits still fail; this is not a substitute for approved artwork in a library entry.
