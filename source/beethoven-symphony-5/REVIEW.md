# Beethoven preview review — 2 October 2026

This is a separate local preparation preview, not a promoted library entry or listening acceptance. The Mendelssohn musical assets and homepage remain intact.

## Source and interpretation

- Complete pinned MusicXML: 18 parts, 502 written bars, 626 performed bars with the exposition repeat. Every imported note/rest has a source part, written bar, note ordinal, and unique performance-pass ID.
- Source archive remains byte-identical to its recorded SHA-256. Imported XML timing, written pitch, sounding pitch, and event coverage are independently compared.
- Clarinet, horn, and double-bass transpositions are preserved. The lowest sounding pitch is MIDI 26.
- Written bar 268 occupies ten quarter beats in this edition. Its eleven oboe notes retain their source pitches and durations; the next bar starts at performed beat 792.
- 217 measured-repeat groups include 53 chords. They expand to 1,080 note events within a complete 13,150-note viewing score. Chord pitches remain simultaneous; ties connect at the correct subdivision boundary. Every expanded source pitch exactly preserves its duration.
- The timpani roll at written bar 479 and source trills remain unexpanded. Their individual attacks are not inferred.
- Fixed-clef viewing notation is re-engraved from unchanged pitches. Original clef changes remain in the preserved source XML.

## Automated checks

Passed after the measured chord/tie expansion:

- Eight real-edition MusicXML tests, including an independent comparison of expanded XML cursors and event timing.
- Ten shared interpretation tests, including tied subdivisions and simultaneous repeated chords.
- Five complete-Mendelssohn source tests, nine preparation tests, and six alignment tests.
- Pattern, runtime, and dynamics checks against the accepted Mendelssohn assets.

The final build is `scratch/beethoven-preview-v4/`, asset revision `e649f536153bd3e7`. All nine preparation stages passed, including pattern, runtime, and dynamics checks against its own assets. Its `review.json` records stages, input hashes, and exact player results. Reproduction commands are in `README.md`; use a fresh output folder.

## Acoustic timing evidence

The full human recording lasts 436.022 seconds. Alignment uses harmonic pitch evidence and reviewed acoustic landmarks, including fermatas, the exposition return near 1:26, the oboe cadenza around 4:31–4:44, and the final cadence. Natural audio decay is retained.

The independent onset heuristic found 242 matched candidates and two unmatched candidates, at 1:44.98 and 6:04.48. Among 68 isolated candidates, the median absolute difference was 30.3 ms and the 90th percentile was 83.45 ms. These are selected ensemble onset comparisons, not accuracy measurements for all notes or individual players. Dense passages can match adjacent attacks. Low pitch-match bars and these unmatched candidates still need listening review.

## Browser evidence and remaining review

The initial complete preview was checked in Chrome at 1629×930, 2560×1440, and 1440×900 viewports. Playback, seeking both directions, visual-only instrument focus, the information panel, and natural completion were exercised. The written counter returned to bar 1 at the exposition repeat, remained at bar 268 through the cadenza, then reached bar 502 at the ending. The observed tile cache stayed bounded to three tiles. Mendelssohn playback was also checked after the shared measure-counter change.

After the final build, its revision and 13,150-note payload were confirmed in the browser. Repeated chords at written bar 168 render as simultaneous pairs; the tied flute continuation at bar 376 stays quiet on its first subdivision and attacks on the following three eighths. Focus toggles back to the ensemble, and playback continues with the new listening panel open.

Chrome's automated window rejected native fullscreen; those viewport checks are not a claim that native fullscreen passed. Chrome also logged asynchronous message-listener errors during automation, without an observed player failure. The main visual review is the density of 18 separate lanes and the thin woodwind portraits on smaller displays. The generated portraits are a first pass, with soft halos on some edges. Verovio also reports unclosed source dotted-expression extensions; words and supported hairpins remain, and the complete original notation is preserved.

Listen through before accepting timing, artwork, and readability. No perfect synchronization claim is made.

After that build, Lance requested the missing composer context. The canonical `about.html` and the served preview's information slot now include a short “Behind the music” story, supported by Beethoven-Haus sources linked in the credits. Performance-format details moved into the credits. This was a content-only update after the recorded build; its original input hashes describe the build-time copy of the panel. Musical assets and playback code were not regenerated or changed for it.

The later shared sidebar update adds activity-tinted names, removes the all-cap clef captions, and vertically centers names and cropped portraits. The current preview asset revision is `166e350786bf6c66`; the build report above retains its original revision. Pixel comparisons confirm changes only within the old label regions in the fixed artwork, and hashes confirm unchanged recordings, notation tiles, and sprite atlases. Browser checks cover playing/resting labels, playback, seeking, visual focus, and the auditorium background.
