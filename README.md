# Mosso

The library now includes [Dvořák’s complete New World finale](https://playmosso.com/pieces/dvorak-symphony-9/): 11:14, 24 separate parts, composer/listening panel, dedicated share card, and Amber auditorium default. Lance authorized this release and the selected Vivaldi backgrounds on 5 October 2026, after confirming recording permission. See [source and preparation notes](source/dvorak-symphony-9/README.md).

A browser-based music visualization built around a real performance and its score. Instrument lanes scroll continuously, notes illuminate as they sound, and score-derived effects reveal patterns in the music. Luminous filaments follow attacks, and rare strong ensemble arrivals trigger a broad, brief starburst behind the notation. Selecting an instrument focuses its visuals while the full ensemble recording continues.

The original baseline piece is the complete finale of Mendelssohn's Octet: **429 bars and 6:17 of the human performance**. The shared player now includes the **filaments and ensemble bursts** treatment selected by Lance on 5 October, alongside the retained V9 effects and recording-energy glow. The same rendering applies to all twenty pieces; see [the accepted visual effects](docs/visual-effects.md). **Start with [HANDOFF.md](HANDOFF.md)** when opening a new Codex chat.

The player has eleven optional backgrounds: use the picture button beside fullscreen to choose a sky, lake, theatre, or abstract light scene, then adjust **Image strength**. Scenery sits behind the notation and clefs, fading out before the instrument names. **No background** restores the accepted dark view. Until a visitor chooses a background, each piece uses its own default: Wispy blue sky for Mendelssohn, Moonlit night for Beethoven, Blue-hour lake for Mozart, and Gathering storm for the original Vivaldi Summer finale. On 5 October Lance approved local defaults for all eleven remaining Vivaldi movements and Amber auditorium for the Dvořák finale; see [the selected defaults](docs/background-recommendations.md). Visitors can still select any scene. Eleven canonical 4K background masters and their provenance are in [source/backgrounds](source/backgrounds/README.md).

The browser remembers each piece’s background choice separately across reloads and later visits. An explicit choice, including No background, overrides only that piece’s default; pieces without a saved choice keep their own defaults. The previous shared background choice is ignored because it cannot be assigned to a particular piece. Volume (including mute and the level to restore on unmute) and Image strength remain shared across pieces. Displaying a default does not save it as a preference; Image strength starts at 15% unless the visitor has saved another level. New pieces start paused at the beginning with no instrument focused. These preferences stay in browser storage; blocked storage or invalid saved values leave the normal controls and defaults usable.

The approved sculpted instrument portraits are wired into all twenty players. Atmospheric background studies and the email signup plan are indexed alongside them in [design continuation](docs/design-continuation.md).

The four film players use the approved height-driven desktop layout and proportional instrument names/portraits, with every row, the complete transport, About, and sharing retained. Superman (4:54, 35 rows), E.T. (3:58, 36 rows), and Test Drive (2:36, 36 rows) join Jurassic Park (5:37, 26 rows). Their selected thematic artwork supplies homepage cards, backgrounds, and image-only social previews. See [film preparation and remaining source-review limits](docs/film-music-readiness.md). Generation retains this layout through `piece.score_fit: "height"`.

Additional classical movements have their own hosted player paths and durable source recipes:

| Movement | Presentation | Source and review |
| --- | --- | --- |
| Dvořák, Symphony No. 9, IV. Allegro con fuoco | 24 individual parts; 348 bars; 11:14 | [Dvořák](source/dvorak-symphony-9/README.md) |
| Beethoven, Symphony No. 5, I. Allegro con brio | 18 individual parts; 502 written bars, 626 with the performed repeat; 7:16 | [Beethoven](source/beethoven-symphony-5/README.md) |
| Mozart, Piano Concerto No. 21, II. Andante | 13 instruments, 14 staves; one connected piano grand staff; separate wind players; 8:15 | [Mozart](source/mozart-piano-concerto-21/README.md) |
| Vivaldi, Summer, III. Presto | Five separate string parts; 130 bars; 2:39 | [Vivaldi](source/vivaldi-summer/README.md) |

“Preview” in the preparation notes means a development build of a complete movement, not an excerpt. Review notes preserve remaining notation, alignment, and reuse questions. The [movement completion plan](docs/movement-completion-plan.md) tracks the movements still to add.

All twelve Four Seasons movements are prepared and packaged for the authorized production release: eleven additional full movements join the existing Summer finale, completing the full twelve-movement collection. Their source preparations are checkpointed separately from the player UI release; musical assets are unchanged. See [the review guide](docs/four-seasons-local-review.md), [exact build manifest](source/four-seasons-review.json), and `--refresh-player` in [the preparation workflow](docs/adding-a-piece.md) to bring current UI changes into a scratch player without rebuilding music. The original review hub at http://127.0.0.1:8060/ remains available.

The [Four Seasons collection page](docs/four-seasons-collection.md) is implemented at `/collections/vivaldi-four-seasons/`, with one homepage card and all twelve movement links. Each public player has its own canonical URL and share card, and uses the current shared player UI. Lance authorized commit, push, deployment, and live verification; use [the hosting runbook](docs/hosting.md) to verify the latest release independently. Technical release checks do not replace remaining listening feedback.

## Run locally

From this project folder, with Node.js 22.16 or newer:

    node scripts/serve.mjs --port 8057

Open http://127.0.0.1:8057/. All fifteen players are under `/pieces/`; the feedback board is at `/feedback/`. The server supports audio byte ranges and uses the same feedback handler as Vercel. No package installation or frontend build is needed.

Feedback needs the three server variables in ignored `.env.local`; see [.env.example](.env.example) and [feedback setup](docs/feedback.md). Without them the music still works and feedback shows an unavailable message. The Python server (`python3 app/serve.py --port 8051`) remains available for static music-only work; it does not serve the feedback API.

## Check the current code

With Node.js and Python available:

    node app/verify_patterns.mjs
    node app/verify_runtime.mjs
    node app/verify_dynamics.mjs
    node app/verify_wakes.mjs
    node app/verify_burst.mjs
    node app/verify_visual_effects.mjs
    node app/verify_preferences.mjs
    node scripts/share-metadata.mjs --check
    node --test tests/feedback-api.test.cjs

The optional source-interpretation tests need the source-stage Python dependencies, including NumPy. Create a local environment before running them:

    python3 -m venv .venv
    .venv/bin/python -m pip install -r source/mendelssohn-octet/requirements.txt
    .venv/bin/python source/mendelssohn-octet/test_interpretation.py

The saved measurements are evidence from the original local Chrome checks, not automatic guarantees for a different device. See [the review](docs/code-review.md).

## Project layout

| Folder | Purpose |
| --- | --- |
| `app/` | Mosso homepage and shared player with dynamics, filaments, and ensemble bursts; prepared assets, verification scripts, and local server. |
| `app/tools/` | Offline browser asset preparation and export. |
| `source/mendelssohn-octet/` | Original LilyPond and MusicXML, timed events and alignment, human recording, engraving assets, Blender source and portraits, and original production scripts. |
| `source/mendelssohn-octet/finale/` | Complete-finale MusicXML, engraving, timed events, alignment and review evidence. The original excerpt assets remain separate regression fixtures. |
| `docs/` | Approved principles, next-session plan, code review, source credits, and migration evidence. |
| `archive/original-chat/` | Previous source versions and deliverables, including the video experiments. Local history; excluded from Git and future deployment. |
| `scratch/` | Local generated work; excluded from Git. |

The original chat folder is untouched. `archive/v9-before-scene/app/` is an independent copy of V9; its adjacent SHA-256 manifest covers the original app and music source. The retired scene experiment is preserved separately in `archive/scene-preview/`. Archived one-off scripts may reference old machine paths; they are historical records, not the current build procedure.

## Prepare browser assets

The prepared complete-finale assets are already in `app/assets/`, ready for listening review. Do not regenerate them just to run the player. To verify the independent exporter, generate into a separate directory:

    python3 app/tools/export_assets.py source/mendelssohn-octet/finale scratch/export app/assets/performance.m4a

This offline command needs NumPy, Pillow, CairoSVG, and FFmpeg, and currently uses macOS fonts. Source-stage requirements are recorded in `source/mendelssohn-octet/requirements.txt`. The recipe command in [adding a piece](docs/adding-a-piece.md) produces a separate runnable preview, musical review report, and verification results from the preserved sources. It keeps the active player unchanged. Alignment and export are reusable; the LilyPond importer remains a checked adapter for this edition, not an arbitrary-score importer.

## Git and hosting

The product is **Mosso**. The private repository is [ljonespwc/mosso](https://github.com/ljonespwc/mosso). The checkout remains at `/Users/lancejones/projects/scorelight` so this Codex workspace continues working.

The full Git history is retained, including excerpt baseline `a67f5a7` and complete-finale milestone `7fc4e30`. Original sources, recipes, and prepared assets for all four players are versioned. Local archives, scratch files, caches, and the Python environment remain ignored.

See [the hosting runbook](docs/hosting.md) for Vercel setup and verification. The Vercel project is `mosso`; pushes to `main` deploy to **playmosso.com**, while other branches receive previews. Local commits alone do not deploy. `node scripts/build-site.mjs` copies browser files from `app/` into ignored `dist/`, excluding source material, tools, and reports. Prepared music remains committed; hosting needs no offline engraving toolchain. The feedback board uses one Vercel Function and two Mosso-specific tables in the shared SweatReceipts Supabase project. Three server-only environment variables connect them; see [feedback setup](docs/feedback.md). Beehiiv handles newsletter signup separately.

## Continue next session

Start with [the movement completion plan](docs/movement-completion-plan.md): Lance's current priority is to finish the existing Octet, Beethoven Fifth, Mozart K.467, and Four Seasons before adding new compositions. It lists every missing movement and distinguishes complete musical coverage from development review.

Read [the next-conversation notes](docs/next-steps.md), [preparation workflow](docs/adding-a-piece.md), and [dynamics documentation](docs/dynamics.md) for the supporting workflow. Dynamics supplies the recording-energy glow; [the accepted visual effects](docs/visual-effects.md) describe the current score-driven artwork.

Dynamics preparation is offline and leaves the score and recording unchanged:

    python3 app/tools/prepare_energy.py

This command uses FFmpeg and Python's standard library. The player samples the prepared envelope against audio time. Missing optional energy data leaves the original playback and note effects usable.

The [new-chat starter prompt](docs/new-chat-prompt.md) explains how to open this folder in Codex and resume with the saved context.

Recordings and scores retain their existing attribution and licenses. Read [credits](docs/credits.md) before sharing or publishing.
