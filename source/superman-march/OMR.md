# Offline conversion trial — 5 October 2026

The printed source is complete. The automated conversion **does not yet supply a
trustworthy complete editable score**. No recognized notes were added to Mosso.
This is a measured conversion problem, not a missing recording or missing PDF.

## Pinned local tools

- [Official Audiveris 5.11.0 macOS arm64 release](https://github.com/Audiveris/audiveris/releases/tag/5.11.0),
  downloaded into `scratch/superman-omr/tools/` and extracted there as
  `Audiveris.app`. The distribution includes Java 25.0.3 and requires no global
  Java installation.
- DMG SHA-256, checked against GitHub's release asset digest:
  `17491af8b6d40153b031dd1f0815e37213f0999ef23f10586af46706e59b2eb6`.
- [Official Tesseract 4.1.0 English legacy-compatible model](https://raw.githubusercontent.com/tesseract-ocr/tessdata/4.1.0/eng.traineddata)
  at `scratch/superman-omr/tessdata/eng.traineddata`.
  SHA-256 `daa0c97d651c19fba3b25e81317cd697e9908c8208090c94c3905381c23fc047`.
- No system application installation, global package installation, quarantine
  changes, or security-setting changes. The temporary read-only DMG mount was
  detached after copying the app. The app and OCR data stay in ignored scratch.
- Java is capped at two processors and 2 GB. A normal `-Djava.awt.headless=true`
  is required here: the first batch attempt without it aborted in macOS AWT
  application registration (exit 134). With it, part recognition completes.
- Audiveris logs warnings when the sandbox rejects its default user Library
  log directories. These are nonfatal. Its supported `TESSDATA_PREFIX`, Java
  temporary/cache properties, and `-output` keep effective work files local.

## Actual results

| Source | Pages | Result |
| --- | --- | --- |
| Horn I, complete printed part | 71–73 | Exported 88 measure elements, generated final number 95, versus 124 source bars. Only 3 of 7 mapped bars in the checked passage have exactly matching pitch/duration/rest sequences; source 41–42 could not be mapped reliably. |
| Flute I, complete printed part | 36–39 | Exported 104 measure elements, generated final number 108. Only 3 of 9 checked-bar sequences match exactly. No tuplets recognized; 12/8 never recognized. |
| Conductor page 13, default 300dpi | 13 | Rejected at SCALE: staff spacing 10 pixels below its reliable threshold. |
| Same conductor page, 600dpi | 13 | Rejected at LOAD: 28,064,000 pixels exceeds the default 20,000,000 limit. |
| Same conductor page, 450dpi | 13 | Passed size/scale, then failed at LINKS: `IndexOutOfBoundsException: Index 8 out of bounds for length 3`, in `MeasureStack.removeInter` via `ClefInter.remove`. |

The exported measure-element count alone is not a completeness check because
multi-measure rests can collapse notation. The decisive evidence is the
incorrect generated numbering, missing meters, failed source-note comparisons,
and absent notes/tuplet ratios in individually checked source bars. For example,
source Horn I bar 43 becomes generated 21; its printed triplet groups at 44–46 are
partly lost or converted to ordinary durations. Flute I bar 48 loses the 7:6
ratios and its final three eighth notes. Raw exports also call the horn “Voice”
and do not establish its transposition. These are not safe inputs to align or
publish as a complete orchestra.

`omr-audit.json` records exact candidate-versus-manual sequences. Successful
sequence comparisons do not certify the remaining articulations or identities.
Raw `.omr`, `.mxl`, and full logs are preserved in:

- `scratch/superman-omr/horn-headless/`
- `scratch/superman-omr/flute-trial/`
- `scratch/superman-omr/conductor-trial/`
- `scratch/superman-omr/conductor-600/`
- `scratch/superman-omr/conductor-450/`

## Reproduce a controlled trial

With those pinned local tool files present, use a new or empty scratch folder:

```sh
.venv/bin/python source/superman-march/run_omr_trial.py \
  --pages 71-73 --output scratch/superman-omr/horn-recheck

.venv/bin/python source/superman-march/run_omr_trial.py \
  --pages 13 --dpi 450 --output scratch/superman-omr/conductor-recheck
```

The wrapper reads the original 143-page PDF directly, checks source/tool hashes,
disables spurious lyric recognition, limits resource use, preserves logs, and
writes a run receipt. It refuses production or nonempty output directories.
It neither downloads tools nor silently escalates permissions.

## Path to the complete player

Broad unattended recognition would multiply these known errors across 33 parts.
The next conversion work needs interactive OMR correction or carefully checked
manual entry: source bar boundaries/multirests, local meters, tuplets, rests,
ties, accidentals, player identities, and transpositions. Piano/harp and
percussion still need their own source checks. Keep immutable raw recognition
separate from a corrected source file and record each correction against PDF
page/system/bar. Only then combine parts, implement the explicit local-meter
pulse relationship in the preparation layer, align the full recording, and
review the actual player. There is no full-score readiness claim or time estimate
based on these failed trial exports.
