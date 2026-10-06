# E.T. player assignment review

Checked 5 October 2026 against the complete, 22-page conductor-score reader
preserved in `reference/conductor/`. `provenance.json` records the normal
ad-supported acquisition, original image hashes, and local-only status. The
publisher's official opening sample independently confirms the roster and first
five bars. Page numbers below refer to **document images**, not printed folios.

This review resolves the numbered wind/brass players. It is not a complete
note-for-note edition audit or a declaration that all transcription errors have
been found. `Flying_Theme.mxl` remains byte-identical to the acquired source.

## Rules read from the printed score

| Source | Printed evidence | Derived player assignment |
| --- | --- | --- |
| P1 | Flutes 1/2 staff; “1. solo” in the opening (pages 3–4) and bar 30 (page 9); “a2” at bars 10, 25, 33, 44, 75, 87 (pages 4, 8, 10, 13, 20, 22). Explicit two-note lines at 18–24 (pages 6–8). | Opening and bars 30–31: I. Explicit two-note passages: upper I / lower II. The marked a2 passages: both players. Bar 68 is handled with P2 below, so no third duplicate is introduced. |
| P2 | Printed second flute staff is numbered **3**, not 2 (pages 4–15). “To Piccolo” at 55; “Piccolo” at the nine-note entry in 62 (pages 15, 17). At 68 the top 1/2 staff has unison flutes and the next staff has piccolo (page 18). | Most P2 notes belong to Flute III. Bars 62–63 move to the Piccolo row and sound an octave above the written pitch, correcting the transcription's flute transposition. Bar 68 is the duplicate Flute II line; P1 supplies I and P3 supplies piccolo. |
| P3 | Piccolo notation at 68–72 and 87–89 (pages 18–19, 22). | Piccolo. The Flute III and Piccolo rows represent instruments doubled by the same third flutist. |
| P8 / P9 | Bassoon staves initially numbered 1/2 and 3; a2 at 20 and 27 (pages 7, 9); “1.” at 35 and a2 at 38 (page 11). At 55 a transfer line moves player 2 to the lower staff (page 15); pages 16–18 explicitly label staves 1 and 2/3. By 73 the labels return to 1/2 and 3 (page 20). | P8 is I/II outside 55–68, except I-only runs at 35 and 37. In 55–68 P8 is I; P9 divides into II/III. Else P9 is III. Preserve separate voice rhythms at 62: II sustains G while III moves C to G. |
| P10 / P11 | Horn staves 1/2 and 3/4 throughout. Paired notes in opening; a2 unisons at 29, 50, later 63, 73, and 83 (pages 9, 14, 17, 20–21). “3.” at bar 55 and “+4” at 58 (pages 15–16). | P10 splits I/II; P11 splits III/IV. Shared-stem dyads are upper/lower. Marked a2 writing belongs to both. P11 bars 55–57 belong to III alone; IV rejoins at 58, including the subsequent single-head unison at 60. |
| P12 / P13 | Trumpet staves 1/2 and 3. “2.” at 63, “+1” at 68 (pages 17–18); “1. Solo” at 77, “+2” at 79 (pages 20–21). | P12 63–67: II only. P12 77–78: I only. Paired passages divide I/II. At 68 and 79–82 preserve separately stemmed voices, including the voice crossing at 68; do not resort these by pitch. P13 is III. |
| P14 / P15 | Tenor trombones numbered 1/2, separate bass trombone. Two-note shared stems for most material; independently stemmed lines at 78–82 (pages 20–21). | P14 upper/lower shared-stem notes are I/II. Preserve explicit independent voices and different durations at 78–82. P15 is bass trombone. |

Oboes, clarinets, tuba, percussion, keyboards, harp, and strings retain their
encoded events. The published orchestration specifies one pianist doubling
celesta; the two instruments retain separate rows and connected grand staves.
There are **36 instrument rows and 39 staves**, not 36 individual musicians.
String rows represent sections.

## Mechanical safeguards

`player_assignments.py` is specific to this pinned source. The transformation
records the original part, measure, and note ordinal for every sounding event.
An explicitly shared unison points both players back to the one notated source
event. Original dyads and separately stemmed voices are distributed, never
duplicated as additional harmonies. Unexpected source notes, chord cardinality,
overlap in an independent wind/brass player, unrepresentable rest gaps, or recipe
roster changes fail preparation.

Directions retain their exact measure offsets. Ties, durations, written pitches,
articulations, tuplets, and slurs are copied. The one correction to sounding
pitch is P2's ten piccolo notes in bars 62–63 (+12 semitones); written notation
is unchanged. Generated rests fill only derived player silence, carry
`source_note: 0`, and are listed separately in `import-report.json`. They do not
pretend to be original source rests. The older source-staff diagnostic and its
one-to-one source tests remain reproducible.

Unchanged parts retain their original score-instrument and MIDI declarations
when the part list is rebuilt. All 11 unpitched percussion note references
resolve to their original declarations in the correct part; no synthetic audio
is introduced.

## Annotation repairs

Two bounded repairs accompany the checked player version. Both are recorded in
`annotationCorrections` and tested without changing note timing or pitch:

- All 22 source dash directions at bar 53 now explicitly say `staff=1`.
  The source already has matching starts and stops, but Verovio fails to match
  later parts when that valid MusicXML default remains implicit. This preserves
  the original start and stop beats and removes the unclosed-extender warnings.
  Investigation used the official Verovio `ReadMusicXmlDirection` implementation:
  <https://github.com/rism-digital/verovio/blob/develop/src/iomusxml.cpp>.
- The upward harp glissando in bar 16 starts at source note 12 (F4) and reaches
  the existing upper-staff note 3 (G6). Conductor image 6 shows that connection.
  The transcription omitted glissando number 2's stop at G6; that stop is now
  present. The subsequent downward glissando is unchanged. No intermediate
  attacks or new notes are created. The lower voice is serialized before the
  upper voice in this one bar, with the unchanged full-bar backup, so Verovio
  encounters the gliss start before its stop. Original note ordinals are tagged
  before this rearrangement; staff, voice, beats, durations, and pitches remain
  identical and are checked against the untouched original.

The earlier boundary-relocation and renumbering hypotheses did not solve the
extender issue and are not used. The accepted repair only makes the existing
staff identity explicit.

Printed page/bar index: 3 = 1–5; 4 = 6–10; 5 = 11–14; 6 = 15–18;
7 = 19–22; 8 = 23–26; 9 = 27–30; 10 = 31–34; 11 = 35–38;
12 = 39–42; 13 = 43–47; 14 = 48–52; 15 = 53–56; 16 = 57–60;
17 = 61–64; 18 = 65–68; 19 = 69–72; 20 = 73–78; 21 = 79–83;
22 = 84–89.
