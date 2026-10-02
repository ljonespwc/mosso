# Start here: Mosso handoff

This project was created from Lance's original projectless music-visualization chat on 2 October 2026. It contains the active code, source assets, decisions, test evidence, and a local archive. A new chat can continue from these files without recovering the earlier conversation.

## Current state

- **Name and checkout:** Mosso. Lance explicitly chose to retain the physical checkout at `/Users/lancejones/projects/scorelight` because this Codex workspace is bound to that path. It is a normal directory, not a compatibility symlink. The active branding and local Git description use Mosso; historical migration records and earlier commits retain their original names and paths. No remote repository is configured.

- **Entry page and player routes:** `app/index.html` is now the Mosso homepage, with the approved Balanced bloom-C logo lockup and one listing for Mendelssohn's complete fourth movement. `app/home.css` contains its independent styling; the selected transparent logo is `app/brand/mosso-bloom.png`. `app/player.html` is the previous player HTML under its new filename, with only its favicon updated to the shared Mosso bloom. Playback scripts, styles, and music assets are unchanged. The main local preview is `http://127.0.0.1:8051/`, with the player at `/player.html` (or `/player.html?inspect=1`). The preparation tool now reads `player.html` as its template and still writes each standalone preview's `index.html`. Continue player/sidebar work in `app/player.html` rather than overwriting the homepage.
- **Active player:** `app/player.html`, V9 plus dynamics, selected by Lance after review. Do not edit archived copies as the working app.
- **Header refinement:** the approved Balanced lockup now uses a proportional 64% scale on desktop/tablet (96px logo box) and 60% on phones (90px), with reduced page-top and section spacing. The current tagline is **See classical music in motion**, also used in the homepage title and description. The homepage and player share the bloom favicon; standalone prepared previews copy the same brand asset.
- **Entry-page verification:** independently rechecked on 2 October 2026 in the in-app browser at 1440, 768, 390, and 320 CSS-pixel widths, with no horizontal overflow. Keyboard activation opens the complete finale. Playback/pause, seeking to 6:17 and bar 429, instrument focus, fullscreen, restart, and browser Back passed with no console warnings or errors. Pattern, runtime, dynamics, and all nine preparation tests passed. The preparation regression checks the player template, copied favicon, and preservation of both active HTML files. The player HTML matches the prior checkpoint except for the favicon; playback scripts, styles, and musical assets are unchanged. Screenshots are in ignored `scratch/homepage-integration/`. These are desktop-browser viewport checks, not physical-device testing. The existing logo-study sheets remain in ignored scratch files.
- **Full-finale work:** the complete fourth movement, not all four movements. The active player now contains all 429 bars and the full 376.63-second recording, with the accepted presentation preserved. Lance wants a library of roughly 20 pieces over the next couple of weeks. Preparation and verification were made reusable where needed. He subsequently authorized the simple homepage and its first piece link; no additional music was ingested. Lance listened to the finale and authorized saving its checkpoint and building the shared preparation workflow. No new musical timing corrections were supplied.
- **Accepted UI:** Lance accepted the cleanup and requested a clean Git baseline. The large heading is the piece title, with the composer above it. Removed the subtitle, upper-right movement/part summary, duplicate progress and bar displays, entered-voice count, fast-passage button, and visible focus instructions. The transport keeps one bar counter, playback/time controls, volume, and fullscreen. The recording credit and the complete collapsed About this performance section remain.
- **Git baseline:** the accepted player, original source, prepared assets, and documentation are saved in the first local commit on `main`. Archives, scratch work, caches, and the Python environment remain ignored. No remote, push, or deployment is configured. Check Git status before the next change.
- **Accepted larger effects:** Lance enthusiastically accepted the ensemble blooms and stronger repeat releases before requesting the UI cleanup. Those musical rules are unchanged and now cover the complete finale. Earlier example timestamps referred to the excerpt's extra 0.8-second lead-in; the complete recording has no artificial lead-in. Details are in `app/README.md`.
- **Accepted sidebar:** portraits are grayscale at rest and naturally coloured while playing, with brief gaps bridged and ties sustained. Both the static vertical colour stripes and horizontal activity bars are removed. No extra portrait glow or movement was added. Lance enthusiastically accepted this result before requesting the larger note accents.
- **Note-effect polish:** trails adapt to nearby attack spacing; repeat endings use a compact diamond pop; entrances use one ring with emphasis based on first entry/rest length; ensemble arrivals use a simultaneous shared pulse without the descending sweep or individual shock rings. Lance responded positively before moving to the sidebar. Musical triggers and the human recording remain unchanged.
- **Held notes:** the preceding refinement remains: crisp existing attacks followed by smaller, softer glows without oval outlines. Clear single notes lasting at least two quarter-note beats receive consistent treatment, including consecutive half notes; ties continue without a new attack. Release is 0.06 seconds.
- **Music:** the actual human performance of Mendelssohn's Octet finale, all 429 bars, eight score parts, 10,866 animated note events, and 44 additional grace notes retained as notation without invented attacks. The original recording is retained; its browser transcode has the natural beginning and ending. Complete prepared source: `source/mendelssohn-octet/finale/assets/`. The earlier 51-bar source remains intact under `source/mendelssohn-octet/assets/`.
- **Existing effects:** entrances, repeated-note charging/releases, coordinated ensemble arrivals, rising/falling runs, and sustained-note halos.
- **Interaction:** playback, pause, seeking, focus by instrument row, volume/mute, fullscreen, keyboard controls, and reduced-motion behavior.
- **Dynamics:** always-on recording-energy glow at the reviewed strength, with focus and reduced-motion behavior. “Try a moment,” the scene panel, and All instruments button have been removed. Click a focused row again or press Escape outside fullscreen to clear focus.
- **Preserved history:** full V9 app at `archive/v9-before-scene/app/`; retired scene modules, annotations, and reports at `archive/scene-preview/`.
- **Audio focus is visual only.** The full ensemble plays. Lance explicitly chose this scalable approach over audio separation or requiring multitrack recordings.

## What Lance wants

Make classical music exciting to watch and easier to appreciate. Preserve real performances and readable scrolling notation. Use compact fixed instrument portraits, continuous right-to-left score motion, instrument colors, and modern localized effects. Avoid moving camera tours, lines flowing into instruments, starbursts, screen shake, and invented musical attacks.

Scalability is a requirement: different scores, more or fewer instruments, and longer passages should use the same rules. Keep the code simple and maintainable for a solo developer, with high frame rates and bounded per-frame work. Do not add a framework or new service merely to anticipate future features.

## Next work

Read `docs/next-steps.md` and `docs/adding-a-piece.md`. The full-finale checkpoint is `7fc4e30`. The shared recipe command prepares a separate preview and consolidated musical review report; see `docs/adding-a-piece.md`. Finish the UI, then choose a contrasting second score to exercise preparation. Keep listening corrections in the timing-correction file. The plaque/information box and instrument-family styling remain future discussions. Do not resume the rejected four-layer plan. Dynamics is the only retained scene addition.

Preparation verification is in `docs/preparation-verification.md`: two successful source-to-preview builds, identical generated browser assets, cache measurements, automated checks, and browser evidence with its limits. The generated review and preview are local scratch artifacts; rebuilding requires a new output folder.

An isolated MusicXML/synthesized-audio experiment was rejected for its sound and removed before this pass. Keep the human recording. The app's original music, notation, and artwork were preserved.

## Evidence boundaries

The earlier 12- and 15-part benchmarks remain synthetic, with recycled artwork. The current complete finale is real full-recording evidence for eight parts over 6:17. Browser checks cover distant seeking, deterministic frame replay, natural completion, focus, fullscreen, and cache bounds. This does not prove arbitrary-score ingestion. The LilyPond import is edition-specific; the acoustic alignment, timing audit, artwork export, energy preparation, and path-based runtime checks are reusable.

The accepted excerpt is preserved by Git baseline `a67f5a7`. The full-score import independently checks that opening's pitch, duration, tie, and measured-repeat data. New full-length score tiles, atlases, audio transcode, and energy data replace the excerpt assets in the active app; this implementation is saved as a separate full-finale milestone. Historical reports in `app/` describe earlier versions; current evidence starts in `source/mendelssohn-octet/finale/REVIEW.md`, with reports alongside it and raw browser evidence in ignored `scratch/full-finale/`. Timing remains an estimate against the ensemble recording, not isolated tracking of each player.

## How to resume safely

1. Read `AGENTS.md`, `docs/visualization-principles.md`, and `docs/next-steps.md`.
2. Check Git status and the current files before assuming operational state.
3. Use the commands in `README.md` to run tests and a local preview. Port 8050 may still belong to the old chat; port 8051 is an available alternative to try.
4. Work in `app/`. Preserve the source music and follow the existing module boundaries.

Original chat identifier: `01a0fa08-15d5-7ec3-9cb6-df5ac88fb0e9`.
Original workspace: `/Users/lancejones/Documents/Codex/2026-10-01/https-x-com-old-but-gold50s`.
Reference post: https://x.com/Old_But_Gold50s/status/2105659006077514028.

The conversation itself was not moved or imported into this project's Git history. This handoff and the durable artifacts carry its working context. The complete retained-file inventory is `docs/migration-manifest.json`.
