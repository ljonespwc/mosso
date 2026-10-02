# Eight Voices: browser code and performance review

Completed 2 October 2026. V9 tightens the accepted V8 player without adding musical features. V8 is preserved. Preview: http://127.0.0.1:8050/.

## Changes made

| Finding | V9 change | Verification |
| --- | --- | --- |
| Every animation frame created tile-loading promises, arrays, and sets, even inside an unchanged viewport. Rapid seeks could leave old image loads finishing later. | Separate tile cache starts work only when the window changes. It retains visible tiles plus one ahead, caps concurrent loads at three, and discards stale results. | Deferred-load tests, stale failures, 80 rapid paused seeks and 25 rapid playing seeks. |
| Note lookup scanned the time span of the longest note in the entire score. A long held voice could force many irrelevant notes through every frame. | A static interval index skips ended notes while retaining any still sounding or fading. Activity arrays and the query result are reused. | Compared with complete scans across the excerpt and a 120,000-note fixture containing one long held note; forward and backward queries agree. |
| Effects rehashed identifiers and rebuilt brighter color arrays on every draw. | Brighter colors are prepared once. Deterministic particle seeds use a fixed 256-entry cache; eviction preserves the same effect when revisiting a passage. | Cache-bound and replay tests; all five musical rule tests retained. |
| Startup fetched the entire recording into a Blob before playback. | Native media loading replaces the duplicate fetch/Blob/object URL. The included local server supports byte ranges, including suffix and open-ended requests. | Playback, seeking, replay, 206 partial responses and 416 out-of-range responses. |
| Superseded seeks retained event listeners until a later seek completed. Resizes recreated backing canvases unnecessarily. | Superseded position listeners are removed immediately. Unchanged backing dimensions skip reallocation. Hidden pages stop scheduling drawing; the audio clock remains authoritative. | Repeated seeking, pause/resume, keyboard, focus, fullscreen and resize checks. |
| Canvas scaling left a partially covered border pixel that accumulated color across redraws. | Clear only the one-pixel border before drawing. | Reproduced the difference on the bottom row; zero-time frames now repeat exactly. |
| Score shape assumptions could fail deep inside rendering. Broad array spreads were unsuitable for large note lists. | Validate timing, part references, artwork references, and alignment once at load; derive entries in one pass and remove full-note-list argument spreads. | Invalid-input tests and loading the 71,712-note fixture. |
| Browser export executed a text slice from the old video compositor and held every uncompressed note image in memory. | Browser asset preparation is an ordinary function with an explicit output cache. It rasterizes and packs one note at a time, uses indexed geometry lookups, and reads audio directly. No video file or video-script execution is required. | Full rebuild: all 12 output assets are byte-for-byte identical to V8. |

JavaScript has consistent formatting. Musical rules, effect rendering, active-note lookup, tile loading, and player controls have explicit boundaries in small modules. No framework, runtime dependency, telemetry, or product control was added. The fixed artwork and human performance remain unchanged.

## Measured performance

Matched local Chrome samples used the full canvas drawing path, including score tiles, notes, effects, instrument portraits, and transport updates. Each sample had 15 warm-up frames and 240 measured frames near the end of its timeline. CPU time measures synchronous JavaScript/drawing submission; frame intervals include browser scheduling, and are not a standalone GPU profiler.

| Workload | Notes | V8 CPU median / p95 | V9 CPU median / p95 | V9 frame interval p95 |
| --- | ---: | ---: | ---: | ---: |
| 8 parts, 46 seconds, 1550 × 872 | 1,426 | 0.7 / 1.2 ms | 0.4 / 1.0 ms | 16.7 ms |
| 12 parts, 10.3 minutes, 1550 × 872 | 29,610 | 0.6 / 1.2 ms | 0.8 / 1.4 ms | 16.7 ms |
| 15 parts, 19.9 minutes, 1550 × 872 | 71,712 | 0.9 / 1.5 ms | 0.9 / 1.6 ms | 16.7 ms |
| 15 parts, 19.9 minutes, 3836 × 2158 | 71,712 | Not sampled | 0.8 / 1.4 ms | 16.7 ms |

Both versions were already near the display's 60 fps cadence. The eight-part sample improved; the larger desktop samples were similar or slightly slower. This is not evidence of a universal percentage speedup. The concrete improvements are bounded loading, less repeated work, predictable note lookup, native audio loading, and clearer code. Occasional CPU outliers reached roughly 20–31 ms; these short runs do not establish zero stutter.

The 12- and 15-part fixtures duplicate and retime real note events, compress their lane positions, and recycle score artwork. They exercise part count, event count, long-timeline lookup, and drawing load. They are not new engraved scores or 20-minute performance recordings. Full-score readability, artwork volume, and real long-recording playback still need verification when that repertoire is added. Recorded JavaScript heap snapshots were not used as before/after memory claims because garbage-collection timing differed. Cache bounds were tested directly; no GPU-memory claim is made.

## Correctness and source preservation

- All 1,426 source events, eight tied continuations, original score tiles, portraits, and human audio remain unchanged.
- All five effect rules and counts remain unchanged. Focus still dims other instruments while the full ensemble plays.
- Six exact-time canvas comparisons match V8 inside the corrected one-pixel border. V9's full starting frame is also deterministic after seeking away and back.
- Tests cover ties, chords, rests, overlaps, direction reversals, tempo changes, reduced motion, input order, and synthetic detector counts through 16 parts.
- Browser checks passed for playback, all eight focus rows, five pattern shortcuts, rapid seeking, pause stability, replay, keyboard controls, volume, mute, fullscreen, a narrow layout, and reduced motion. No uncaught browser errors were observed.

## Code map and remaining limits

`player.js` owns controls and the composition of one frame. `timeline.mjs` validates the asset contract and indexes active notes. `score-tiles.mjs` owns bounded image loading. `patterns.mjs` owns musical classification. `pattern-effects.mjs` owns deterministic effect drawing and its small cache. `tools/prepare_assets.py` and `tools/export_assets.py` prepare browser artwork independently of the video renderer. `serve.py` is an optional local preview server, not an application backend.

The original Mendelssohn importer and alignment scripts remain preserved as piece-specific source preparation. This pass does not turn them into an arbitrary-score parser or automatic performance aligner. Prepared data and assets still grow with score length; the entire event list is loaded once. The offline engraver still rasterizes a complete SVG into tiles and uses macOS fonts. A real long work should be profiled during its asset build before claiming that stage scales without further changes. Cross-browser/mobile-device profiling is also outstanding; the measured browser is local Chrome.

There is no architectural reason here to introduce a framework or move the player to a server. Keep the current small browser runtime. For the next piece, prepare its real assets, validate the contract, and run the same tests with its actual instrument count and recording before broadening the repertoire.

Evidence: `../app/Verification.json`, `../app/runtime-checks.json`, `../app/pattern-checks.json`, `../app/performance-checks.json`, and the browser README. Reproducible fixture generation and sampling scripts are preserved in `../archive/original-chat/work/ensemble-v9-review/`; profiling hooks are absent from the shipped player.
