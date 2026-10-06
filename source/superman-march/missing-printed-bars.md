# Superman: three printed bars omitted by the Braille source

`missing-printed-bars.json` independently transcribes printed bars **9, 10,
and 17** for all **33 instrumental identities**: 99 part-bars and 106
simultaneous staff-bars. This supplements the Braille conversion; it is not a
transcription of the complete score or an audio-alignment claim.

The unchanged source is `reference/superman-march-score-and-parts.pdf`,
John Williams Signature Edition, conductor 04490228 / parts 04490227,
SHA-256 `aa18a134a84b3b63b5fa2a129a1b7aa0472452593c6b8360360f2d872e48d052`.
The PDF was read as rendered notation. The conductor score controls:

| Printed bar | PDF page | System | Measure column | Local meter |
|---|---:|---:|---:|---|
| 9 | 4 | 1 | 2 | 12/8 |
| 10 | 4 | 1 | 3 | 12/8 |
| 17 | 6 | 1 | 2 | 12/8 |

Addresses and event ordinals are one-based. Every staff totals six local
quarter-note units, equivalent to four shared dotted-quarter pulses. There
are no tuplets or tied continuations in these three bars. Whole-measure rests
were inspected across the entire conductor system.

## Details that must survive integration

- Pitches are written pitches. Metadata retains ordinary transposition:
  B-flat clarinet/trumpet −2, bass clarinet −14, F horn −7, double bass −12,
  piccolo +12, glockenspiel +24 semitones. Do not apply those twice.
- Equal-pitch curves in the bass ostinato are slurs, not ties. Cello and bass
  have slurs 1→2, 4→5, and 11→12 in bars 9–10. Bass clarinet and bassoon
  conductor staves have the first two slurs.
- The separate bass clarinet/bassoon parts differ in articulation: PDF 60/63
  omit those slurs and mark staccatos 3, 6, and 8–12. The conductor marks
  slurs 1→2/4→5 and staccatos 2, 3, 5, 6. The JSON preserves the conductor
  reading and documents the variant without combining incompatible marks.
- Separate printed parts corroborate bar 17 written pitches: clarinets I/II
  E6/D6; horns I–IV D5/G4/D5/A4; trumpets III/IV A4/E4; trombones I/II D4/C4.
  Trumpets I and II rest. Exact individual-part addresses accompany each
  relevant measure.
- Piano and harp retain two staves. Piano bar 17 has G5/G6 above and G4 below;
  both printed staves are treble clef there.
- Viola bar 17 has two printed alto-clef divisi staves, retained as one Viola
  identity: D4/G4 above, G3/C4 below. Chord members remain simultaneous.
- Harp G6 is the written quarter-note endpoint of the preceding glissando.
  Printed rests and the open resonance mark remain. No intermediate
  glissando pitches or attacks are invented, and no guessed tie extends the
  endpoint across its rests.
- Percussion I and II bar 17 have explicit one-measure repeat signs. Their
  rhythm expands printed bar 16, retaining `measure_repeat_from: 16` and
  its source address. `U:duration` means an actual unpitched event, not a
  surrogate MIDI pitch. Cymbal resonance uses `laissez_vibrer`, not a tie.
- New dynamics appear only where printed inside these bars. Earlier
  inherited dynamics should continue normally during integration.

## Read and validate

Ordinary staves use `notes`; a list within it is one simultaneous chord.
Multi-staff measures use `staves`, each with `staff`, `clef`, and its complete
note/rest sequence. Beam/slur/articulation ordinals are local to that sequence.
Parent-level piano/harp directions apply to the common measure.

Run `.venv/bin/python source/superman-march/test_missing_bars.py`.

Eight tests pass, checking the pinned source, inventory, all 106 staff-bar
durations, addresses, annotation bounds, independently read player pitches,
multi-staff/unpitched semantics, and slurs versus ties. Integration must still
render the resulting MusicXML for a visual check. These tests establish this
supplement's consistency, not the correctness of the surrounding 121 bars.

Reading aids live in ignored `scratch/superman-missing-bars/`. Regenerate the
conductor page using the existing Poppler installation with `pdftoppm -f 4
-l 4 -r 500 -png -singlefile` and the source PDF; page 6 covers bar 17.
No original PDF or Braille data was modified.
