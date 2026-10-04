# Vivaldi: Summer, III. Presto

Checkpoint note, 3 October 2026: Lance authorized a local commit of these complete source inputs, recipes, and player support. Earlier preparation-only scope statements below describe the original build stage. The homepage now links to the separate local player; generated preview outputs remain ignored. Musical review and reuse limitations remain as documented. No deployment is included.

Complete third movement of *The Four Seasons: Summer*, RV 315: 130 bars in 3/4, five separate string parts, and the complete 158.96-second human performance. This is a separate listening preview, not yet a promoted library entry.

## Inputs and credits

- `summer-3.mxl` is the unchanged bach2practice MusicXML from [MuseScore](https://musescore.com/bach2practice/scores/5573287), obtained through [PDMX](https://zenodo.org/records/15571083). Its dataset metadata specifies CC0 1.0 and no license-conflict flag. `provenance.json` records the exact dataset member and SHA-256.
- `harrison-summer-3.oga` is John Harrison with the Wichita State University Chamber Players, conducted by Robert Turizziani, recorded at Wiedemann Recital Hall on 6 February 2000. [Harrison's source page](https://johnharrison.cc/the-four-seasons/) specifies CC BY-SA 4.0; the original file is from [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Vivaldi_-_Four_Seasons_2_Summer_mvt_3_Presto_-_John_Harrison_violin.oga). The browser receives a full-length AAC transcode, including the original beginning and room decay.
- `reference/summer-lys.zip` preserves the independent [Mutopia edition](https://www.mutopiaproject.org/cgibin/piece-info.cgi?id=336), Mutopia-2010/02/08-336, CC BY-SA 3.0. Its notation and printed score were used to check the repairs below. The corrected viewing score credits that edition and carries CC BY-SA 3.0.
- `portraits/` reuses the existing Mosso string portraits. No new artwork or synthesized audio was generated.
- `about.html` supplies the listening guide, Vivaldi background, and complete recording/score credits in the existing information panel.

The score has solo violin, orchestral Violin I, Violin II, viola, and cello. The source has no independent keyboard part; no keyboard realization is invented. Instrument effects use the existing musical rules.

## Checked edition repairs

The original MusicXML contains transcription errors. `notation-corrections.json` explicitly lists the changes, and `adapter_vivaldi.py` applies them only to a derived copy:

1. Ten pitches corrected against the reference: solo violin in bars 44, 48, 49, 52, and 112; orchestral Violin I in bar 85.
2. Nine held notes in bars 51–54 and 74–78 restored to a second voice of the **solo violin**. The transcription incorrectly assigned them to orchestral Violin I. That orchestral part rests in those bars. Solo double-stops stay within one instrument row.
3. Continuous ties restored for the solo violin's D in bars 51–54 and the cello's D in bars 97–101. These remain sustained notes rather than new attacks at each barline.

Every pitched event retains its original part, written bar, and note ordinal, including notes moved between parts. Original note order and source bytes remain intact. There are 5,172 pitched note records and 251 rests in the corrected import; seven tied continuations leave 5,165 attacks. No grace notes, measured tremolos, repeats, or free-ornament attacks are added.

`app/tools/test_vivaldi.py` checks full coverage, all original pitched-event addresses, the exact pitch-change list, solo/orchestra allocation, tie continuity, and the original source hash. The shared MusicXML importer adds support for retaining an adapter-supplied original part address. The artwork exporter outlines the opening metronome glyph using Verovio's bundled font paths, so Cairo renders it correctly without installing a music font; its numeric tempo remains unchanged.

## Timing and review limits

The standard harmonic alignment covers the entire recording. `timing-corrections.json` constrains the opening attack (1.18 s), the return after the bar-5 fermata rest (7.16 s), the last chord (152.86 s), and its release (154.64 s). These are estimates from acoustic onset, RMS, and pitch-feature inspection, not performer-labelled ground truth. The remaining recording tail is preserved.

Fast repeated notes dominate this movement. The independent onset audit has no isolated-attack candidates, so a good dense-passage result does **not** prove the timing of every note or individual player. Listening acceptance remains necessary, especially around the opening rest, exposed solo passages, and ending. Keep any later listening corrections in the anchor file and rebuild; do not special-case animation bars.

## Rebuild and run

From the repository root, choose a new output directory:

```sh
OPENBLAS_NUM_THREADS=1 DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib \
  .venv/bin/python app/tools/prepare_piece.py \
  source/vivaldi-summer/recipe.json \
  --output scratch/vivaldi-preview-v7 --cache scratch/vivaldi-cache --port 8056

python3 scratch/vivaldi-preview-v7/player/serve.py --port 8056 --no-open
```

Open <http://127.0.0.1:8056/>. The generated `review.md` and `review.json` contain stage results, input hashes, weak-match passages, and audit details. A successful preparation is ready for review, not automatically accepted.

The accepted app assets, other prepared performances, and homepage are separate from this output. No commit, deployment, or homepage listing is part of this preview.

## Complete first and second movements

The new full Summer I and II preparations are documented in [REMAINING-MOVEMENTS.md](REMAINING-MOVEMENTS.md). They are local review builds; this existing finale source and player remain separate.
