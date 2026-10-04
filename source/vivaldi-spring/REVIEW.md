# Spring preparation review

All three movements are complete local preparations. No promotion or deployment is included. Browser and listening review remain separate from the automated evidence below.

| Movement | Final local output | Musical coverage | Audio | Onset audit |
| --- | --- | --- | --- | --- |
| I. Allegro | `scratch/four-seasons/spring/movement-1-v5/player` | 83 displayed measures; 3,200 note records | 215.28 s | 419 matches; median 37.1 ms, p90 92.6 ms |
| II. Largo e pianissimo sempre | `scratch/four-seasons/spring/movement-2-v3/player` | 39 displayed measures; 1,046 note records | 171.64 s | 14 matches; median 18.6 ms, p90 66.4 ms |
| III. Allegro pastorale | `scratch/four-seasons/spring/movement-3-v3/player` | 89 displayed measures; 2,160 note records | 254.16 s | 139 matches; median 35.8 ms, p90 72.6 ms |

## What passed

- Exact original source and recording hashes; all five source parts and every measure.
- Independent published-MIDI agreement for every sounded pitch, onset, and tied duration. Spring II cello is correctly tacet through all 39 bars.
- Generated MusicXML and timed-event pitch/duration agreement; preserved ornaments without guessed extra attacks.
- All nine preparation stages for each movement, including patterns, runtime timeline, dynamics, and input integrity.
- Spring I visible triplets: 56 triplet numbers in the engraved SVG, matching the source groups.
- Every explicit accidental in the final display MusicXML has a visible SVG glyph: 30 in I, 35 in II, and 130 in III. The last movement's 84 naturals and 46 sharps retain its modulations under the fixed opening signature.

## Listening priorities

- Spring I: pickup and first tutti; birdsong ornaments; triplet solo section; final trill and fermata. The pickup is displayed as measure 1, so later displayed measure numbers are one higher than the printed full-bar numbering.
- Spring II: soft accompaniment and exposed solo; the repeated viola motif; silent cello; the last held chord. Its onset audit has only 14 matched candidates and 18 unmatched, so the soft texture needs direct listening review despite the successful alignment.
- Spring III: changing key in the middle section; solo double-stops; the return of E major; the final held chord. The corrected relative-pitch octaves match the printed score and published reference MIDI.
- Spring III uses the complete untrimmed 254.16-second mirror, with music ending near 240.84 seconds and applause later in the file. The score does not invent notes for applause.

Acoustic anchor review uses harmonic pitch features, spectral flux, and RMS decay. These estimates are useful constraints, not performer-labelled synchronization or a claim that every instrumental attack is exact. Full generated reviews list weak-match passages and every unmatched onset candidate.

The listed outputs include the shared accidental-display correction and source-aware tuplet groups. Browser acceptance remains separate from these source and engraving checks.
