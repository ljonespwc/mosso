# Mosso player — V9 plus dynamics

The current player keeps V9's five note effects, source score, human performance, and visual instrument focus, with the recording-energy glow selected by Lance after review. The earlier V9 code review is preserved in `../docs/code-review.md`; the retained addition is documented in `../docs/dynamics.md`.

- **Entrance:** one round ring and a few fragments. First entrances and returns after long silences stand out; short interruptions receive a quieter, smaller accent.
- **Repeat charge:** tighter, brighter pulses through repeated pitches, followed by a compact diamond-shaped pop on the last attack when the score confirms the figure ends. Figures of eight or more attacks also open into a tapered fan of curved light, with greater emphasis for longer figures.
- **Together:** synchronized note impacts and one simultaneous pulse across participating rows. The strongest increases in coordinated participation receive a wider bloom of curved light trails. No descending sweep or separate shock rings.
- **Rise & fall:** short fragments move upward or downward with a clear ascending or descending run. Trails clear faster when attacks are close together; a faint local glow accompanies the fragments without connecting lines between notes.
- **Hold:** a small, soft glow remains while a longer note sounds, after the usual crisp attack. Consecutive longer notes receive the same treatment. Tied notation heads share one continuous envelope, with a short crossfade and no new attack at a tie.

Click **Play** to watch the scrolling score and five note effects. A soft atmospheric glow follows the full recording's smoothed energy.

The page leads with the piece title, **Octet in E-flat major, Op. 20**, beneath the composer. The recording credit remains below the score. Playback progress, elapsed/total time, and the bar counter appear only in the transport. The former product tagline, upper-right movement/part summary, entered-voice count, duplicate progress/bar displays, fast-passage shortcut, and visible focus instructions are removed. **About the piece** opens an optional information panel; its **Recording, score & sources** disclosure retains the complete attribution and explanatory content.

Click a row to keep its notation and effects bright and dim the others. Click it again or press Escape outside fullscreen to restore the ensemble. The full human recording always plays. Seeking, volume, fullscreen, and keyboard controls are retained.

Instrument portraits are grayscale while resting and return to their natural colour while their part plays. Names follow the same activity frame, moving from readable muted gray to a softly brightened tint of their note colour. Both names and cropped portraits are vertically centered in their rows; the former all-cap clef captions are removed. The transition follows the aligned notes, not whole bars: colour rises over 0.045 seconds and fades over 0.16 seconds. Notes separated by at most 0.1 seconds share one activity span, preventing flicker through rapid notes and brief gaps. Ties, chords and overlapping notes remain continuously active. Focus dims other rows without changing their underlying playing/rest state. Reduced motion retains this stationary status indication.

The vertical colour stripes and horizontal activity bars have been removed. The existing portrait artwork is reused; grayscale-to-colour versions of its brightness frames are cached once at load time and shared where the original sprite is shared. Playback performs no pixel conversion or image filtering. Activity uses a binary search per part and a reused result buffer, so seeking gives the same portrait state.

## Open locally

Double-click **Open Player.command**, or run `python3 serve.py` in this folder. The local server opens the Mosso homepage at `http://127.0.0.1:8050`; choose the Octet listing to open `/player.html`. Keep its terminal open; Ctrl+C stops it. If the preview server is already running, use that address directly.

The entry page uses the approved Balanced bloom-C lockup: Helvetica Neue for the lowercase wordmark, Avenir Next for the tagline “See classical music in motion,” and the existing dark player palette. The lockup scales proportionally to a 96px logo box on desktop/tablet and 90px on phones, with compact header spacing so the pieces lead. The bloom alone is the shared homepage and player favicon, also copied into standalone prepared previews. Fonts use local system stacks with fallbacks; no font service is required. The logo is stored separately in `brand/` so offline music-asset exports do not replace it. `theme.css` supplies shared neutral dark surfaces, soft off-white text, mint accents, and the Avenir-based sans-serif stack. `home.css` and `style.css` keep the homepage and player layouts separate. The provisional serif piece titles have been replaced with the shared sans-serif. Piece preparation reads `player.html` as its template and continues to write a standalone `index.html` in each generated preview.

Any static HTTP server works. No external service or package installation is needed to run the app. Opening the HTML as a local file will not work because browser fetches require HTTP. Production hosting at playmosso.com packages browser files with `node scripts/build-site.mjs`; see `../docs/hosting.md`. Earlier versions are preserved under `../archive/`; archived preview addresses are historical snapshots.

The homepage introduces Mosso with “Classical music hits different here,” the approved supporting copy, and a silent moving-note motif. The Type and Colour section explains listening benefits and ways to watch in one reading flow. The featured finale and closing “Watch the Octet” link both open `player.html`; Explore the music scrolls to the piece selection. Its score preview is exported from the actual player at 20.2 seconds, bar 24. `home-motion.css` extends the existing homepage layout; `home-motion.js` animates source-engraved notes with pause, reduced-motion, and offscreen suspension. Homepage-only assets and their provenance live in `images/` and are not copied into prepared player previews. No audio plays on the homepage.

## Information panel

About the piece opens a non-modal reading panel alongside the player on wide screens (over 1100px), and below it on smaller screens. It starts closed, slides in over 260ms, and uses no animation when reduced motion is requested. Its close control remains visible while its content scrolls. Opening and closing never changes the audio, position, volume, or focused instrument. Escape inside the panel closes it outside fullscreen; the player's existing Escape behavior remains elsewhere.

The composer and title are responsive HTML populated from score metadata. The original prepared bitmap header is clipped above the score; the canvas keeps its original aspect ratio and all instrument hit targets remain in the same coordinate system. Musical images, notation, timing, and rendering rules are unchanged.

`information-panel.mjs` handles the small independent open/close interaction. The piece-specific guide, background, and source disclosure come from the existing recipe's `about` HTML file. `build_preview()` replaces the entire marked piece-information slot, allowing a future piece to contain its own guide or only credits. Mendelssohn's guide describes the opening, not the current playback moment. Shared CSS/modules are included in prepared previews.

## Reusable score rules

`patterns.mjs` runs once when the score loads. It reads pitch, quarter-note beat position, notated duration, part, attack/tie status, and recorded-performance timing. It does not modify these musical events or require isolated recordings.

1. **Entrance:** a first attack, or an attack after at least two quarter-note beats without a sounding note in that part. Ties and overlapping held notes extend the sounding interval.
2. **Repeat:** at least four consecutive attacks with the same complete pitch set. Intervals are at most one quarter-note beat, vary by no more than 15%, and allow at most one eighth of a quarter-note beat of notated gap. Chords count as one attack group. Tied continuations cannot qualify. A run cut off by the excerpt has no invented ending release.
3. **Ensemble:** at least 75% of the piece's parts attack together, with a minimum of two parts. Participation must exceed the mean simultaneous participation at onsets in the previous four quarter-note beats by at least 25% of the total part count (minimum one part). A cooldown of two bars, at least four quarter-note beats, limits repetition. Continuous tutti attacks alone cannot keep retriggering it.
4. **Direction:** at least four consecutive single-note attacks with strictly rising or falling pitches. Successive attacks are at most one quarter-note beat apart, pitch steps are at most an octave, and notated gaps are at most one eighth of a quarter-note beat. Repeated pitches, rests beyond that tolerance, tied continuations, chords, and overlapping voices break the line. A reversal starts a new candidate line at the pivot; the pivot gets one attack effect.
5. **Sustain:** a single note held for at least two quarter-note beats receives a small glow, regardless of preceding activity. This includes consecutive half notes and notes after rests. Contiguous same-pitch tied segments extend one held sound. Chords and overlapping voices remain excluded rather than reduced to a guessed melody. The normal note attack stays crisp; the continuing glow has no outlined ring, enters within 0.035 seconds, and fades within 0.06 seconds of the aligned end. A following held attack replaces the previous glow immediately.

Priority at a shared onset is ensemble arrival, entrance, repeat charge, then directional sparks. The sustained halo is a continuing envelope and does not create an extra onset impact. It can continue beneath an attack accent. Every cue retains the source note IDs that explain it.

These are score-pattern rules, not measurements of loudness, accent markings, emotional climax, or phrase resolution. Direction and sustain deliberately cover clear single lines; they do not attempt full polyphonic melody inference. Score preparation and performance alignment are still required for each new piece.

## Rendering and boundaries

`pattern-effects.mjs` draws from the current audio position. Seeking reproduces the same fragments and halos, without accumulated particle state or random drift. Time-window queries use binary search; held cues are indexed per part, with at most one active held cue per part. Fragment counts are fixed, effects scale with lane height, and marks are clipped to their lane behind the illuminated notation.

Decorative tails use the shorter interval to the previous or next real attack in the same part, calculated once from the aligned recording times. Chords count once; tied continuations do not count. The envelope is `1.8 × interval + 0.04 seconds`, bounded by effect type: direction 0.16–0.38 seconds, repeat charge 0.14–0.28, repeat ending 0.18–0.30, entrance 0.24–0.44, and ensemble 0.26–0.42. Isolated attacks use the upper bound. An ensemble arrival uses its fastest participating part for a common envelope. These limits shorten decorative trails without changing note duration or triggering new musical events.

Entrance emphasis rises from 45% after a two-quarter-note rest to full strength after eight quarter-note beats; first entries receive full strength. Size, brightness and particle spread follow that emphasis. The existing musical qualification and priority rules are unchanged.

The larger bloom requires an increase in simultaneous participation, over the recent four-quarter-beat mean, of at least 40% of all parts. It has a separate four-bar cooldown (at least eight quarter-note beats). This adds emphasis to existing arrivals without inventing onsets or claiming a musical climax. The full finale produces 42 larger blooms from these unchanged rules. The accepted excerpt had two; its example timestamps included an extra 0.8-second lead-in.

In the full finale, 89 confirmed repeat releases qualify for curved fans. Release strength grows from eight through 32 attacks, then stays capped. An ensemble arrival takes priority at a shared onset, as before.

Enhanced accents replace their ordinary fragments with eight curved filaments per ensemble row or six per repeat release, each drawn with nine tapered segments. Bloom tails last 0.60–0.68 seconds; enhanced repeat tails last 0.36–0.52 seconds. These decorative tails do not indicate how long the note sounds. Shapes are deterministic and scale to available lane space; particle counts and the lookup window remain bounded.

Focus filters all five effects, suppresses the shared ensemble bloom/pulse, and restores the selected row's ordinary short ensemble accent. Enhanced repeat releases still appear in the selected row. Reduced-motion preferences suppress decorative effects while keeping scrolling notation and standard note illumination. The effects use the existing playback clock and add no dependencies.

## Sources and verification

The active assets cover the complete 429-bar finale: 10,866 animated notes plus 44 grace notes retained as notation, 48 score tiles, 11 deduplicated sprite atlases, and the full 376.63-second recording. Original portrait artwork and accepted effect rules are retained. Recording: Amadeus Chamber Orchestra of Polish Radio, CC BY 3.0. Score: Alexander Klein / Mutopia Project, CC BY-SA 4.0. Attribution and source links remain under **Recording, score & sources** inside the information panel. The adaptation remains CC BY-SA 4.0 with recording attribution retained. The complete timing map follows the human performance; it remains estimated ensemble alignment, not isolated tracking of each instrument.

The full finale contains 236 entrance cues after priority, 259 repeated-note runs with 251 confirmed releases, 109 ensemble arrivals, 680 directional runs with 2,966 directional attack cues after priority, and 1,527 held-note cues. Visual cues do not add musical notes.

The included checks cover pattern interpretation, active-note lookup, cache limits, playback, seeking, focus, accessibility controls, and rendering fidelity. Run the dependency-free JavaScript checks with:

    node verify_patterns.mjs
    node verify_runtime.mjs
    node verify_dynamics.mjs

`Verification.json`, `browser-checks.json`, `runtime-checks.json`, `pattern-checks.json`, `performance-checks.json`, and `export-checks.json` retain the earlier V9 evidence, including six exact-time frame samples matching V8 inside a corrected one-pixel canvas border. Those frame comparisons predate dynamics, note-effect refinements, and the portrait activity update. Current checks also cover short-gap bridging, mid-bar entrances, true rests, ties/overlaps, arbitrary seeking, and activity across 1/8/12/15/16 parts. Those historical reports also predate the full-finale asset replacement. Current complete-score evidence is in `../source/mendelssohn-octet/finale/`; the excerpt baseline remains in Git commit `a67f5a7`.

The larger performance fixtures contain 12 parts / 29,610 notes / 10.3 minutes and 15 parts / 71,712 notes / 19.9 minutes. Local Chrome frame intervals remained about 16.7 ms, including the 15-part Retina case. They use synthetic expanded event lists and recycled artwork; they are not new performances. The review report includes matched V8/V9 CPU timings, outliers, and remaining limits. These are measurements on this machine, not guarantees for every browser or device.

## Code and asset preparation

- `player.js`: controls, audio clock, and frame composition.
- `dynamics.mjs`: the retained recording-energy glow; two cached sprites, no live audio analysis.
- `timeline.mjs`: load-time validation, active-note interval index, and merged instrument activity spans.
- `portraits.mjs`: cached grayscale-to-colour portrait frames and matching label colours prepared once at load.
- `score-tiles.mjs`: visible tiles plus one ahead, at most three concurrent loads, latest-window handling.
- `patterns.mjs`: score interpretation, including consistent duration-based held-note cues.
- `pattern-effects.mjs`: effect rendering, cached colors, and a bounded 256-entry particle cache.
- `tools/prepare_assets.py` and `tools/export_assets.py`: offline browser artwork preparation, independent of video production.

The player uses native audio loading. The included server supports byte ranges for seeking without first making a complete in-memory Blob. A different static host should support byte ranges for efficient seeking in longer recordings.

The offline exporter accepts an already engraved, aligned source folder. It requires Python with NumPy, Pillow, and CairoSVG, and currently uses the original macOS fonts. FFmpeg is required when preparing audio from the original recording; an optional prepared audio file is copied directly:

    python tools/export_assets.py PREPARED_SCORE_FOLDER OUTPUT_FOLDER [PREPARED_AUDIO]

The exporter writes its intermediate cache under OUTPUT_FOLDER/.build, never into the source folder. It processes note images one at a time. The earlier excerpt export reproduced all 12 then-accepted assets byte-for-byte. Complete-finale import, alignment, and export are now a repeatable command described in `../docs/adding-a-piece.md`. The alignment and timing-audit tools accept prepared events and a recording; the LilyPond adapter is specific to this edition. Arbitrary score ingestion remains unimplemented.

The browser runtime requires no build tools or external packages. Local serving uses Python's standard library. Historical scene fixtures are archived. A local inspection hook is available only with `?inspect=1`; the ordinary player URL exposes no hook.

The four-layer scene preview was reviewed and simplified to dynamics alone. Its controls and other three effects are removed from the active app. See `../docs/dynamics.md` for the retained layer and `../docs/next-steps.md` before proposing further work.
