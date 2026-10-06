# E.T. local timing review

**Local timing correction, 6 October:** `scratch/et-timing-v12/` corrects the bar-78 rallentando and the complete 79–89 closing sequence. The broad coda now starts at 207.16 s, bar 85 at 214.24 s, the six-stroke timpani figure at 221.78 s, and the final accent at 231.04 s. Timing through beat 446 is exactly preserved. See [correction evidence, release timing, and scope](../../docs/film-timing-investigation.md) and `timing-correction-evidence.json`. The nearby-peak statistics below did not establish correct phrase identity. Listening review of the corrected player remains distinct from acoustic/technical checks.

## Historical independent-player preview before correction

The current preview is `scratch/et-local-v11/`: 89 bars, 510 quarter-note beats, and the complete 238-second Berlin recording. Corrected player assignments and the ten piccolo pitches are included. No additional timing anchors were invented to improve audit metrics.

The strict common onset audit now finds **four candidates, three isolated**. Isolated median absolute residual: **26.1ms**; p90: **71.7ms**. The fourth candidate is in dense music and has a 101ms residual. These are heuristic matches within 120ms, not per-note ground truth.

`audit_timing.py` adds **21 distributed landmark checks** against the actual FLAC, retaining all peaks within 250ms and the nearest neighboring score attack. Seventeen landmarks have an acoustic candidate; median nearest-peak absolute residual is **39.9ms**, p90 **109.2ms**. Seventeen of the 21 checks are marked ambiguous because there are several acoustic candidates or tightly spaced score attacks. The opening and bars 73, 75, and 77 have no qualifying transient; soft/legato playing can produce this without a timing error. Nearest-peak selection is biased by proximity and cannot establish complete synchronization.

| Bar | Predicted first attack | Nearest peak residual | Listening priority |
| --- | --- | --- | --- |
| 9 | 14.30s | -7.5ms | First broad theme arrival |
| 25 | 51.22s | -41.3ms | Texture change |
| 34 | 72.82s | -40.4ms | Main-theme return |
| 55 | 125.12s | +105.4ms | Dense return with several candidates |
| 63 | 145.34s | +54.6ms | Fast winds and trumpet II |
| 69 | 162.64s | +15.3ms | Slower section; weakest pitch-match region |
| 73 | 177.54s | No qualifying peak | Soft horn entry |
| 79 | 195.86s | -114.9ms | Fast tempo change; review before adding an anchor |
| 83 | 204.08s | -128.5ms | Broad horn ending; review before adding an anchor |
| 87 | 214.24s | +3.1ms | Late ensemble chord |
| 89 | 229.56s | -1.7ms | Multiple final-attack transients |

The retained beat-504 anchor is 229.558s, resolved to 229.56s on the 20ms alignment grid. The nearest peak remains at 229.558s; the strict audit selects a stronger later transient at 229.643s. Neither is claimed as listener-labelled ground truth. The final score boundary is about 231.98s, with the full recording continuing naturally to 238s.

Full listening acceptance remains open, particularly the opening, bars 55, 69-79, 83, and the held ending. Free string tremolos and harp ad-lib glissandi in 69-72 also limit direct pitch/transient comparison; their exact attacks have not been fabricated. Current evidence is in `prepared/assets/alignment-report.json`, `onset-checks.json`, and `landmark-onsets.json` inside the preview. The acoustic reports record the exact recording and timed-event hashes.

## Historical source-staff diagnostic (v4)

The following records the earlier diagnostic before the independent-player corrections; its sparse sample and combined-staff comments are historical, not the current roster.

The first automatic pass aligns all 510 quarter-note beats to the complete 238-second Berlin Concert recording. It finds bar 9 at 14.30s, bar 34 at 72.82s, and the closing bar-89 attack at 229.52s. These are candidate locations, not a claim of listener-verified synchronization.

The independent short-window spectral-flux check identifies the isolated final ensemble attack at **229.558s**, 38ms after the automatic map. `timing-corrections.json` anchors score beat **504** to that acoustic peak. This is a recording-derived correction; the current aligner resolves it to its 20ms grid. The recording's natural final resonance continues afterward, with no truncation or artificial fade.

Only two attacks satisfy the existing audit's strict requirement that at least 75% of encoded source parts enter together. One is isolated; the other is in dense music. This small sample is useful evidence for the final attack, not broad proof of synchronization.

Priority listening passages remain the quiet opening, first main-theme arrival at bar 9, the contrasting section at 25, later returns at 34 and 55, the slower section at 69, the quick change at 79, and the broadened ending from 83 through 89. Harp/keyboard material and combined wind/brass staves also require source comparison independently of timing.

Raw first-pass evidence is in ignored `scratch/et-diagnostic-v1/prepared/assets/alignment-report.json`, `onset-checks.json`, and `scratch/et-onset-spots.json`. No exact attack times are invented for harp glissandi, unmeasured rolls, or grace ornaments.

The final candidate map places beat 504 at 229.56s on its 20ms grid. Rerunning the heuristic moves its search window far enough to include a stronger later transient at 229.643s; it therefore reports an 83ms isolated offset (two-match median 92ms). This is not an improvement in the audit metric and does not establish a new ground-truth onset. The retained 229.558s anchor represents the earlier acoustic peak; compare the final chord by ear during local review before accepting either candidate.
