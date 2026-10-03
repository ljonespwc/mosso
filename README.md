# Mosso

A browser-based music visualization built around a real performance and its score. Instrument lanes scroll continuously, notes illuminate as they sound, and five score-derived effects reveal patterns in the music. Selecting an instrument focuses its visuals while the full ensemble recording continues.

The current piece is the complete finale of Mendelssohn's Octet: **429 bars and 6:17 of the human performance**. It retains the accepted **V9 plus dynamics** presentation: five note effects with a broad glow following the recording's overall energy. Lance requested the full finale before further visual work, with reusable preparation for a future library of 20 pieces. **Start with [HANDOFF.md](HANDOFF.md)** when opening a new Codex chat.

The player has six optional backgrounds: use the picture button beside fullscreen to choose either auditorium, either lake, or one of two abstract light scenes, then adjust **Image strength**. Scenery sits behind the notation and clefs, fading out before the instrument names. **No background** restores the accepted dark view and remains the default. Six canonical 4K background masters and their provenance are in [source/backgrounds](source/backgrounds/README.md).

## Run locally

From this project folder:

    python3 app/serve.py

The homepage opens at http://127.0.0.1:8050/; its piece listing links to the existing finale player at `/player.html`. If that port is still occupied by the original chat's preview, use:

    python3 app/serve.py --port 8051

No JavaScript installation or build step is required. Python's standard library serves the static player with byte-range audio support.

## Check the current code

With Node.js and Python available:

    node app/verify_patterns.mjs
    node app/verify_runtime.mjs
    node app/verify_dynamics.mjs

The optional source-interpretation tests need the source-stage Python dependencies, including NumPy. Create a local environment before running them:

    python3 -m venv .venv
    .venv/bin/python -m pip install -r source/mendelssohn-octet/requirements.txt
    .venv/bin/python source/mendelssohn-octet/test_interpretation.py

The saved measurements are evidence from the original local Chrome checks, not automatic guarantees for a different device. See [the review](docs/code-review.md).

## Project layout

| Folder | Purpose |
| --- | --- |
| `app/` | Mosso homepage and active V9 player with dynamics, prepared assets, verification scripts, and local server. |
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

## Git and future hosting

The product, Codex project label, and local Git description are **Mosso**. The checkout remains at `/Users/lancejones/projects/scorelight` by Lance's choice so this Codex workspace continues working. There is no remote repository to rename.

The accepted excerpt player is saved in baseline commit `a67f5a7` on `main`, including the application, prepared playback assets, original score source, and documentation. The complete-finale implementation is saved in milestone commit `7fc4e30`. Local archives, scratch files, caches, and the Python environment are intentionally ignored. No remote is configured, and nothing has been pushed or deployed.

The browser is static HTML, CSS, JavaScript modules, images, JSON, and audio. `app/` is the intended site directory for eventual Vercel hosting. The Python server is only a local preview tool. No Vercel project has been linked or configured; deployment is separate work.

## Continue next session

Read [the next-conversation notes](docs/next-steps.md), [preparation workflow](docs/adding-a-piece.md), and [dynamics documentation](docs/dynamics.md). Review the complete finale before more visual work. Dynamics remains the only retained scene addition. Discuss the next score and future library navigation before building them.

Dynamics preparation is offline and leaves the score and recording unchanged:

    python3 app/tools/prepare_energy.py

This command uses FFmpeg and Python's standard library. The player samples the prepared envelope against audio time. Missing optional energy data leaves the original playback and note effects usable.

The [new-chat starter prompt](docs/new-chat-prompt.md) explains how to open this folder in Codex and resume with the saved context.

Recordings and scores retain their existing attribution and licenses. Read [credits](docs/credits.md) before sharing or publishing.
