# Homepage note artwork

## Current staff animation

`score/` contains the current homepage artwork: the actual Violin II passage from bars 21–32 of the complete Octet finale. Its 74 notes retain the source spacing, beams, rests, accidentals, and ledger lines. The staff and quiet bar lines are drawn at their source positions; the original treble clef and E-flat-major key signature stay fixed at the left. Dynamics and other players' markings are omitted.

`score/manifest.json` keeps each source note ID, measure, beat, duration, pitch, position, and atlas cell. The complete neutral engraving and isolated note atlas use three SVG image requests instead of loading each note separately. Rebuild these four files with `python3 source/homepage-motion/prepare.py` from the project root. See [the extraction notes](../../../../source/homepage-motion/README.md).

The score moves right to left at **180px/second**, up from 140px/second. The eight colours and 0.26-second maximum flash window are unchanged: only the most recent note to cross the midpoint lights up. Rests, beams, staff lines, and the clef stay neutral. This remains a silent decorative loop, independent of the actual performance. Pause, reduced motion, and offscreen suspension are retained.

## Earlier unruled motif

These SVGs are extracted from bars 1–8 of the Cello II part in the complete finale of Mendelssohn's Octet. The original engraving is `source/mendelssohn-octet/finale/assets/continuous.svg`, with durations from the adjacent `timed-notes.json`. Paths are relative to the repository root.

`manifest.json` preserves the 38 source note IDs, durations, display positions, crop boxes, and eight extracted beam groups. Only files referenced by the manifest are included. Noteheads, stems, and pitch contour come from the source engraving. Staff lines, clefs, rests, and other annotations are omitted; spaces are tightened and beams repositioned to follow their notes. This creates a 1,716px looping decorative motif, not a complete reading score.

The earlier version moved this motif right to left at 140px/second. Its assets remain as the previous design reference; the homepage now loads `score/`.

Score: Alexander Klein / Mutopia Project, based on Julius Rietz's 1877 edition. The extracted and repositioned score artwork remains licensed under CC BY-SA 4.0. See `docs/credits.md` for the retained source links and attribution. No recording or player assets are copied into this folder.
