# Superman structured-source conversion — complete local candidate

The complete source now covers all 124 printed bars,33 source performer identities,
35 instrument parts, and37 staves. It is a local review candidate. Automated
coverage and targeted printed comparisons do not imply a full independent
note-by-note audit or publication approval.

The durable original, correction packets, converter patch, and compressed
structured snapshot are retained in this folder. See [conversion/README.md](conversion/README.md)
for reproduction and `full-source-status.json` for the current frozen hashes.

## Source and bar correspondence

- [BrailleOrch BOR304](https://www.brailleorch.org/en/bor304/), transcribed by
  Hu Haipeng in 2018. The acquired archive contains ASCII music Braille, not
  MusicXML. Original: `reference/braille-orch-superman-march.brf`.
- Printed reference: `reference/superman-march-score-and-parts.pdf`, unchanged
  John Williams Signature Edition, 143 pages, SHA-256
  `aa18a134a84b3b63b5fa2a129a1b7aa0472452593c6b8360360f2d872e48d052`.
- Braille has 121 numbered bars, represented by 114 sections. The print has
  124. Printed bars **9, 10, and 17 are absent from the Braille**.
- Mapping: Braille 1–8 → print 1–8; Braille 9–14 → print 11–16;
  Braille 15–121 → print 18–124.
- Conductor PDF page 4 establishes the extra C vamp bars 9 and 10. Page 6
  establishes missing 17: Braille 15 contains the trumpet pickup and harp run
  from printed 18, followed by the main theme at Braille 16 / printed 19.
  Printed 41–49 and the final bar independently confirm the later +3 offset.
- `missing-printed-bars.json` independently restores all 99 part-bars from the
  printed score, with complete local durations and source addresses. Do not fill these bars by blindly repeating the whole orchestra.

The transcriber explicitly specifies downward intervals for all parts. Silent
parts are omitted, per the project's [format documentation](https://www.brailleorch.org/en/how-to/).
ASCII punctuation also has lowercase aliases: backtick→@, braces→brackets,
vertical bar→backslash, tilde→caret. Ordinary string uppercasing alone does not
normalize those aliases.

## Local decoder

The official [Braille Music Compiler](https://github.com/mlang/bmc) at revision
`d77eaeee2362e6ea544bc76f06fb2ba2a2dfe428` is built in
`scratch/superman-braille/bmc/`. It is GPL-3.0 software; its source/license and
local modifications are preserved in `conversion/bmc-superman.patch` with
its license. The custom CLI is retained as `conversion/decode.cpp`; compiled
objects and Boost 1.85 headers remain ignored scratch assets. No system installation was performed.

```sh
python3 scratch/superman-braille/build.py
python3 scratch/superman-braille/trial_sections.py
python3 scratch/superman-braille/compare_pilot.py
```

The build helper currently checks translation-unit timestamps, so touch the
affected `.cpp` after editing an included header. Do not run concurrent builds.

The stock compiler needed concrete corrections before this source could be
used: an unsafe asynchronous capture, beat-repeat suffix lengths, compound
7:6/8:6/9:6 groups, exact counted groups where the printed notes establish
their counts, and interval doublings. The custom JSON exporter rejects
compiler diagnostics and unresolved nonpositive durations. A success exit
from the unmodified compiler was insufficient: ambiguous interpretations
could otherwise emit zero-duration notes.

`section-trials/audit.json` distinguishes `duration-candidate`, `rejected`,
`duration-mismatch`, and `silent-omission`. A duration candidate is a complete
parse with the expected bar length, **not** an independent notation audit.
The raw Braille, source line, normalization input, decoder output, and log are
preserved separately. Normalization removes annotation cells only for pitch/rhythm parsing.
`mapped_source.py` retains exact character origins; the assembler restores
source directions, articulations, slurs, ties, tremolos, fermatas, and staff
assignments from those addresses. Unmeasured rolls and illustrative harp
scales never invent exact attacks.

## Independent checks already completed

All 18 part/bar comparisons for Flute I and Horn I, printed 41–49, match the
manually checked `pilot-notes.json` pitches, onsets, and durations. Adjacent
rests are merged only for comparison. This covers the two 7:6 runs and the
part-local 12/8 versus 4/4 relationship. Annotation differences are a separate
check: for example, the printed horn accent at 46 must survive even where the
Braille omitted it.

The print also reveals actual source omissions beyond whole bars. In printed
22, Flute I's final E6 eighth and two eighth rests are absent from its Braille
bar 19. Such discrepancies require explicit printed-source corrections,
not stretching preceding notes to make the total fit.

## Printed corrections and interpretation checks

- `missing-printed-bars.json`: every instrument in printed 9, 10, and 17.
- `source-corrections.json`: missing printed 22 endings; piano LH remains the
  complete original D5-ending voice, while the RH missing ending is restored.
- `source-corrections-et.json`: double-bass lower divisi 40, Glockenspiel 67–68,
  Trumpet II 6, and tied violin lower octaves 14–15.
- `harp-gliss-bars.json`:30 complete endpoint measures,21 unmeasured glissandi;
  measured 7:6 runs 50/52remain actual timed notes. Harp 67 is F6, and independent
  bass attacks 71/77 are preserved. Invisible alignment spacers do not engrave
  extra rests.
- `conversion/trial_corrections.py`: exact remaining source-cell corrections,
  including source-addressed wind/Violin I 60 beaming, Violin I 40 dot and 91 missing C6,
  and snare 61/66/106 source rhythm cases.

The final passage exposed important decoder cases: a repetition cell is
postfix, and a closing single cell ends a doubled passage on that note.
The actual eighth-note slash is one additional slash (sixteenth subdivision),
not two additional slashes. Plain tied strings 122–123 remain sustained, and
123 retains the printed lunga fermata. Adjacent equal-size chord intervals with
explicit octave prefixes are separate pitches, not doubling instructions.
All chord intervals are based on the written note, per BANA 9.1.

Source slur namespaces follow independent voices. Harp cross-staff spans keep
their explicit common identity; bars 34/104 serialize lower-staff starts before
upper-staff ends without changing any onset. Two-note tremolo endpoints keep
their actual duration while MusicXML preserves the larger printed note type.

## Acceptance boundaries

Every part and voice has exact rational bar coverage; every event retains a
BRF or printed source address. All 18 independent Flute I/Horn I pilot comparisons
pass. The source test suite checks tied continuity, real ending sustains,
measured slash termination, missing-bar provenance, and harp endpoints.
Full engraving verification found an actual SVG notehead for every one of
24,764 pitched/unpitched viewing-event IDs, with zero missing IDs and zero
Verovio warnings. Both the final 123 sustain/fermata and the independently
checked Cello 118 combined-divisi chords are regression fixtures. Nine
full-source tests pass. The snapshot reproduces byte-identical MusicXML.
Verovio warnings alone are not a reliable pass/fail gate.

The next acceptance layer is the real recording: rerun full alignment after
source changes, retain the reviewed opening/closing acoustic anchors, and
inspect/listen to the complete local player. The source audit does not assert
that every note in all 143 PDF pages was independently proofread.
