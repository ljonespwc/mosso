# Superman printed bar 22: missing ending

`source-corrections.json` preserves the final dotted-quarter pulse omitted in
the Braille transcription's bar 19, which corresponds to printed bar 22.
It is an append patch; it must not replace the preceding notation.

Individual printed parts were rendered and checked directly. All source
addresses are in the JSON. Seven wind endings, the triangle, and the piano upper
staff each contain an eighth note followed by two eighth rests. Each starts
at local quarter-unit 9/2 and finishes at 6, restoring the complete 12/8 bar.

The pitched wind/piano note closes a slur and still produces a new attack.
The triangle's ending eighth instead closes a tie from its dotted-half roll,
so it must not produce an extra attack. The roll itself must remain an
unmeasured tremolo, without guessed attacks.

Piano upper-staff E5 is written under an 8va bracket and sounds E6. The lower
staff is already complete in the Braille: its D5–C5 tremolo ends D5 eighth
then two eighth rests, in loco. Do not append another ending. An earlier
E5 reading was corrected after enlarged visual review. The clarinet I ending is written F-sharp5 from the
two-sharp key signature; clarinet II is written E5. The correction preserves
written pitches and leaves instrument transpositions to the converter.

The original PDF and Braille data remain unchanged. Tests in
`test_missing_bars.py` check all nine appended staff suffixes' durations, the octave and
instrument distinction, and the triangle's tie semantics. Integration still
needs an engraved visual comparison.
