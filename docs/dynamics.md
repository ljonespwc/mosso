# Dynamics retained after review

On 2 October 2026, Lance chose to keep dynamics alongside the five V9 note effects and remove ensemble texture, theme handoffs, and phrase arcs. The scene controls, “Try a moment” shortcuts, and All instruments button were removed. Playback controls, row focus, the fast-passage shortcut, and About this performance remain.

The broad blue/gold glow follows the unchanged recording's smoothed overall energy. Its appearance and strength are the same as the reviewed Dynamics layer at 100% Presence. It is always enabled when valid energy data is available. It represents the full ensemble; focus reduces the glow rather than implying solo loudness. Reduced motion fixes the glow's size while retaining its gradual brightness changes.

`app/dynamics.mjs` samples absolute audio time and draws three glows using two cached gradient sprites. It does no score interpretation or live audio analysis. Missing or invalid energy data leaves the underlying player usable. Pausing and seeking use the existing audio clock without accumulated animation state.

`app/tools/prepare_energy.py` prepares `app/assets/energy.json` offline with FFmpeg and Python's standard library: mono RMS every 50 ms, log-energy calibration against the scored passage's 5th/95th percentiles, then 320 ms attack and 650 ms release smoothing. Calibration excludes the lead-in and closing fade. The JSON records the audio SHA-256 and preparation method. This is an energy proxy, not a measure of expression or individual instrument loudness.

Run from the project root:

    node app/verify_patterns.mjs
    node app/verify_runtime.mjs
    node app/verify_dynamics.mjs

The original notation, score events, images, and human recording remain unchanged. V9 is preserved in `archive/v9-before-scene/app/`. Retired scene code, annotations, research fixture, and historical review reports are in `archive/scene-preview/`, outside the active app. They are historical material, not the current plan or runtime dependencies.
