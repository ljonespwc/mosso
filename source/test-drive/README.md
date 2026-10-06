# Test Drive — original 2010 cue 3m20

**Complete recorded cue with a repaired transcription, for local review; not an accepted original orchestral edition.** Lance supplied the purchased MuseScore MusicXML and complete original soundtrack FLAC on 5 October 2026. Both originals are pinned here. Printed-reference repairs keep every original note accounted for. Unresolved combined players stay labeled; no missing guitar part, individual player assignment, or ornament attacks are invented.

## Prepare the listening diagnostic

From the repository root:

```sh
DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib .venv/bin/python app/tools/prepare_piece.py \
  source/test-drive/recipe.json --output scratch/test-drive-preview \
  --cache scratch/test-drive-cache --port 8062
```

Use a new output directory. This command does not change the accepted app or publish anything. The root task serves the player through its local film-review hub. All source rows now have instrument portraits, including the unusual winds, keyboards, and percussion. The About panel leads with listening guidance and Powell's story, with transcription limitations in its source credits.

The score has 71 written bars, including six initial silent count-in beats not performed in this recording. The adapter excludes that empty lead-in and presents a two-quarter pickup from original bar 2, then bars 3–71. This gives **70 performed measures, 278 quarter beats, 36 source parts, and 38 staves**. All **7,811 original note records** remain accounted for: **7,807 derived records**, with four auxiliary chord notes represented by written trills, preserve the original note addresses. The actual 155.853333-second recording continues through its natural decay.

See [the timing evidence](timing-review.md) for the source-range decision, recording anchors, the rejected false fast-tempo match, and remaining listening checkpoints. Automatic preparation passing does not mean a human has accepted the full timing or the transcription's orchestral fidelity.

Latest generated review: `scratch/test-drive-preview-v6/`, asset revision `824c11715e86a90c`. All nine preparation stages pass. It has 7,806 timed notes plus one written grace note, 19 score tiles, three sprite atlases, all 36 portraits, and the full audio. Ten source tests and pattern/runtime/dynamics/visual-effect checks pass. v6 differs from the fully verified v5 only in its corrected recording/transcription credit line; source events and timing hashes match. The previous versions remain comparison artifacts. Browser review is coordinated by the root task through port 8062; listening acceptance remains pending.

## Run the source review

From the repository root:

```sh
.venv/bin/python source/test-drive/test_source.py
.venv/bin/python source/test-drive/prepare_source.py \
  --output scratch/test-drive-source-review \
  --engrave-proofs
```

Use a new or empty output directory under `scratch/` for each run. This separate source-only importer produces the untouched 71-bar event range, source-address references, an unresolved-player roster, a review report, and four written-notation excerpts. `prepare_source.py` generates no player or audio; `adapter_test_drive.py` and `recipe.json` provide the separate listening path above.

The optional engraving uses existing Verovio and shows the export as written: woodwinds and brass around bars 39–44, celesta/harp bars 17–20, and Violin II bars 17–20. Ambiguous source notes are retained visibly, not silently corrected. Source notes within the excerpts remain byte-for-byte equivalent XML elements; opening inherited clef/key/meter attributes are restored so an excerpt is readable.

## What passed

- The acquired archive is complete through **71 bars** in all **36 source parts**, occupying **38 staves**, with final double bars and a consistent 4/4 measure duration throughout.
- The unmodified raw MusicXML importer handles all **7,811 note records and 2,002 rests**. Every one of the original **9,813** note/rest records retains its unique source part, bar, ordinal, voice, and staff address.
- Written/sounding transposition metadata is preserved. The seven unpitched-percussion staves retain `pitch: null`, display position, and the original MusicXML instrument mappings.
- Ten local tests cover original hashes, full written-bar coverage, exact source-address coverage, unresolved groups, unpitched notation, source-only preservation, safe output paths, lead-in normalization, printed-reference repairs without invented attacks, and every required portrait asset.

## Printed-reference repairs

`notation_corrections.py` modifies only a derived copy. The source-only review
above remains unchanged. [Preserved references and provenance](reference/README.md)
explain each exact location and the limits of the evidence:

- Violin II, bars 17–20: remove 28 extra tremolo strokes that are absent in the
  printed manuscript. All pitches, durations, and attacks stay intact.
- Piccolo and Flute I, bars 40–41: replace simultaneous D/E-flat chord notation
  with the printed unmeasured trill. Four auxiliary note records are carried as
  `source_notes` on the principal events. No alternating attacks are invented.

The adapter fingerprints both correction code and the two evidence images.
Every correction appears with source part, bar, ordinals, and reference in its
generated import report.

## What still needs musical evidence

Eight source staves combine different instrumentalists: Oboes 2/3; Horns 1–6 and 7–12; Trumpets 1/2 and 3/4; Trombones 1–4 and 5/6; and both harps. Their voices do not reliably distinguish those players. Voice 1/5 on the harp is upper/lower staff, not Harp I/II. No independent-player map is asserted.

The export omits electric guitar; the author explicitly says so. Omni's public
sample also shows dulcimer and more specific percussion colours than this
transcription. The source must not be called a complete original orchestration.
The printed manuscript confirms that wind passages do not all use the same
ornament: 40–41 trills and 43–44 free tremolo need different treatment. Flute II's
40–41 accidental, later ornaments, and free string glissandos remain unchanged
where evidence is insufficient. After the narrow repairs, 154 free or unsupported
tremolo markings remain deferred with no invented subdivisions.

The original soundtrack is acquired and structurally matched to the complete recorded cue. Full listening acceptance remains open, along with the edition questions above. The source gaps and required evidence are recorded in `source-status.json` and the diagnostic About panel. Source slur endpoints and an unclosed glissando also produce engraver warnings, retained for notation review rather than silently repaired.

## Provenance

- Original: `test-drive-original.mxl`, **84,842 bytes**.
- SHA-256: `8e6a2dea5e5526b554c575340b10a25d62e2d90f6843f634815840e9dc44ffa7`.
- Recording: `recording.flac`, SHA-256 `e2d6012e8d8782f99d16ffe38111bfd2d7d521e2212267e61cd29e6b4cb6572c`; complete 155.853333-second original cue, ISRC `USQ4E2005806`. Store/acquisition details and verified full decode are in [recording-provenance.json](recording-provenance.json). Local preparation authorization does not include public distribution approval.
- [lukepan881 MuseScore transcription](https://musescore.com/user/31852428/scores/10468993), supplied by Lance. Internal title: `3m20 Test Drive - How to Train Your Dragon`; composer John Powell; export software MuseScore 4.0.2. Purchase does not independently establish note-for-note fidelity or permission for public distribution.
- [Wise Music cue catalogue](https://www.wisemusicclassical.com/work/60241/How-to-Train-Your-Dragon-Test-Drive--John-Powell/) independently lists twelve horns, four trumpets, four tenor plus two bass trombones, two harps, and sopilka; it supplies rental information rather than a downloadable cue reference.
- [Omni's full orchestral score](https://omnimusicpublishing.com/product/john-powells-how-to-train-your-dragon-full-orchestral-score/) has a public Test Drive page 170 preview, now preserved in `reference/`. This corrects the earlier intake claim that no preview was available. No purchase or inquiry was made.
- A fresh normal MusicXML download from the existing MuseScore access was byte-identical to the pinned original; no updated export resolves the orchestration gaps.

The detailed initial source inventory remains in ignored `scratch/film-repertoire-readiness/intake-test-drive/`; subsequent reference acquisition notes are in `scratch/film-repertoire-readiness/test-drive-reference/`. This folder is isolated from the accepted shared player and existing library.
