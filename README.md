# Scorelight

A browser-based music visualization built around a real performance and its score. Instrument lanes scroll continuously, notes illuminate as they sound, and five score-derived effects reveal patterns in the music. Selecting an instrument focuses its visuals while the full ensemble recording continues.

The current piece is an excerpt from the finale of Mendelssohn's Octet. The accepted direction is **V9 plus dynamics**: five note effects with a broad glow following the recording's overall energy. Lance reviewed the four-layer experiment and chose dynamics alone. **Start with [HANDOFF.md](HANDOFF.md)** when opening a new Codex chat.

## Run locally

From this project folder:

    python3 app/serve.py

The player opens at http://127.0.0.1:8050/. If that port is still occupied by the original chat's preview, use:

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
| `app/` | Active V9 player with dynamics, prepared assets, verification scripts, and local server. |
| `app/tools/` | Offline browser asset preparation and export. |
| `source/mendelssohn-octet/` | Original LilyPond and MusicXML, timed events and alignment, human recording, engraving assets, Blender source and portraits, and original production scripts. |
| `docs/` | Approved principles, next-session plan, code review, source credits, and migration evidence. |
| `archive/original-chat/` | Previous source versions and deliverables, including the video experiments. Local history; excluded from Git and future deployment. |
| `scratch/` | Local generated work; excluded from Git. |

The original chat folder is untouched. `archive/v9-before-scene/app/` is an independent copy of V9; its adjacent SHA-256 manifest covers the original app and music source. The retired scene experiment is preserved separately in `archive/scene-preview/`. Archived one-off scripts may reference old machine paths; they are historical records, not the current build procedure.

## Prepare browser assets

The accepted assets are already in `app/assets/`. Do not regenerate them just to run the player. To verify the independent exporter, generate into a separate directory:

    python3 app/tools/export_assets.py source/mendelssohn-octet scratch/export app/assets/performance.m4a

This offline command needs NumPy, Pillow, and CairoSVG and currently uses macOS fonts. Source-stage requirements are recorded in `source/mendelssohn-octet/requirements.txt`. Preparing a new recording can additionally require FFmpeg. Score import and performance alignment remain piece-specific; this is not an arbitrary-score importer.

## Git and future hosting

The accepted player is saved as the first local baseline commit on `main`, including the application, prepared playback assets, original score source, and documentation. Local archives, scratch files, caches, and the Python environment are intentionally ignored. No remote is configured, and nothing has been pushed or deployed.

The browser is static HTML, CSS, JavaScript modules, images, JSON, and audio. `app/` is the intended site directory for eventual Vercel hosting. The Python server is only a local preview tool. No Vercel project has been linked or configured; deployment is separate work.

## Continue next session

Read [the next-conversation notes](docs/next-steps.md) and [dynamics documentation](docs/dynamics.md). Lance chose to retain dynamics and remove the other three scene layers and their review controls. Discuss what comes next before building further features.

Dynamics preparation is offline and leaves the score and recording unchanged:

    python3 app/tools/prepare_energy.py

This command uses FFmpeg and Python's standard library. The player samples the prepared envelope against audio time. Missing optional energy data leaves the original playback and note effects usable.

The [new-chat starter prompt](docs/new-chat-prompt.md) explains how to open this folder in Codex and resume with the saved context.

Recordings and scores retain their existing attribution and licenses. Read [credits](docs/credits.md) before sharing or publishing.
