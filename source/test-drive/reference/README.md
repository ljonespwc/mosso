# Printed comparison evidence

Inspected 5 October 2026. These are local review references, not player assets
or a claim of a publication license. Hashes are in `manifest.json`.

## Published score sample

[Omni Music Publishing's product gallery](https://omnimusicpublishing.com/product/john-powells-how-to-train-your-dragon-full-orchestral-score/)
contains a public cue-page preview:
[Test Drive, printed page 170](https://omnimusicpublishing.com/wp-content/uploads/2020/09/HTTYD-3m20-Test-Drive.jpg).
Saved as `omni-test-drive-page170.jpg` (900 × 1287).
Earlier intake prose saying there was no public cue preview was incorrect.

The sample contains only five printed bars. Its roster includes electric
guitar, dulcimer, four large surdos, garbage cans, sleigh bells, metal shaker,
dhol, and other percussion colours not separately represented in our acquired
MusicXML. The guitar's opening is a sustained low D, but five bars cannot supply
the rest of the cue. No complete guitar or dulcimer part has been invented from
this sample. The transcription's generic percussion cannot be relabeled as the
original instruments without checking the actual notes and switches.

The engraved edition also separates some players differently from the XML.
One short sample does not justify applying new player assignments to 71 bars.

## Readable manuscript scan

[Scribd document 405469040](https://www.scribd.com/document/405469040/325491735-How-to-train-your-dragon-Score-HTTYD-3m20-Test-Drive-pdf),
uploaded by Fabrizio Riso on 8 April 2019, presents a 15-page scan titled
“How to train your Dragon / 3m20 Test Drive 1j”, John Powell, orchestrated by
John Ashton Thomas. This is a third-party manuscript upload, not an authenticated
publisher edition. Its roster and bar numbers correspond closely to the XML.

Pages were read in the ordinary browser viewer. Displayed page assets were
preserved through the browser's asset export; no subscriber download, payment,
URL guessing, or bypass was used. The viewer subsequently displayed its normal
ad-unlock panel for later pages. Further acquisition was not forced through it.
Preserved pages 4, 8, 9, and 10 correspond to printed page numbers in filenames.

Two narrow, plainly readable comparisons are implemented by
`../notation_corrections.py` in the derived player score only:

- **Page 4, bars 17–20, Violin II:** seven ordinary sixteenth notes per bar have
  double beams and no added tremolo stroke. Remove the XML's 28 spurious strokes;
  keep every original pitch, duration, and attack.
- **Page 9, bars 40–41, piccolo and Flute I:** D is the principal written note
  with a flat auxiliary trill held across the barline. The XML makes E-flat a
  simultaneous chord note. Restore an unmeasured trill and retain both source
  note ordinals on its principal event. Do not manufacture alternating attacks.

Four auxiliary event records are now represented by the written trill instead
of simultaneous noteheads. The original 7,811 source records remain accounted
for by 7,807 derived note records, with `source_notes: [1, 2]` on the four repaired
principal records. Original MXL and the source-only review remain unchanged.

Unresolved, deliberately unchanged:

- Flute II's lower principal accidental at 40–41 needs a clearer authoritative
  comparison; its original pitches are not silently changed.
- Flutes at 43–44 visibly use a different, three-stroke two-pitch notation.
  They must not receive the 40–41 trill repair merely because pitches adjoin.
- The manuscript's freely glissing string textures at 40–44 do not specify
  timed attacks through every intermediate pitch. No extra notes are created.
- Horns, trumpet pairs, trombone groups, oboe groups, and the combined harp
  grand staff still lack enough individual-player identities for a complete
  independent-player map. A voice is not automatically a player.

## Transcription update check

The current [MuseScore source](https://musescore.com/user/31852428/scores/10468993)
still describes its deliberate electric-guitar omission. A normal fresh
MusicXML download through the existing access produced the exact pinned
84,842-byte archive hash, `8e6a2dea5e5526b554c575340b10a25d62e2d90f6843f634815840e9dc44ffa7`.
There is no newer export fixing these gaps at the inspected source.

This is a complete recorded cue with a repaired transcription, **not a verified
complete original orchestration**. That distinction remains in its About panel
and source status.
