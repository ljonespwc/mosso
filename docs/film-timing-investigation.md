# Superman opening and E.T. ending: timing investigation

## Local correction, 6 October 2026

Lance authorized correction after this investigation. The revised maps are in `scratch/superman-timing-v5/` and `scratch/et-timing-v12/`; the existing source recipes reproduce them using their updated `timing-corrections.json` files. Lance subsequently authorized commit, push, and production deployment on 6 October, with listening feedback to follow on the live site. The release scope is these two corrections only; provider and public-route verification must establish deployment separately.

- **Superman:** corrected the internal bar-7 brass attacks and bars 8–11. Bar 8 now begins at **22.62 seconds**. Timing through common beat 24 and from beat 44 onward is exactly preserved.
- **E.T.:** corrected bar 78's rallentando, every attack in the fast brass phrase at 79–82, the broad coda, timpani strokes, held roll, and final accent/release. Bar 83 now begins at **207.16 seconds**, bar 85 at **214.24**, bar 87 at **221.78**, and the bar-88 timpani roll at **226.44**. Timing through beat 446 is exactly preserved. Earlier potential timing concerns, including bar 73, have not been silently changed or certified by this repair.
- Further raw-FLAC narrow-band inspection refined E.T.'s first sustained A5 entry to **210.82 seconds** and the following horn D4 to **211.96**. These supersede the broader preliminary bar-84 estimate below.
- E.T.'s final coordinated bass/brass attack is now **231.04 seconds**, following the held crescendo and a brief energy trough. The old 229.558-second constraint lay within that crescendo. The short final pitched note ends at **231.58**; the cymbal's longer written duration and full 238-second recording remain. The score's rest-tail boundary at **234.28** is a continuation of the closing pulse, not an additional audible attack or a forced recording endpoint.

The constraints explicitly distinguish newly corrected passage points from preserved baseline timing in each source folder's `timing-correction-evidence.json`. The large set of unchanged half-beat points prevents the aligner from silently retiming unrelated music: **954 preservation constraints for Superman and 893 for E.T.** These are copied baseline values, not hundreds of newly verified acoustic landmarks.

Map checks confirm strictly increasing times, byte-identical source events and original engraving, and identical timing outside the stated windows. All **24,764 Superman and 9,556 E.T. viewing events** retain their pitches, written durations, identities, voices, and attack/tie semantics. E.T.'s **32 tied continuations** in bar 88 remain non-attacks. Only 39 Superman and 128 E.T. half-beat grid points changed.

An ordered-sequence check against raw-recording attacks not themselves supplied as constraints checks 17 Superman subdivisions/ostinato attacks and eight E.T. coda triplets. Maximum absolute differences are approximately **43 ms** and **57 ms**, respectively. Nearby constraints share the same passage evidence; this is a bounded musical-pattern check, not an independent full-performance accuracy score or a claim of human listening acceptance. Analysis and validation are in `scratch/film-timing-fix/`.

Local in-app browser verification passed on port 8057: Superman played from 18 seconds through the repaired transition to bar 12, including backward seek and Trumpet I focus/restoration. E.T. played continuously from 192 seconds to its natural 238-second Replay state; observed positions included bar 83 at 207.50 seconds and bar 86 at 217.84 seconds. Seeking backward from the ending to 214.40 seconds correctly returned to bar 85 and resumed playback. Timpani focus/restoration worked; both pages reported no browser warnings or errors. These are observed playback/UI checks, not human listening acceptance. All relevant alignment, interpretation, pattern, runtime, dynamics, and visual-effect checks passed. Only the two timing manifests and eleven retimed score tiles changed in the app; audio, note artwork, portraits, HTML, and shared player code stayed unchanged.

The investigation below records the **pre-correction state**, including earlier uncertainty that was subsequently resolved above.

## Status and scope

Lance reported visible/audible drift after the film-player release and asked for an investigation. **Both passages have substantial errors in their prepared timing maps. They are not musically accepted.** Previous technical, UI, and sparse onset checks did not establish complete synchronization.

Baseline: release `72f206791599f6e5a235c3f39261043bed3bcc62`. This investigation changes no audio, notation, timing anchors, player assets, or production state. Measurements below are approximate acoustic/source correspondences for review, **not approved replacement anchors or a claim of complete listening verification**.

## Superman: drift develops within bar 7, then unwinds through the march

The preserved conductor PDF, page 3, marks bar 7 **Molto Accel.** Page 4 starts bar 8 in 12/8, **A la Marcia**, dotted quarter = 120. The performance's expressive timing must be measured; the printed metronome values alone do not describe its actual transitions.

The start of bar 7 is close. Its later brass notes are scheduled increasingly early. In particular, the distinct A-flat5 before the G5 resolution appears acoustically around 21.55 seconds, while its current event is at 20.64 seconds. The next two G5 attacks, followed by the full low-instrument ostinato pattern, identify the march entry around 22.62 seconds. The current map puts it at 21.22 seconds.

| Printed position | Current map | Acoustic/source correspondence | Visuals approximately early by |
| --- | ---: | ---: | ---: |
| Bar 7 start, common beat 24 | 18.46 s | 18.46–18.51 s | Near agreement |
| Bar 7, common beat 27, A-flat5 | 20.64 s | 21.52–21.59 s | 0.9 s |
| Bar 8, march begins | 21.22 s | 22.59–22.65 s | 1.4 s |
| Bar 9 | 23.84 s | 24.82–24.89 s | 1.0 s |
| Bar 10 | 26.36 s | 27.06–27.13 s | 0.7 s |
| Bar 11 | 28.92 s | 29.27–29.34 s | 0.4 s |
| Bar 12 | 31.52 s | 31.51–31.57 s | Near agreement |

The low ostinato provides stronger evidence than its constant C pitch alone. For example, the last five attacks of bar 10 have mid-band flux peaks around 28.410, 28.580, 28.770, 28.944, and 29.114 seconds, followed by the next downbeat around 29.303 seconds. They follow the printed triplet pattern. The subsequent pitch addition and boundary at bar 12 corroborate the bar count. These correspondences are not a search for arbitrary peaks within a few milliseconds of the old map.

This is a local deformation of the beat map, not a uniform playback delay. Moving the whole piece later would damage already-close opening notes and later passages. Correct the internal bar-7 attacks and march boundaries together, then verify continuity through bars 12–19.

## E.T.: the broadened coda is compressed, then time accumulates in the hold

The printed reference shows **Quickly**, quarter = 112, at bar 79; **Rit.** at 82; and **Largamente**, half = 66, at 83. The final page contains the repeated broad horn phrase, a six-stroke timpani figure at 87, the tied ensemble/held timpani roll at 88, and the final accent at 89.

The current map runs through the broad phrase much too quickly. Its bar-87 event at 214.24 seconds actually coincides with evidence for **bar 85**, two bars earlier in the music.

| Printed position | Current map | Acoustic/source correspondence | Visuals approximately early by |
| --- | ---: | ---: | ---: |
| Bar 83, broad coda begins | 204.08 s | 207.10–207.22 s | 3.1 s |
| Bar 84 | 206.24 s | 210.48–210.68 s | 4.3 s |
| Bar 85, distinctive B5 trumpet chord | 208.64 s | 214.15–214.28 s | 5.6 s |
| Bar 86 | 211.22 s | 217.65–217.83 s | 6.5 s |
| Bar 87, six-stroke timpani figure begins | 214.24 s | 221.75–221.85 s | 7.6 s |
| Bar 88, timpani roll under tied ensemble | 217.02 s | Approximately 226.4–226.6 s | Approximately 9.4 s |

These identities are supported by the full **G5 → A5 → B5 → A5** trumpet progression, the accompanying horn F-sharp/D figures, and the later six-stroke timpani rhythm. In particular, B5 strongly dominates the three trumpet-pitch features during 214.5–217.5 seconds; A5 dominates both neighboring sustained regions. The six timpani flux peaks occur around 221.796, 222.380, 222.978, 223.662, 224.370, and 225.203 seconds. Their progressively widening spacing supports the performed slowdown. A convenient transient at 214.24 seconds does not make it the correct bar-87 attack.

The current bar-88 interval lasts **12.54 seconds**, from 217.02 to the retained final anchor at 229.56. It absorbs much of the earlier mismatch. A plausible final timestamp cannot validate the path leading into it.

**The final accent and release still require separate confirmation.** The old 229.558-second anchor was selected near the prior prediction. There is also strong late acoustic activity around 231 seconds; that must not automatically be relabelled as the final attack merely because it is larger. Distinguish the attack, continued sound/roll, cutoff, and decay against the score and recording before retaining or changing that anchor. No exact ensemble reattack should be invented at bar 88: most parts are tied, while timpani changes to its roll.

Bars 79–82 also need sequential review. Repeated trumpet figures make isolated bar matching ambiguous, so this investigation does not assign new exact boundaries there. The useful repair scope is bars 73–89, covering the lead-in, fast section, slowing transition, broad coda, and ending together.

## Why the old checks missed this

The implementation in `app/tools/align_score.py` confirms these limitations:

- It compares **pitch occupancy**, not a complete attack pattern. Repeated notes of the same pitch can have the same feature representation despite incorrect rhythm.
- Its duration penalty favors one average tempo between reviewed anchors. Printed tempo changes and accelerando/ritardando directions are not inputs to this cost. Superman has no reviewed constraint between beat 2 and beat 484; E.T. has only its final beat-504 constraint.
- Fermata-tagged intervals have much greater duration freedom. This can accommodate the ending boundary while earlier phrases remain compressed.
- The earlier audits chose peaks close to the existing map: E.T.'s landmark search was limited to ±250 ms. Such a search cannot discover a multi-second phrase displacement, and densely spaced notes offer many misleading nearby peaks.
- Some earlier sensitivity checks reused the aligner's own acoustic features. Agreement with the same model is not independent musical verification.

The investigation's initial wide per-bar pitch search was also unreliable: repeated bars and long sustains produced implausibly compressed or neighboring-bar matches. Those candidates were rejected. The tables above instead use complete phrase identity, contrasting pitches, and printed attack sequences. Their ranges express approximate inspection precision, not statistical confidence intervals.

## Runtime and release checks

Both production `assets/score.json` responses were fetched and exactly matched the local packaged files:

- Superman SHA-256: `888087d367a29e24c443b7e65d6e185bdd4de0523f0e25d204dfa240af8454ca`.
- E.T. SHA-256: `7e0f7f7d5c9d381b8701b51624732b79b23e47db96b07b1c234518e6a3d0e758`.

Their anchor arrays also exactly match `scratch/superman-local-v4/prepared/assets/alignment.json` and `scratch/et-local-v11/prepared/assets/alignment.json`. The playback loop draws from `audio.currentTime`, interpolating those anchors. The errors therefore exist before the browser's layout/effects stage; this is not evidence of a height-layout regression or stale deployment.

## Smallest correction path

1. Finish passage-level acoustic/listening correspondence, including Superman's internal bar-7 attacks and E.T.'s final accent/release. Use whole phrases to disambiguate repeats.
2. Use the existing reviewed-anchor files to constrain these local tempo regions. Retain already-corroborated boundaries outside them. Do not apply a blanket offset or substitute printed BPM for the performance.
3. Regenerate timing and dependent player data through the current preparation workflow. Keep the human recordings, source notes, approved layout, portraits, About, sharing, and artwork.
4. Compare the regenerated attack sequences with the recording across each complete passage, including the boundary on either side. Check sustained/tied-note behavior, seeks, and uninterrupted playback. Technical checks and aggregate nearest-onset scores remain separate from musical acceptance.

No new alignment architecture is needed to correct these two passages. The missing work is adequate reviewed constraints and passage-level verification.

## Reproducible local evidence

Ignored `scratch/film-timing-investigation/` contains `landmarks.json`, `live-score-comparison.json`, raw-FLAC onset caches and plots, pitch traces, printed-score crops, and the analysis scripts. `landmarks.py` reproduces comparison with the unchanged maps; `rhythm.py` independently decodes the FLAC files for spectral flux. `analyze.py` and `phrase_fit.py` retain rejected exploratory searches so they cannot be mistaken for accepted corrections.

Printed references: `source/superman-march/reference/superman-march-score-and-parts.pdf`, PDF pages 3–4; and `source/et-flying-theme/reference/conductor/page-20.jpg` through `page-22.jpg`, printed pages 21–23.
