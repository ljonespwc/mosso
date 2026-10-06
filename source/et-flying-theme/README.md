# E.T. — Flying Theme

**6 October local timing correction:** the bar-78 rallentando and bars 79–89 are corrected in `scratch/et-timing-v12/` and the local `/pieces/et-flying-theme/` player, including the final accent at 231.04 seconds. Timing before this passage is preserved. Use the same `recipe-local.json` and a new output directory to rebuild; `timing-correction-evidence.json` distinguishes corrected landmarks from baseline preservation constraints. See [timing review](timing-review.md). Lance authorized production deployment of this correction on 6 October, with listening review to follow on the live site.

The complete 89-bar concert piece is prepared locally against John Williams conducting the Berliner Philharmoniker, with all 238 seconds of the purchased recording. The complete printed conductor score now resolves the previously combined wind/brass identities. `recipe-local.json` presents **36 instrument rows and 39 staves**, with separated players and new instrument artwork. Full listening acceptance and a complete note-for-note edition audit remain open. This preparation does not publish the music or register it in the public library.

## Rebuild and review

From the repository root, use a fresh scratch directory:

```sh
DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/opt/cairo/lib .venv/bin/python \
  app/tools/prepare_piece.py source/et-flying-theme/recipe-local.json \
  --output scratch/et-local-v11 --cache scratch/et-preparation-cache --port 8064
python3 scratch/et-local-v11/player/serve.py --port 8064 --no-open
```

The common pipeline checks source completeness, engraving, recording alignment, acoustic onsets, browser assets, recording dynamics, and playback inputs. These automated checks are distinct from listening and visual acceptance. The About panel includes composer context, listening guidance, credits, and preparation caveats.

`recipe-diagnostic.json` / `about-diagnostic.html` preserve the older 30-source-part / 33-staff comparison. `preparation.json` preserves the untimed source proof. Those are historical diagnostics, not the recommended player.

## Acquired originals

`Flying_Theme.mxl` is the byte-identical copy Lance acquired from [Derek Zhu’s transcription](https://musescore.com/user/14433131/scores/7068100) on 5 October 2026: 30 encoded parts / 33 staves, MuseScore 3.6.2. SHA-256:

```text
61a1d1f09bfd29be283b3fea0b36125cd558b26475bde960104c63cbd3058650
```

`recording.flac` is the purchased [Qobuz Canada Berlin Concert track](https://www.qobuz.com/ca-en/album/john-williams-the-berlin-concert-berliner-philharmoniker-john-williams/vg8kw9uusr2ka): 44.1 kHz, 16-bit stereo, 238.000 seconds, ISRC `DEN962136117`. Full decode and store metadata are in `recording-provenance.json`. SHA-256:

```text
3da3f61d2cc8dac5f02db38e171f252d044b86b5ae65e8a69db4139d812eefd9
```

Browser conversion selects the audio stream explicitly, excluding embedded cover art. The complete human performance and natural ending remain intact. Acquisition does not establish permission for public distribution.

## Printed reference and player assignments

The complete 22-page [conductor-score reader](https://www.scribd.com/document/818646174/E-T-Flying-Theme-Orchestra) was acquired through its normal ad-supported unlock on 5 October. Every page was navigated visibly and its displayed image exported through supported browser media controls. No subscription, upload, restricted-page extraction, or bypass was used. Original images and hashes are in `reference/conductor/`, for local reference only.

`reference/publisher-sample-1.jpg` and `publisher-sample-2.jpg` preserve the official Hal Leonard orchestration/composer note and opening sample, with provenance alongside. The complete [Violin II part](https://go.una.edu/music/Violin-2-ET-Flying-Theme.pdf) independently confirms measured repeated-note shorthand.

**Read `player-assignments.md` before changing the roster.** It records exact pages, bars, player numbers, solo/a2 markings, and staff transfers behind `player_assignments.py`:

- P1 contains Flutes I/II; most P2 material is Flute III. Ten P2 notes at 62–63 are piccolo and now sound an octave above their written pitches. Bar 68’s duplicate flute line is assigned once.
- Bassoon II moves from the upper source staff to the lower staff at 55, returning afterward. Distinct rhythms at 62 remain intact.
- Four horns are independent. III plays alone at 55–57; IV rejoins at 58.
- Trumpet II solos at 63–67; I at 77–78. Separate voices preserve the crossing at 68 instead of blindly ranking by pitch.
- Two tenor trombones retain their separate lines and different held durations at 78.

Flute III/piccolo and piano/celesta remain separate instrument rows, although each pair is one doubling performer. String rows represent sections. This does not claim 36 individual musicians.

## Exact source handling

- Bars 1–89 have no repeats. Meters: 2/2 in 1–8, 3/2 in 9–78, 4/4 in 79–82, and 3/2 in 83–89: 510 quarter-note beats.
- Only 83 explicitly notated seven-/nine-note tuplets at ten pinned source locations have normalized durations. Raising divisions from 480 to 30,240 represents their exact ratios; other durations remain unchanged.
- All **8,437 original sounding-note records** survive with source addresses. Printed a2 unisons add **639 player copies**, giving **9,076 source events**. Only the ten documented piccolo sounding pitches change; written pitches stay intact.
- Shared beams, slurs, articulations, and fermatas follow separated players. Ties preserve attack semantics. Derived rest fill is identified with source-note ordinal zero and listed separately in the report.
- The 480 one-stroke string eighth notes expand into two exact sixteenths each: **9,556 viewing events**, including seven grace records. Free rolls, harp glissandi, and grace ornaments do not generate invented timed attacks.
- Preserved conductor images are checked against their hashes before applying player assignments.

Run the 20 source/player checks:

```sh
DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/opt/cairo/lib \
  .venv/bin/python app/tools/test_et.py
```

They cover every original pitch, duration, and source address; unison multiplicities; piccolo correction; solo/re-entry rules; bassoon transfer; trumpet crossing; trombone held rhythms; tied attacks; shared beams; changing-meter boundaries; exact tuplets; measured repetitions; and retained grace/unpitched/ornament notation.

## Timing and remaining review

`timing-review.md` records the map and limits. The strict common onset audit finds four candidates, three isolated. The additional ET audit checks 21 distributed landmarks, preserving all nearby acoustic peaks and ambiguity flags:

```sh
.venv/bin/python source/et-flying-theme/audit_timing.py \
  scratch/et-local-v11/prepared/assets/timed-notes.json \
  scratch/et-local-v11/landmark-onsets.json
```

The final score boundary is around 231.98 seconds; audio runs to 238. The held ending, tempo changes at 69/73/79/83, and quiet entries need listening review. Nearest-peak residuals cannot establish complete synchronization.

The former engraving warnings are repaired explicitly: bar-53 dash directions declare their existing staff, and the bar-16 upward harp glissando closes at the endpoint visible in conductor image 6. Both repairs preserve note timing and pitches and are recorded in the import report. Fidelity beyond the documented player, tuplet, repetition, and annotation corrections is still a separate review.
