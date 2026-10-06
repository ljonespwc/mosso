# Test Drive recording alignment review

Local diagnostic, 5 October 2026. This is score/acoustic evidence and automated correspondence, **not a claim that a human has listened through and approved every bar**.

## Exact cue and source range

The purchased FLAC is the original `Test Drive [3m20]` cue, ISRC `USQ4E2005806`, 155.853333 seconds. The acquired transcription has 71 written 4/4 bars, with no written repeats. All 36 source parts are entirely at rest in bar 1. Every voice is also at rest through the first two quarters of bar 2. Only the last quarter of bar 2 starts timpani, suspended cymbal, and bass drum; pitched orchestra starts at bar 3.

A full-cue pitch comparison finds a quarter-note duration near 0.54 seconds and a source offset near minus 3.28 seconds, corresponding to six unused silent quarters. The initial 111 BPM printed MIDI tempo corroborates that scale; it is not used as a substitute recording clock. The recording's first clear percussion onset is at 0.519 seconds and first pitched ensemble entrance near 1.08 seconds. Thus six empty source beats precede the recorded cue; no sounding score event is omitted.

The adapter derives a two-quarter pickup from original bar 2, then retains original bars 3–71. This is 70 performed measures and 278 quarter beats. Written bar labels remain 2–71. Every retained event's performed beat is exactly source beat minus six. The lead-in normalization excludes 38 first-bar rests, removes three pickup half rests, and shortens 35 full-bar rests from four quarters to two. The subsequent v5 printed-reference repairs account for all **7,811** original note records through **7,807** derived records: four incorrectly simultaneous auxiliaries become written trills with both source ordinals retained. No score time is removed by those repairs. The untouched MXL remains canonical.

## Anchors and evidence

`timing-corrections.json` is in performed quarter beats:

| Beat | Seconds | Evidence |
| --- | --- | --- |
| 0 | 0.00 | Recording origin; pickup begins with one quarter rest. |
| 1 | 0.52 | Source bar 2's percussion pickup. Independent 46 ms log-spectral flux peak at 0.519 s, low-frequency percussion activation rises. |
| 2 | 1.08 | Source bar 3's first pitched ensemble entrance. Coordinated onset near 1.068 s and the start of the D-centered orchestral passage. |
| 274 | 146.28 | Source bar 71's descending unison A3/A4 entry. Pitch activation changes to MIDI 57/69; independent flux peak 146.298 s. Subsequent G-sharp/F-sharp/E steps align near 146.557/146.786/147.041 s. |
| 276 | 147.32 | Source bar 71's final bass-drum attack after the descending pitches; flux peak 147.315 s. |

No MIDI playback or synthetic audio is used. Audio features are derived from the actual FLAC; the feature cache is keyed by its SHA256.

The initial unanchored attempt incorrectly mapped 284 source beats into 72.38 seconds. That failed draft is preserved under `scratch/test-drive-preview-v1/`; it is not the listening preview. It demonstrated that the empty count-in and dense repeating orchestration could mislead the automatic opening search. The explicit source-range normalization and recording landmarks resolve that false match.

The second pass mapped 278 performed beats to 148.28 seconds, leaving the complete natural recording decay to 155.85 seconds. Mean bar pitch correspondence was 0.529; values are diagnostic, not confidence probabilities. Five large coordinated attacks matched the independent onset detector with median absolute difference 22.9 ms and 90th percentile 55.3 ms. None are isolated enough to claim independent instrumental timing verification. The weakest interior source bar is 30, around 59.42–61.52 seconds, and remains a useful listening checkpoint.

## Full-cue fine-grid audit (v6)

Reproduce without modifying the map:

```sh
.venv/bin/python source/test-drive/audit_timing.py \
  --prepared scratch/test-drive-preview-v6/prepared \
  --output scratch/test-drive-finish-analysis/v6-audit
```

All 70 performed bars are compared at an eighth of a quarter-note resolution,
so dense sixteenths are not hidden by a coarse sampling grid. For each bar the
report keeps all 25 similarity values for offsets from −120 to +120 ms.
It never turns the best offset into an automatic correction.

Source bar 30's best whole-bar offset is only **+20 ms**, improving the pitch
similarity by **0.00267**. Source bars 48–55 have best offsets of **0, +40, +30,
+20, −20, +10, 0, −10 ms**; the largest improvement is **0.00967**. These small,
often flat gains do not support forcing new timing anchors or a bar-level jump.

A supplemental independent spectral-flux check uses attacks in at least 12 of
the actual 36 source parts. It finds 167 heuristic matches with median absolute
difference **30.2 ms**, 90th percentile **89.84 ms**. Six temporally isolated
matches have median **32.8 ms**, 90th percentile **74.45 ms**. “Isolated” here
means separated from other candidate attacks, not an isolated instrument or
human-confirmed ground truth. Source-events, alignment, and audio hashes are
stored with the result. The score still ends at 148.28 seconds and the complete
recording continues to 155.85 seconds. Existing five recording anchors remain.

## Remaining checks

Listen through the whole cue, especially source bars 30 and 48–55, the dense wind/brass passages, and final percussion release. Unresolved player assignments, omitted instruments, and remaining ornament ambiguities are source questions, not timing fixes. The verified Violin II and two wind repairs are documented in `reference/README.md`. Source slur endpoints and an unclosed glissando still produce engraver warnings; no unsupported repair is made.
