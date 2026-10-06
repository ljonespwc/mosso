# Superman: three printed-source checks

Checked 5 October 2026 against the acquired, unchanged
`reference/superman-march-score-and-parts.pdf`. Its SHA-256 is
`aa18a134a84b3b63b5fa2a129a1b7aa0472452593c6b8360360f2d872e48d052`.
The paired JSON contains complete replacement measures and exact source
addresses, using the existing missing-bar packet's notation. Original PDF and
Braille files remain unchanged. Integration belongs to the Superman importer.

## Contrabass lower divisi, printed bar 40

PDF page 141, second system, second measure, lower staff; corroborated in
conductor page 11, last column. The lower arco half of the section plays
**C3 quarter + eighth rest, then F2 quarter + eighth rest three times** in
12/8. These are written pitches (the bass sounds one octave below).

Braille block 37, physical line 844, is `_?x^]77`. It lacks the rest after
the first F2, before the repeat signs. `_?x^]x77` restores the printed rhythm.
The upper half of the section has its own dotted-quarter phrasing: keep the
divisi voices distinct within the Contrabass identity. No ties, extra attacks,
or articulation marks are supplied to the lower voice.

## Glockenspiel, printed bars 67 and 68

PDF page 115, third system, second and third measures; conductor page 18,
second and third columns independently agree. **Bar 67 is a whole-measure
rest.** Bar 68 has **G5 sixteenth, G4 sixteenth, G3 eighth, eighth rest,
dotted-quarter rest, dotted-half rest**. The first G5 has an accent and the
first two notes share a double beam. These are normal attacks, not grace notes.

Braille block 64 spans two bars (printed 67-68), but its glockenspiel line
1701 contains only the second bar's figure. Prepending `m ` supplies the
missing whole-bar rest. This repairs that two-bar block; later blocks stay at
their original positions. In particular, do not put the descent at 67 or
move the later repeated figure at printed 73. The JSON preserves the printed
dotted-quarter rest rather than the Braille's equivalent quarter-plus-eighth
rest spelling.

## Trumpet II, printed bar 6

PDF page 86, second system, second measure; conductor page 3, sixth column.
The bar is **D5 quarter, A4 quarter, D4 half**, all accented, in 4/4. All
three are separate attacks. The D4 is natural under the two-sharp key
signature, has no printed accidental, and does not tie to the next bar's
B-flat4.

The two-bar Braille block at 5 has a stray terminal backtick on the Trumpet II
line (physical line 83). The trial normalization turns it into a dangling
`@`. Removing that orphan character is supported by both printed sources;
there is no missing tie or accidental to reconstruct. The complete bar in
the JSON also preserves the three printed accents.

## Validation and limits

The four replacement measures each sum to their full local duration: six
quarter units in the three 12/8 bars, four in the trumpet bar. There are no
new grace events, tremolo subdivisions, unverified ties, or synthetic attacks.
This packet resolves only these three questions; it is not a full note audit
of the Superman transcription. The separate snare review is not duplicated.

## Violin divisi octave continuity, printed bars 14-15

A further independent tie audit checked Violin I (PDF124) and Violin II
(PDF128), first system last bar and second system first bar. Conductor PDF5,
columns 2-3, corroborates both voices. These pitch-only repairs are recorded
separately in the JSON so they cannot replace an entire bar accidentally.

- Violin I sustains A-flat6 and A-flat5. The lower pitch stays A-flat5 in
  bar15; the parser's A-flat4 is an octave error. Normalized Braille block13
  changes `<;s'<"-` to `<;s'<.-`.
- Violin II sustains E-flat6 and D-flat6. The lower pitch stays D-flat6 in
  bar15; the parser's D-flat4 is a two-octave error. Normalized block13
  changes `<;p'<"/` to `<;p'<;/`. The two printed flat signs belong to
  separate notes; this is not D-double-flat.

Both pitches are tied from bar14's dotted-quarter chord to its dotted-half
chord, across the barline into bar15's dotted-half chord, then to the following
eighth chord. Preserve all tie flags and durations. Neither bar15 chord adds
an attack. The normalized Braille substitutions are the Superman lead's
proposed parser fixes; the independent evidence here is the printed pitch and
tie chain.
