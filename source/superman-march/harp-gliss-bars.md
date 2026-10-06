# Superman harp glissando audit

`harp-gliss-bars.json` checks the complete four-page harp part against the
printed source: PDF pages **120–123**, John Williams Signature Edition,
04490227. The original PDF remains unchanged and its SHA-256 is pinned in
the JSON.

The replacement set covers **30 printed bars and all 21 unmeasured
glissandi**. Each replacement preserves the duration-bearing starting note,
the endpoint, actual rests, staff, dynamics, articulation, and any 8va.
The small beamed scale illustrations remain reference data only. They must
never become exact timed attacks in the displayed score.

## What distinguishes a glissando from a measured run

The glissando examples have a separate long stem on the first note, with its
real duration (often a dotted quarter or dotted half), followed by an
unnumbered beamed pitch collection and a wavy glissando line. Treating each
pitch in that collection as another timed note double-counts the span and
can create convincing but unsupported attacks even when a parser returns a
matching total duration.

Printed bars **50 and 52** are different: they have explicit **7:6** groups.
Each has 14 real measured sixteenths in two groups, followed by the G5 eighth
and two eighth rests. Those notes must remain. `measured_run_checks` records
the complete shared voice and its event-by-event staff assignments, including
the printed initial rest on both staves. It is a reference check rather than
a request to replace those measured notes with glissandi.

## Checked spans

Pitches below include the sounding effect of printed 8va. The JSON itself
retains written pitch plus event-specific octave-shift metadata.

| Printed bars | Duration-bearing glissando notes |
|---|---|
| 14 | G3 dotted quarter → A-flat6 dotted quarter |
| 15–16 | F3 dotted quarter → G6 quarter |
| 16–17 | G3 dotted quarter → G6 quarter |
| 18–19 | G3 dotted quarter → C7 eighth |
| 34 | C3 dotted half → C7 eighth |
| 42–43 | C3 dotted quarter → C6 eighth |
| 48–49 | C4 dotted quarter → C7 dotted quarter → C4 dotted quarter → C7 eighth |
| 58–59 | G3 dotted quarter → G6 eighth |
| 61–62 | C4 dotted quarter → E6 eighth |
| 66–67 | C3 dotted half → **F6 dotted quarter** |
| 70–71 | C3 dotted quarter → C7 dotted quarter → C5 dotted quarter |
| 76–77 | C6 dotted quarter → C4 dotted quarter → B-flat6 eighth |
| 84–85 | E-flat3 dotted half → B-flat6 eighth |
| 93–94 | B-flat3 dotted quarter → B-flat6 eighth |
| 99–100 | F4 dotted quarter → F6 eighth |
| 104 | F3 dotted half → F6 eighth |
| 115–116 | G3 dotted half → G6 eighth |

Bar 67 is **F6**, not G6: the head sits above the E6 ledger line, and the
Braille bar 64 F dotted-quarter sign corroborates it. Bar 71 also retains
the separate left-hand C3 eighth in the second half. Bar 77 keeps its real
G4/E-flat4/B-flat3 pickup; it is not part of the glissando.

## Integration contract

- `parts[0].measures` uses the established `staves` source schema. All
  written pitches are untransposed harp pitches.
- `octave_shift_semitones: [[event, 12]]` applies to that event only. Apply
  it exactly once for sounding pitch and render the original written octave
  with 8va where supported. It must not spill into the following low endpoint.
- `glissandi` contains explicit source/target event addresses. The intermediate
  pitch arrays are marked `illustrative_scale_is_timed: false` and
  `intermediate_attacks: false`. The actual source and target attacks remain.
- `slurs` preserves the printed curved connections separately from glissandi.
  These are not ties. Open resonance marks remain `laissez_vibrer`.
- `implicit_rest_events` are **invisible alignment spacers** where notation
  crosses to the other staff. They complete each staff's clock; they must
  not appear as newly invented rest glyphs in an engraving.
- All addresses, staff numbers, and event ordinals are one-based. Measure
  columns include an entire multimeasure rest as one printed column.
- No surrounding harp measures, original PDF, Braille source, shared decoder,
  or production player was changed by this audit.

## Verification and limits

The independent scratch check passes: pinned PDF hash, **60 exact 12/8
staff-bars**, all 21 glissando endpoint references, two complete measured
cross-staff runs, source pitch fixtures, and annotation bounds. Each full
staff has six quarter units, equivalent to four common dotted-quarter pulses.
The check is `scratch/superman-missing-bars/check_harp.py`; high-resolution
page renders and enlarged reading crops are beside it.

The corrected MusicXML still needs an engraved comparison after integration.
This audit distinguishes source notation from inferred performance detail;
it does not claim an exact sequence or timing for the notes inside an
unmeasured sweep.
