# Homepage note artwork

These SVGs are extracted from bars 1–8 of the Cello II part in the complete finale of Mendelssohn's Octet. The original engraving is `source/mendelssohn-octet/finale/assets/continuous.svg`, with durations from the adjacent `timed-notes.json`. Paths are relative to the repository root.

`manifest.json` preserves the 38 source note IDs, durations, display positions, crop boxes, and eight extracted beam groups. Only files referenced by the manifest are included. Noteheads, stems, and pitch contour come from the source engraving. Staff lines, clefs, rests, and other annotations are omitted; spaces are tightened and beams repositioned to follow their notes. This creates a 1,716px looping decorative motif, not a complete reading score.

`app/home-motion.js` moves the motif right to left at 140px/second. Notes are neutral except for the latest note crossing the midpoint, which briefly lights up in one of eight colours. This is a silent homepage animation; its decorative colour cycle and timing are independent of the performance player. Pause, reduced motion, and offscreen suspension are supported.

Score: Alexander Klein / Mutopia Project, based on Julius Rietz's 1877 edition. The extracted and repositioned score artwork remains licensed under CC BY-SA 4.0. See `docs/credits.md` for the retained source links and attribution. No recording or player assets are copied into this folder.
