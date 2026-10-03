# Next conversation

Updated 2 October 2026 for the six optional backgrounds, following the saved homepage and listening-panel checkpoint.

## Current priority

Review the six backgrounds behind the moving score. The picture button next to fullscreen opens No background, all six scenes, and an Image strength slider. Lance refined the scenery to remain visible under the clefs, with a short fade to the left before it reaches the instrument names; the instrument sidebar and surrounding UI keep their dark surfaces. All six verified 4K source masters are in `source/backgrounds/`; their optimized WebP copies are loaded individually on selection. Lance liked the amber pilot and authorized the complete chooser. No deployment is authorized.

Lance asked to complete the score and timing before adding more visuals. He explicitly chose the complete fourth movement first, rather than all four movements. The local player now covers all 429 bars and the full 6:17 recording. He subsequently authorized checkpointing the finale and building the preparation workflow. No specific timing correction has been supplied.

The accepted 46-second player remains preserved in Git baseline `a67f5a7`. The full finale is saved in commit `7fc4e30`; its source, recipe, and evidence are in `source/mendelssohn-octet/finale/`. The original excerpt source remains a regression fixture. Read `docs/adding-a-piece.md` for the repeatable preparation command, checks, and limits.

## Resume here

1. Check Git status and the local homepage at http://127.0.0.1:8051/, then follow its listing to `/player.html`. Continue player work in `app/player.html`; `app/index.html` and `app/home.css` now own the separately requested entry page. The recipe command creates a separate preview on port 8054 when started; verify current process and Git state before assuming a preview is still running.
2. Review timing and notation across the whole movement, especially grace notes, trills, alternating tremolos, sparse passages, and the natural ending. Automated alignment and independent acoustic checks are evidence, not exact tracking of every instrument. Keep reviewed timing corrections in the alignment inputs rather than hard-coding visual triggers.
3. Finish the UI, then choose a contrasting second piece with a complete score and a usable human recording. Lance wants roughly 20 pieces over the next couple of weeks. Reuse preparation and verification, improving import support when a real source requires it. The explicitly requested homepage now contains the approved Balanced Mosso header and a single finale listing. Do not infer authorization to select and ingest 19 unchosen works or add further library features.
4. Preserve the accepted UI, note effects, grayscale/colour portrait activity, and visual-only focus. Review the new information panel and shared typography/colours with Lance. Instrument-specific styling remains a discussion topic.

## Accepted visual direction

V9's five note effects plus dynamics. Ensemble texture, theme handoffs, and phrase arcs were reviewed and rejected; their experiment remains archived. Keep the human recording, readable scrolling notation, fixed portraits, volume, fullscreen, one timeline/bar counter, and the complete source/recording disclosure inside About the piece. No new visual effects were introduced for the complete finale.

The 12/15-part benchmarks remain synthetic. This new eight-part, full-recording test adds real duration evidence but does not prove arbitrary-score ingestion, arbitrary instrument support, or performance on every device. No deployment, external publication, or scheduled continuation is authorized.
