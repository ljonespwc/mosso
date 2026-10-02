# Eight Voices V5

Mendelssohn, Octet in E-flat major, Op. 20 — IV. Presto, opening 51 bars.

## The principle

**Preserve the source score; reveal the played music.** The original notation remains intact. Precisely specified measured repetitions become individually visible notes in the viewing score. Actual sustained notes remain sustained; tied continuations do not trigger another attack. Unmeasured ornaments are not assigned invented attack counts.

This principle is recorded in the project's `AGENTS.md` and `outputs/Visualization principles.md` and is included in the source archive.

## What changed from V4

The 102 abbreviated repeated-note symbols are expanded into 408 eighth notes, adding 306 visible notes. The excerpt now contains 1,426 pitched visual events: 1,418 attacks and eight tied continuations. All 211 rests and all 408 complete part-measures remain. Each derived note carries its original source ID, part, pitch and exact share of the written duration.

The rapid passage at approximately **37–42 seconds in the film** now shows individual repeated eighth notes in the violin lanes. For example, bars 43–47 show eight eighth notes per bar in each of the four violin parts. This is an automatic conversion across the score, not a replacement animation made for that passage.

Every attack has a brief near-white core, an expanding coloured ring, short geometric shards and a small pulse at the playing position. The afterglow is shorter so rapid consecutive attacks remain distinct. Particle positions are deterministic, so seeking or changing render order produces the same frame. Tied continuations retain illumination without another burst. Modern sans-serif labels and brighter instrument colours accompany the new motion. The compact, fixed Blender portraits and continuous right-to-left scrolling remain.

**Film:** 3840 × 2160, 60 fps, 45.6 seconds, stereo 48 kHz AAC. The real performance and its alignment are unchanged from V4. No synthesized audio or MIDI playback is used. V1–V4 are preserved.

## Sources and attribution

**Composition:** Felix Mendelssohn (1809–1847), Octet, Op. 20 (1825), IV. Presto.

**Notation:** Alexander Klein / Mutopia Project, *Mendelssohn Octet*, Mutopia-2018/06/08-612, based on the Julius Rietz critical edition (1877). [Source entry](https://www.mutopiaproject.org/cgibin/piece-info.cgi?id=612). Licensed [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

Changes: extracted bars 1–51 of movement IV; converted this source subset from LilyPond to MusicXML; expanded explicitly measured single-note repetitions in a separate viewing score; re-engraved with Verovio; changed spacing, colour and layout; animated against the performance. Original LilyPond files and unexpanded MusicXML are included. The canonical source MusicXML is byte-identical to V4's score.

**Recording:** The Amadeus Chamber Orchestra of Polish Radio, *Mendelssohn’s String Octet in E-flat major, Op. 20, MWV R 20 — IV. Presto*, dated 27 June 2021. [Commons file and licence record](https://commons.wikimedia.org/wiki/File:The_Amadeus_Chamber_Orchestra_of_Polish_Radio_-_Mendelssohn%27s_String_Octet_in_E-flat_major,_Op._20,_MWV_R_20_-_IV._Presto.ogg). [Original performance source](https://www.youtube.com/watch?v=KVtG5IHpzJs). Licensed [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).

Changes: excerpted the opening, added 0.8 seconds of silence for the visual lead-in, applied a one-second closing fade, and transcoded audio to AAC. The eight lanes represent eight score parts; this chamber-orchestra recording is not presented as exactly eight individual performers. No performer endorsement is implied.

The adapted score, score graphics and audiovisual adaptation are provided under **CC BY-SA 4.0**, retaining the recording's attribution and CC BY 3.0 notice. The original recording and score retain their respective licences. Nothing has been publicly uploaded.

## Verification and limits

Eight regression tests cover subdivision into eighths and sixteenths, source preservation, pitch and duration coverage across all eight parts, unmeasured notation, tied continuations, unsupported repeats and deterministic attack feedback. The delivered film is checked for complete note/rest ID coverage, monotonic timing, stream dimensions, frame rate, duration, complete decoding and audio identity after the 0.8-second lead-in. Results and hashes are in `Verification.json`.

The measured rhythm comes from explicit LilyPond `:8` notation. Its MusicXML tremolo strokes alone are not treated as a universal subdivision rule. The conversion supports exactly divisible, explicitly measured single-note repetitions. Repeated chords, tied repeat groups and tuplets fail explicitly pending dedicated interpretation; none occur among this excerpt's repeat groups.

Timing remains a harmonic-spectrum alignment on a 20 ms audio grid with half-quarter-note score steps. Subdivisions use the same timing map. This is estimated synchronization, not isolated-instrument onset detection or a manually certified timestamp for every bow attack. Portrait brightness follows score activity, not isolated loudness.

The importer covers this excerpt's LilyPond syntax. The renderer derives its lanes from the part list and caches three score tiles, but arbitrary score import, multiple staves per instrument, meter changes and full-movement repeat handling are separate work. Very long tracks also need sectional engraving and a bounded note-shape cache. This version makes measured-repeat interpretation reusable without claiming a complete playlist ingestion system.

## Reproduction

The archive includes source and expanded notation, event provenance, the recording, timing map, portrait PNGs, the original Blender scene and generator, rendering scripts, tests and pinned Python requirements. FFmpeg, Cairo and macOS Helvetica Neue, Arial Bold and Baskerville fonts are used. Adjust executable/font paths on another host.

Using the included timing map:

```sh
python3 -m venv venv
venv/bin/pip install -r requirements.txt
venv/bin/python prepare_score.py
venv/bin/python test_interpretation.py
RENDER_SCALE=2 venv/bin/python render.py --movie
venv/bin/python verify.py
```

`render.py --preview` renders a six-second check of the fast passage. Re-estimating the supplied timing map is optional: decode the source to mono 22,050 Hz float32 `assets/audio.f32`, run `align_audio.py`, then run `expand_repetitions.py` before rendering.
