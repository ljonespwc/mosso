# Additional conversion corrections and evidence

These changes supplement the independent JSON correction packets. They are
implemented in the durable converter and retain each original BRF address.
Numbers below are printed measure numbers unless explicitly marked BRF.

| Scope | Correction and evidence |
| --- | --- |
| Violin I 40 | Add the missing dot to the final source duration; printed part PDF125. |
| Upper winds and Violin I/II 60 | Spell the first twelve beamed sixteenths explicitly; BRF's beamed-duration shorthand otherwise becomes ambiguous. Printed flute PDF37 and violin PDF125. |
| Violin I 91 | Restore the missing C6 sixteenth in the run; printed violin PDF126. |
| Glockenspiel 14 | Replace the erroneous closing quarter/eighth-rest sequence with the printed dotted-half rest; PDF114. |
| Glockenspiel 48 | Correct the leading half-rest typo to an eighth rest, preserving the actual C4/F4/A-flat4 pickup; PDF114. |
| Snare 61 | Remove an extra leading dotted-quarter rest; PDF110. |
| Snare 66 | Restore the missing dot on the opening quarter; PDF110. |
| Snare 106 | The whole rhythm repeats105; restore the second explicit beat-repeat cell; PDF111. |
| Strings 122–123 | Remove decoder-carried repetition state, retain the real tied sustain and the 123 lunga fermata; conductor PDF31 and parts PDF127/131/135/139/143. |
| Cello 118–124 | An octave-prefixed repeated interval is an additional chord pitch, not interval doubling. Restore base-relative chord calculation; no inherited lower pitches after 118. PDF139. |
| Violin I 119–120 | A Braille sixteenth-repetition sign on an eighth note means one added MusicXML slash. Eleven slashed eighths follow 119's opening octave chord; all twelve eighths in 120 are slashed. PDF127. |
| Harp 34/104 | Serialize lower-staff gliss starts before upper-staff ends; unchanged notes/durations. |
| Flute I, Oboe I, Bassoon I/II 36; Bass Clarinet 42 | Explicit BRF `>c'7>3` brackets the repeated dotted-quarter beat: local quarter positions 3.0–4.5. Copied note columns must not shift the wedge after that beat. |
| Piccolo 52 | Remove swell marks copied into BRF 49; both the individual part PDF33 and conductor PDF14 show no such marks in this part. Flute markings remain. |
| Brass 86; Snare 99 | Printed crescendi end at the next barline, with no added dynamic. Conductor PDF22 and PDF26, snare part PDF111. |
| Ensemble 104 | Crescendo ends at 105 boundary in conductor PDF27; explicit stop restored for the independently checked roster. Timpani already contains its source stop. |

Source direction closures at an explicit following dynamic or opposite wedge
use that exact source position. Independent voices retain separate identities;
manual `stop_after` means a MusicXML stop at the note's exact end, not a new
wedge type. Unmeasured three-stroke rolls and alternating free tremolos do not
acquire synthetic attacks.

The original raw source remains unchanged. Syntax-only normalization (Braille
ASCII aliases, removable prose labels, and dangling page/header cells) is
visible in `conversion/trial_corrections.py` and `mapped_source.py`.
