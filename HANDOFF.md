# Start here: Scorelight handoff

This project was created from Lance's original projectless music-visualization chat on 2 October 2026. It contains the active code, source assets, decisions, test evidence, and a local archive. A new chat can continue from these files without recovering the earlier conversation.

## Current state

- **Active player:** `app/`, V9 plus dynamics, selected by Lance after review. Do not edit archived copies as the working app.
- **Accepted UI:** Lance accepted the cleanup and requested a clean Git baseline. The large heading is the piece title, with the composer above it. Removed the subtitle, upper-right movement/part summary, duplicate progress and bar displays, entered-voice count, fast-passage button, and visible focus instructions. The transport keeps one bar counter, playback/time controls, volume, and fullscreen. The recording credit and the complete collapsed About this performance section remain.
- **Git baseline:** the accepted player, original source, prepared assets, and documentation are saved in the first local commit on `main`. Archives, scratch work, caches, and the Python environment remain ignored. No remote, push, or deployment is configured. Check Git status before the next change.
- **Accepted larger effects:** Lance enthusiastically accepted the ensemble blooms and stronger repeat releases before requesting the UI cleanup. The larger blooms occur at 0:16.40 and 0:20.02; grouped repeat releases are visible around 0:23.88 and 0:27.28. Curved filaments replace ordinary fragments at those accents, with bounded tails and existing focus/reduced-motion behavior. Details are in `app/README.md`.
- **Accepted sidebar:** portraits are grayscale at rest and naturally coloured while playing, with brief gaps bridged and ties sustained. Both the static vertical colour stripes and horizontal activity bars are removed. No extra portrait glow or movement was added. Lance enthusiastically accepted this result before requesting the larger note accents.
- **Note-effect polish:** trails adapt to nearby attack spacing; repeat endings use a compact diamond pop; entrances use one ring with emphasis based on first entry/rest length; ensemble arrivals use a simultaneous shared pulse without the descending sweep or individual shock rings. Lance responded positively before moving to the sidebar. Musical triggers and the human recording remain unchanged.
- **Held notes:** the preceding refinement remains: crisp existing attacks followed by smaller, softer glows without oval outlines. Clear single notes lasting at least two quarter-note beats receive consistent treatment, including consecutive half notes; ties continue without a new attack. Release is 0.06 seconds.
- **Music:** the actual human performance of Mendelssohn's Octet finale, opening 51 bars, eight score parts, 1,426 displayed note events, eight tied continuations, and a 45.6-second soundtrack including lead-in/fade.
- **Existing effects:** entrances, repeated-note charging/releases, coordinated ensemble arrivals, rising/falling runs, and sustained-note halos.
- **Interaction:** playback, pause, seeking, focus by instrument row, volume/mute, fullscreen, keyboard controls, and reduced-motion behavior.
- **Dynamics:** always-on recording-energy glow at the reviewed strength, with focus and reduced-motion behavior. “Try a moment,” the scene panel, and All instruments button have been removed. Click a focused row again or press Escape outside fullscreen to clear focus.
- **Preserved history:** full V9 app at `archive/v9-before-scene/app/`; retired scene modules, annotations, and reports at `archive/scene-preview/`.
- **Audio focus is visual only.** The full ensemble plays. Lance explicitly chose this scalable approach over audio separation or requiring multitrack recordings.

## What Lance wants

Make classical music exciting to watch and easier to appreciate. Preserve real performances and readable scrolling notation. Use compact fixed instrument portraits, continuous right-to-left score motion, instrument colors, and modern localized effects. Avoid moving camera tours, lines flowing into instruments, starbursts, screen shake, and invented musical attacks.

Scalability is a requirement: different scores, more or fewer instruments, and longer passages should use the same rules. Keep the code simple and maintainable for a solo developer, with high frame rates and bounded per-frame work. Do not add a framework or new service merely to anticipate future features.

## Next work

Read `docs/next-steps.md`. The current player is accepted. Lance is considering a future plaque or information box about the piece, composer, and performance; the current About content is preserved as a reminder, and no replacement panel has been built. Instrument-family styling also remains a future discussion. Discuss the next change before implementing it. Do not resume the old four-layer plan automatically. Ensemble texture, theme handoffs, and phrase arcs were reviewed and rejected in their current form. Dynamics is the only retained scene addition.

An isolated MusicXML/synthesized-audio experiment was rejected for its sound and removed before this pass. Keep the human recording. The app's original music, notation, and artwork were preserved.

## Evidence boundaries

The larger benchmarks use synthetic 12- and 15-part timelines of roughly 10 and 20 minutes with recycled artwork. They measured approximately 60 fps in local Chrome, including a Retina sample. They are not newly prepared scores or long human recordings. Asset preparation and score-to-recording alignment still require work for each piece. Some input parsing is specific to the current Mendelssohn source.

V9's source events, score tiles, portrait atlases, and recording were retained from the verified earlier versions. The original exporter check reproduced all 12 assets byte-for-byte. Later backdrop changes removed the vertical stripes and replaced the header copy. The UI cleanup's regenerated backdrop changed no pixels below the header. Grayscale portrait frames are derived in memory. Historical test reports remain in `app/`, with their original dates and environment limits.

## How to resume safely

1. Read `AGENTS.md`, `docs/visualization-principles.md`, and `docs/next-steps.md`.
2. Check Git status and the current files before assuming operational state.
3. Use the commands in `README.md` to run tests and a local preview. Port 8050 may still belong to the old chat; port 8051 is an available alternative to try.
4. Work in `app/`. Preserve the source music and follow the existing module boundaries.

Original chat identifier: `01a0fa08-15d5-7ec3-9cb6-df5ac88fb0e9`.
Original workspace: `/Users/lancejones/Documents/Codex/2026-10-01/https-x-com-old-but-gold50s`.
Reference post: https://x.com/Old_But_Gold50s/status/2105659006077514028.

The conversation itself was not moved or imported into this project's Git history. This handoff and the durable artifacts carry its working context. The complete retained-file inventory is `docs/migration-manifest.json`.
