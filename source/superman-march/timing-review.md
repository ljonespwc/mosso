# Superman full-recording timing review

**Local timing correction, 6 October:** The opening transition is corrected in `scratch/superman-timing-v5/`. Bar 8 is now at 22.62 s; internal bar-7 attacks and bars 9–11 also follow the recording. The map outside common beats 24–44 is exactly preserved. See [the correction evidence and scope](../../docs/film-timing-investigation.md) and `timing-correction-evidence.json`. The older bounded checks below did not establish acceptance of this transition. Listening review of the corrected player remains distinct from the acoustic/technical checks.

## Historical integration: v4 with six reviewed anchors

The current bounded check is against `scratch/superman-local-v4/prepared/assets`. Root applied all six reviewed anchors in `timing-corrections.json`: `(0, 1.62)`, `(1, 2.42)`, `(2, 3.10)`, `(484, 280.98)`, `(486, 282.12)`, and `(492, 286.02)`.

**The first-bar residual described below is now resolved. No further anchor changes are justified by this bounded landmark comparison. Full listening and browser acceptance remain separate.**

| First-bar beat | Current v4 time | Previously inspected acoustic peak | Peak minus map |
| ---: | ---: | ---: | ---: |
| 0 | 1.6200 s | 1.6313 s | +11.3 ms |
| 1 | 2.4200 s | 2.4345 s | +14.5 ms |
| 1 + 1/3 | 2.6333 s | 2.6540 s | +20.7 ms |
| 1 + 2/3 | 2.8600 s | 2.8585 s | −1.5 ms |
| 2 | 3.1000 s | 3.1029 s | +2.9 ms |

The bar-2 boundary moved only 20 ms, from 4.40 to 4.42 s. The established main-theme, bars 41–49, bar-76, and ending landmarks below are unchanged from v3. Regeneration made 82 other half-pulse adjustments from beat 4 onward, at most 60 ms; this is not a uniform offset or a return of the earlier closing drift. All 993 anchors remain strictly increasing.

The final accent remains at **286.02 s**, its short note ends at 286.2733 s, and the notated rest-tail boundary remains 288.92 s. The preserved audio is still 294.000 seconds. All 27 events in printed 123 remain tied continuations with a fermata, `attack: false`, and `repetition_count: 1`; no invented repeated string attacks have returned. The v3 and v4 score-event hashes are identical.

Current onset diagnostic: 192 matched candidates, no unmatched candidates, median absolute difference 33.55 ms, and 90th percentile 89.02 ms. The 112 isolated matches have median 23.4 ms and 90th percentile 66.14 ms. These heuristic numbers do not replace the source/acoustic landmark review.

Current hashes:

- `alignment.json`: `8229e3ba6569abe92b3a3f11ed941aebd25913adba179e14fc87ec69125c1742`
- `score-events.json`: `848aa6156a8122a77f588ae285916d9f4f0d7c991536ecbb24532a3128eda255`
- `timed-notes.json`: `52023e30bacf353b7eae524ad2d3b4b4d5f1474064336161959a138a95565dfe`

Read-only assertions and the exact comparison are saved in `scratch/superman-timing-review/v4-comparison.json`. The v3 comparison and original v1 audit below explain the corrections; they are historical states.

## Source-corrected v3 comparison

Rechecked `scratch/superman-local-v3/prepared/assets` after the four reviewed anchors were applied. This is a bounded comparison to the established acoustic evidence, not a new full audit.

**The major opening boundary and final-attack errors are fixed. The checked interior landmarks are unchanged. A smaller first-bar timing error remains and has been reported for correction.**

| Landmark | v1 | Current v3 | Result |
| --- | ---: | ---: | --- |
| Opening, beat 0 | 1.380 s | 1.620 s | Corrected to first brass onset. |
| Bar 19, beat 72 | 47.260 s | 47.260 s | Unchanged. |
| Bar 41, beat 160 | 96.760 s | 96.760 s | Unchanged. |
| Bars 45 / 47 / 48 / 49 | 105.960 / 110.560 / 112.840 / 115.100 s | Same | Previously corroborated interior attacks retained. |
| Bar 50, beat 196 | 117.400 s | 117.400 s | Complete bar-49 passage retained. |
| Bar 76, beat 300 | 176.340 s | 176.340 s | Unchanged. |
| Bar 122, beat 484 | 282.280 s | 280.980 s | Corrected to start of printed repeated-note pattern. |
| Bar 122 sustain, beat 486 | 283.720 s | 282.120 s | Corrected to observed sustained-chord attack. |
| Bar 124 final accent, beat 492 | 288.040 s | 286.020 s | Corrected to final acoustic transient at 286.0299 s. |
| Final short note ends, beat 492 + 1/3 | 288.280 s | 286.2733 s | Short written final note retained, followed by written rests and recording decay. |
| Score rest-tail boundary, beat 496 | 290.920 s | 288.920 s | Not treated as another audible attack or forced to the 294-second recording boundary. |

All 993 current map anchors increase strictly. The corrected source has 24,764 timed events. Every one of the 27 sounding/tied events in printed 123 has `tie_stop: true`, `attack: false`, `fermata: true`, and `repetition_count: 1`. The string parts (including both viola divisi identities) now have a single sustained continuation at that bar. The second half of 122 has the actual two-pulse note tied into it, without invented repeated attacks. Snare's tie legitimately continues into its final short roll endpoint.

The current broad onset check reports 192 matched attacks and **no unmatched candidates**. Median absolute difference is 33.25 ms; 90th percentile is 89.03 ms. The 112 isolated matches have median 23.85 ms and 90th percentile 59.04 ms. The corrected source changes the candidate population; these statistics are not a like-for-like quality score against v1.

### First-bar recommendation from v3, resolved in v4

Setting beat 0 fixed the first attack but did not sufficiently delay the rest of its brass figure. The established acoustic peaks and sounding-pitch change show this local mismatch:

| Beat in first bar | Current v3 | Acoustic peak | Difference |
| ---: | ---: | ---: | ---: |
| 1 | 2.3000 s | 2.4345 s | +134.5 ms |
| 1 + 1/3 | 2.5267 s | 2.6540 s | +127.3 ms |
| 1 + 2/3 | 2.7467 s | 2.8585 s | +111.8 ms |
| 2 | 2.9600 s | 3.1029 s | +142.9 ms |

The distinct C4 pitch between the G4 notes is also absent at the current 2.5267-second event time and rises later in the acoustic features; this is stronger evidence than matching an arbitrary peak in a held note. Recommend additional anchors **beat 1 at approximately 2.42 s and beat 2 at approximately 3.10 s**, while retaining beat 0 at 1.62 s. The three subdivisions then fall close to the observed attack sequence. Recheck the bar-2 boundary (currently 4.40 s) and retain the established interior landmarks after regeneration. No additional anchors were applied during this read-only review.

Current hashes:

- `alignment.json`: `89cdccbf20810f7d68fe2ab16976bab2d4be20da4cf3c14c0789fc4875e768a3`
- `score-events.json`: `848aa6156a8122a77f588ae285916d9f4f0d7c991536ecbb24532a3128eda255`
- `timed-notes.json`: `35893e6e2da3bdd04c8d9995ec383fd9383b721fd4b669b6bd447f630e643289`

The original evidence below is retained as the **v1 audit history**; its uncorrected timestamps and pending-source notes should not be read as current v3 state.

## Initial v1 finding

The first complete automatic map is useful through the main body, but **its opening and closing attacks need reviewed anchors**. The final displayed chord currently occurs about two seconds into the recording's decay. Aggregate nearest-onset statistics do not establish acceptance.

This review checks `scratch/superman-local-v1/prepared/assets` against the preserved 294.000-second DG FLAC. It is source/acoustic inspection, not a claim of complete human listening acceptance. No canonical anchors were edited by this review.

## Evidence and method

- Recording SHA-256: `56f58ce4f0c2840397db965aab3b0eae345d9527e1bd6514aa407ad26ddf3f50`.
- The v1 map has 993 half-pulse anchors from beat 0 at 1.38 s to beat 496 at 290.92 s. All times increase strictly. There are 24,916 timed events, including grace events and expanded repetitions.
- `scratch/superman-timing-review/audit.json` records the exact alignment and event hashes, all 124 per-bar pitch-fit curves, and candidate acoustic attacks.
- The sensitivity check samples score pitch occupancy every 1/24 common pulse, trying whole-bar offsets from −300 to +300 ms in 10 ms steps. It uses the aligner's harmonic features, so it is **not independent validation of that model**.
- Separately, the original FLAC was decoded to calculate log-spectral flux with approximately 5 ms hops, plus a 50 ms RMS envelope. Printed rhythms, not simply the nearest/largest peak, determine the useful correspondences below.
- The supplied broad onset check matched 188 attacks: median absolute difference 33.2 ms, 90th percentile 82.77 ms. Its 121 nominally isolated matches have median 25.8 ms and 90th percentile 75.7 ms. Four attacks were unmatched, including beats 484, 485, 485.5, and the final beat 492. The threshold also excludes the small opening brass group. These omissions matter.

Reproduce the additional measurements from the repository root:

```sh
.venv/bin/python scratch/superman-timing-review/audit.py
```

The script only writes to `scratch/superman-timing-review/`. It produces the detailed JSON, acoustic cache, five diagnostic plots, and `flux-rms.npz`.

## Landmarks

| Printed position | Current map | Acoustic/source evidence | Decision |
| --- | ---: | --- | --- |
| Bar 1, beat 0 | 1.380 s | First abrupt brass onset is in approximately 1.61–1.64 s; flux peak 1.6313 s. The preceding low-level sound is not the brass attack. | Recommend opening anchor 1.62 s. |
| Bar 19, beat 72 | 47.260 s | Main-theme entry has a nearby peak at 47.2825 s. The following melody attack at beat 73 maps 47.780 s versus 47.7615 s. | Retain. |
| Bar 41, beat 160 | 96.760 s | Nearby flux candidate 96.8599 s, but a softer/change-of-texture passage with several nearby peaks. Whole-bar pitch maximum is +50 ms with only 0.00529 gain. | Retain pending listening; no supported 140 ms shift to the old pilot time. |
| Bar 42, beat 164 | 99.140 s | Acoustic peak 99.1397 s. | Retain. |
| Bar 45, beat 176 | 105.960 s | Acoustic peak 105.9741 s. | Retain. |
| Bar 47, beat 184 | 110.560 s | Acoustic peak 110.5637 s. | Retain. |
| Bar 48, beat 188 | 112.840 s | Acoustic peak 112.8435 s. | Retain. |
| Bar 49, beat 192 | 115.100 s | Acoustic peak 115.1084 s. | Retain. |
| Bar 50, beat 196 | 117.400 s | Acoustic peak 117.3732 s supports the end of the complete bar-49 passage. | Retain; do not use the old bounded pilot's 116.4 s endpoint as a full-bar boundary. |
| Bar 76, beat 300 | 176.340 s | Downbeat candidate 176.3941 s; beat 302 candidate 177.5016 s versus 177.460 s; beat 303 candidate 178.0454 s versus 178.040 s. Whole-bar pitch maximum +30 ms, gain 0.00263. | Retain. The low whole-bar pitch score alone does not establish a timing error. |
| Bar 122, beat 484 | 282.280 s | The printed repeated-note pattern aligns to the acoustic sequence beginning 280.9814 s, below. | Recommend 280.98 s. |
| Bar 122, beat 486 | 283.720 s | Strong attack at 282.1188 s starts the sustained, diminishing chord/roll. Print ties it through bar 123's long fermata. | Recommend 282.12 s. |
| Bar 124, beat 492 | 288.040 s | Final sharp transient 286.0299 s, followed by decay. The current visual attack occurs at about −46 dBFS RMS, two seconds after the actual accent. | Recommend 286.02 s. |

The middle-passage bar offsets, for bars 41–49, were +50, +20, +50, +50, +10, −10, −10, +10, and +30 ms. Most pitch-fit gains were tiny. A blanket delay would worsen already close landmarks. Leave them alone while fixing the specific boundary failures.

## Closing rhythm and fermata

The printed conductor score, PDF page 31, explicitly identifies bars 119–124. Bar 122 begins with two copies of dotted eighth + sixteenth + eighth, then a dotted half tied into bar 123's dotted whole with a **lunga fermata**. In common-pulse coordinates the duration pattern is `0.5, 1/6, 1/3, 0.5, 1/6, 1/3, 2`, followed by the tied bar 123. Bar 124 is an accented short eighth followed by rests.

The closing attack sequence provides stronger evidence than a whole-bar pitch maximum because almost all these notes repeat the same pitch:

| Common beat | Acoustic peak (seconds) |
| ---: | ---: |
| 484 | 280.9814 |
| 484.5 | 281.2558 |
| 484 + 2/3 | 281.3655 |
| 485 | 281.5601 |
| 485.5 | 281.8544 |
| 485 + 2/3 | 281.9741 |
| 486, sustained chord begins | 282.1188 |
| 492, final accent | 286.0299 |

These peaks follow the printed pattern, then give way to the diminuendo and crescendo into the last accent. They support the recommended anchors rounded to the aligner's 20 ms grid. Do not infer an exact timestamp for the bar-123 boundary inside the continuous tied sound: there is no new attack there.

Two source issues found while checking this passage were reported to the conversion lead:

1. The v1 events contain no `fermata` flags, although the long fermata at printed 123 is explicit. Restoring it affects the alignment tool's duration flexibility; it is not timing-neutral metadata.
2. V1 expands the plain sustained string notes in the second half of 122 and throughout 123 into repeated attacks. The conductor print shows sustained tied notation without tremolo strokes. The lead is correcting the inherited shorthand before the final timing pass. The erroneous attacks must not be used as timing evidence.

Reference crops and diagnostic plots are in the scratch review directory: `printed-ending.png`, `ending-strings-crop.png`, `opening.png`, `main-theme.png`, `checked-passage.png`, `section-76.png`, and `ending.png`.

## End of sound versus end of score

The final transient is around 286.03 s. RMS falls from approximately −8.6 dBFS at that attack to −26.1 dBFS at 287 s, −46.2 dBFS at 288.04 s, −67.0 dBFS at 289.5 s, and −91.1 dBFS at the old 290.92 s score endpoint. Preserve the full 294-second master and its decay.

Beat 496 is a notated rest-tail boundary, not another audible attack. Neither the 294-second file boundary nor a chosen reverb threshold determines its exact musical timestamp. Do not force it to the recording's endpoint merely to fill the player. Constrain the actual last attack, preserve the written rests and full audio, and review the resulting final note release and score motion locally.

## Recommended integration

Restore the source fermata and sustained-string semantics first, then rerun alignment with the four proposed anchors: `(0, 1.62)`, `(484, 280.98)`, `(486, 282.12)`, `(492, 286.02)`. These are evidence-backed recommendations, not yet-applied canonical timing.

Recheck the regenerated map at the listed interior landmarks and the first/last attacks. Keep the source-provenance review, complete listening review, and browser visual review distinct. This report does not certify the full transcription or an accepted performance alignment.
