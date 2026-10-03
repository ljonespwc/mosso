# Homepage staff animation

The current homepage uses Violin II, bars 21–32 of Mendelssohn's Octet finale: 74 individually traceable notes, with the source's beaming, rests, accidental signs, ledger lines, pitch contour, and spacing. A quiet five-line staff and fixed treble clef/key signature make the passage readable as a score. Other instruments and dynamics are omitted. This is a silent, repeating visual excerpt, not playback synchronized to the recording.

The preserved source is `source/mendelssohn-octet/finale/assets/continuous.svg`; event IDs, pitches, beats, and durations come from the adjacent `timed-notes.json`. Neither source file is modified.

Run from the project root:

```sh
python3 source/homepage-motion/prepare.py
```

This uses only Python's standard library and writes four files under `app/images/home-notes/score/`: `manifest.json`, the complete neutral `notation.svg`, an isolated-note atlas `notes.svg`, and `clef.svg`. Source coordinates are scaled uniformly by 0.06. The manifest maps every atlas cell back to a source event; extraction fails if event and engraving IDs disagree. The chosen passage contains independent attacks with no tied continuations.

`app/home-motion.js` scrolls the artwork at 180 CSS pixels per second (previously 140), with the same eight colours and midpoint trigger. Only the latest crossing receives the existing brief glow and five particles. Beams and other notation remain neutral. The original pause, reduced-motion, visibility, and offscreen controls remain in place. The rendering uses cached SVG images and one small reusable colour-mask canvas.

The clef and key signature stay fixed on the left; scrolling music fades out before reaching them. The staff has a softer contrast than the notes. The hero's dimensions and the player pages are unchanged.

Score engraving: Alexander Klein / Mutopia Project, based on Julius Rietz's 1877 edition; adaptation licensed under CC BY-SA 4.0. See [project credits](../../docs/credits.md). Preserve this attribution when reusing the extracted artwork.
