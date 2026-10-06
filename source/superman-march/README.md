# Superman March — complete local source and listening review

**6 October local timing correction:** the bar-7 transition and opening march are corrected in `scratch/superman-timing-v5/` and the local `/pieces/superman-march/` player. The rest of the timing map is preserved. Rebuild with the same `recipe-local.json` and a new output directory; `timing-correction-evidence.json` distinguishes corrected landmarks from baseline preservation constraints. See [timing review](timing-review.md). Lance authorized production deployment of this correction on 6 October, with listening review to follow on the live site.

The complete editable score is now `superman-march.musicxml`: **124 written
bars, 33 source performer identities, 35 instrument lanes, and 37 staves**.
The two extra lanes distinguish cymbals/triangle and glockenspiel/vibraphone;
piano and harp each retain two connected staves. The acquired **294-second
Berlin Concert recording** remains the actual audio.

This is a local review candidate, not a publication release or a claim that
every note has had an independent audit. The full source comes from the
BrailleOrch transcription checked against the complete Signature Edition,
with missing printed bars 9, 10, and 17 restored and source-addressed corrections.
The failed OMR export is not used. See [BRAILLE-CONVERSION.md](BRAILLE-CONVERSION.md)
and [conversion/README.md](conversion/README.md) for evidence and reproduction.

`recipe-local.json` uses `adapter_superman.py` and the checked `pulse_adapter.py`
to retain actual 4/4 and 12/8 notation on four shared performance pulses per bar.
`full-source-status.json` records exact source hashes and verification scope.
`structured-score.json.gz` plus `prepare_full_source.py` reproduce the MusicXML
without the compiler. Source acquisition is documented below; all pilot/OMR
sections are retained as historical evidence of the conversion path.

## Current review gates

The complete local player is now **http://127.0.0.1:8062/superman/**, served
through the three-film review hub from `scratch/superman-local-v4/player/`.
All nine preparation stages pass. Revision `2baa3b8d44878058` contains 24,636
timed runtime notes, 37 score tiles, and seven sprite atlases. The complete
294-second recording and its decay are retained.

The source and engraving gates now pass: all 124 bars have exact local voice
lengths; all 18 independent pilot comparisons pass; all 24,764 pitched/unpitched
viewing-event IDs have actual SVG noteheads; no Verovio warnings remain.
Nine full-source tests and nine missing-bar tests pass, and the compressed
source snapshot regenerates byte-identical MusicXML.

Six reviewed anchors now correct the opening phrase and closing accents.
Bounded timing checks and browser playback/seek/focus/panel tests pass,
including natural completion at 294 seconds with Replay and bar 124/124.
Complete human listening acceptance remains open. The closing source audit distinguishes measured eighth-note slashes
from real sustains, preserves the bar-123 fermata, and removes inherited extra
cello pitches. Source and acoustic evidence for the recording's opening and
closing anchors is in [timing-review.md](timing-review.md).

## Rebuild the complete player

From the project root, choose a new output directory:

```sh
PYTHONPATH=app/tools DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib \
  OPENBLAS_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2 OMP_NUM_THREADS=2 \
  .venv/bin/python app/tools/prepare_piece.py \
  source/superman-march/recipe-local.json \
  --output scratch/superman-local-next --port 8062
```

The recipe uses all 124 bars, the preserved recording, the six reviewed timing
anchors, complete portraits, and `about.html`. It keeps the printed 4/4 and
12/8 meters and explicitly enables the checked measured eighth-note shorthand.
Read the generated `review.md` and `review.json` before replacing the local
review hub's `superman` symlink with the new output's `player/` directory.
Reuse the existing hub server on port 8062; do not start a competing listener.

## Historical acquisition and bounded pilot

## Acquired performance and listening diagnostic

`recording.flac` is Lance's purchased Qobuz master: Berliner Philharmoniker /
John Williams, *The Berlin Concert*, DG, ISRC `DEN962136108`; 294.000 seconds,
stereo 44.1 kHz/16-bit FLAC. `recording-provenance.json` preserves the store URL,
metadata, SHA-256, and successful full audio decode. Its hash is
`56f58ce4f0c2840397db965aab3b0eae345d9527e1bd6514aa407ad26ddf3f50`.
Acquisition authorizes this local preparation; it is not a publication release.

`prepare_audio_diagnostic.py` uses the existing acoustic-feature/alignment
functions and the manually checked events. It searches the full recording for
this passage, then derives a monotonic map of the 36 shared pulses. The candidate
starts at 96.9 seconds and finishes at 116.4 seconds. Horn-only matching supports
that location; flute-only matching is ambiguous. **Timing still needs listening
review.** An automatic score match is not an independent listening judgment.

The generated `scratch/superman-audio-proof/index.html` clearly labels its
nine-bar/two-player scope, plays the acquired audio, highlights the original
note IDs, provides bar 41/43/48 jumps, and stops at the passage boundary. It uses
separate source-faithful part engravings. It is a diagnostic, not Mosso's final
scrolling player. Adjacent audio/PDF symlinks permit serving this directory
alone without exposing the entire repository.

```sh
DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib OPENBLAS_NUM_THREADS=2 \
  VECLIB_MAXIMUM_THREADS=2 OMP_NUM_THREADS=2 .venv/bin/python \
  source/superman-march/prepare_audio_diagnostic.py \
  --output scratch/superman-audio-proof-next

.venv/bin/python source/superman-march/test_pilot.py \
  --proof-dir scratch/superman-audio-proof-next
```

The ten source/notation tests also pass against the new diagnostic engravings.
No new notes have been silently promoted from raw recognition into the checked
sample. All generated artifacts remain ignored scratch files.

Chrome verification on the local review server confirmed 294-second audio,
advancing playback, active Flute I/Horn I note IDs at bar 45, the jump to 43, and
automatic pause at 116.4 seconds with no remaining active notes. Integrity checks
confirmed all 117 original SVG event IDs, 73 strictly increasing timing anchors,
matching cross-part bar boundaries, both source hashes, safe output guards,
and JavaScript syntax. Both adjacent source assets returned HTTP 200 with the
expected byte counts. The PDF link's browser display hit a Chrome extension
automation restriction; its HTTP delivery was verified separately. These checks
establish working playback/highlighting, not listening acceptance of the match.

## Preserved source

- `reference/superman-march-score-and-parts.pdf`: unchanged 143-page scan from
  [Musicum](https://www.musicum.net/superman.pdf), acquired 5 October 2026.
- SHA-256: `aa18a134a84b3b63b5fa2a129a1b7aa0472452593c6b8360360f2d872e48d052`.
- John Williams Signature Edition: conductor 04490228, parts 04490227.
  The full source contains 124 written bars and 33 instrumental identities;
  this pilot transcribes only the two named players and nine named bars.
- Flute I: PDF page 36, system 9, then page 37, systems 1–2.
  Horn I: PDF page 71, systems 6–8. Page/system/note addresses are one-based.
- The original bears ©1978 Warner-Tamerlane Publishing Corp., all rights
  reserved. Source availability and local technical verification do not assert
  publication permission. The original scan stays outside the browser app.

The earlier quick inventory incorrectly placed **Horn I's** 4/4 change at bar
35. Fresh high-resolution inspection establishes that this player remains in
12/8 through bar 42, changes to **4/4 at bar 43**, and returns to **12/8 at bar
49**. Flute I stays in 12/8 throughout. Bar 41 begins this proof so the flute's
slur into bar 42 has its real start; bar 41 in the horn is the final bar of the
explicit seven-measure rest at 35–41.

## What the pilot proves

`pilot-notes.json` is the manually entered, source-addressed transcription.
`prepare_pilot.py` reproduces MusicXML, independent part engravings, and exact
timing in shared musical pulses. It preserves each part's local meter and
printed note values, including the flute's two 7:6 runs, the horn's 3:2 groups
(including the mixed eighth/16th group), rests, keys, accidentals, ties, slurs,
dynamics, accents, and the horn's written-to-sounding transposition of -7
semitones.

Every bar has four common pulses. One pulse is a dotted quarter in 12/8 and a
quarter in 4/4. Local notated durations are retained as rational numbers:
compound-meter durations multiply by 2/3 only when deriving the common pulse
timeline. Explicit tuplets apply their own ratio first. The flute's compound
eighths and the horn's triplet eighths therefore align without changing their
printed symbols. Tied continuations remain visible but do not produce another
attack. Slurred notes still do.

**The MusicXML uses the source's part-local duration units.** The two-part file
must be read together with `pulse-events.json`; it is not a claim that an
unmodified MusicXML player or Mosso's current importer understands this local
meter relationship. The independent engraved parts verify the notation. No
shared importer was modified and no fully integrated, horizontally retimed
orchestral player was produced.

## Reproduce and check

Use the existing project environment and Cairo installation. No new dependency
or OMR installation is required. Always choose a **new or empty folder under
`scratch/`**; the script rejects production paths and nonempty output folders.

```sh
DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib .venv/bin/python \
  source/superman-march/prepare_pilot.py \
  --output scratch/film-repertoire-readiness/superman-pilot/build-v4

.venv/bin/python source/superman-march/test_pilot.py \
  --proof-dir scratch/film-repertoire-readiness/superman-pilot/build-v4
```

The final checked build for this pass is
`scratch/film-repertoire-readiness/superman-pilot/build-v3/`:

- `source-pilot.musicxml`: the two transcribed parts.
- `source-flute1.musicxml` and `source-horn1.musicxml`: individual parts.
- `source-flute1-1.png` / `.svg` and `source-horn1-1.png` / `.svg`: notation
  proofs, visually compared with the source scans.
- `pulse-events.json`: every note/rest address, local duration, rational common
  onset/duration, written/sounding pitch, and attack/tie status.
- `review.json`: scope, counts, meter changes, engraving log, and limits.

All **10 tests pass**, including actual engraved-note coverage, exact local
and common bar lengths, the independent source-reading pitch fixtures,
accidental carry, triplets/septuplets, transposition, tie continuity, unique
source addresses, and rejection of corrupted measures/ties or unsafe output
destinations. Verovio reported no warnings for the individual-part engravings.

Visual review caught and corrected the final flute note in bar 48: it retains
the earlier **A-flat**, rather than introducing an unwritten A-natural. The
source's D5 accent in horn bar 46 is retained. Both fixes are present in the
final proof and fixtures. This is a checked local transcription sample; the
automated tests do not constitute an independent audit of the full 143 pages.

## Pilot follow-up

The complete structured conversion described at the top of this file now
supersedes the pilot-only coverage limitation. The original pilot remains an
independent 18 part/bar comparison fixture. The complete candidate still needs
full listening acceptance; automated duration and engraving coverage checks
do not constitute an independent note-by-note audit of all 143 reference pages.
