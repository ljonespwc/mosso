# Next conversation

Updated 2 October 2026 after acceptance of the player UI and the first local Git baseline.

## Accepted direction

Keep the V9 player and its five note effects, with **dynamics as the only added scene effect**. Preserve readable scrolling notation, fixed instrument portraits, visual focus, and the full human recording.

Ensemble texture, theme handoffs, and phrase arcs were tried and rejected in their current form. Their code and data have been removed from the active app. The scene preview panel, “Try a moment” buttons, and All instruments button are also gone. Row focus clears by clicking the selected row again or pressing Escape outside fullscreen. About this performance and the other existing playback controls remain.

The broad recording-energy glow keeps the appearance Lance reviewed. See [dynamics](dynamics.md) for its inputs and limits.

## Resume here

1. Check the current player at http://127.0.0.1:8051/. From the project root, `python3 app/serve.py --port 8051` starts it if needed.
2. Preserve the accepted cleaner UI: piece title as the main heading, composer above, recording credit below the score, and one progress/time/bar display in the transport. The old tagline, upper-right summary, entered-voice counter, duplicate progress/bar displays, fast-passage shortcut, and visible focus instructions are gone. About this performance and all its content remain. Lance is considering a future plaque or information box for the work, composer, and performance; discuss that before building it.
3. Preserve the accepted note effects and sidebar. Lance accepted the larger blooms and repeat releases before requesting this cleanup. The two large blooms occur at 0:16.40 and 0:20.02; grouped repeat releases occur around 0:23.88 and 0:27.28. Portraits remain grayscale at rest and naturally coloured while playing, with brief-gap smoothing and no sidebar lines. Instrument-specific styles remain a discussion topic, not an implemented feature.
4. Preserve this simpler baseline while considering ideas. Do not automatically resume the rejected effects, synthesized audio, separation, or the former four-layer plan.

The earlier plan and scene experiment are preserved in `archive/scene-preview/`; the original V9 app remains in `archive/v9-before-scene/app/`. Neither archive is the working source.

The 12/15-part benchmarks remain synthetic workload evidence, not proof of arbitrary-score ingestion or real long-recording playback. Preparing a different score and aligning its human performance remain separate work. No deployment or scheduled continuation is authorized.
