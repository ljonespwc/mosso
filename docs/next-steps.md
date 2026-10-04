# Next conversation

Updated 4 October 2026 for the authorized Four Seasons collection release.

Hosting update, 3 October 2026: Lance subsequently authorized and completed private GitHub/Vercel setup at playmosso.com. See `hosting.md`. This supersedes the older no-deployment statements below for that setup; future publication still follows the current request. All four existing players are now committed under `app/` and served from one origin.

## Current priority

**Complete the works already started before adding new compositions.** Lance's durable checklist is [the movement completion plan](movement-completion-plan.md). Fifteen complete movements are built; eight remain across Mendelssohn, Beethoven, and Mozart. All twelve Four Seasons movements are built, with eleven new players approved for public release and remaining listening feedback. Use [the local review guide](four-seasons-local-review.md) and `source/four-seasons-review.json` for the final builds. Moonlight, Berlioz, and other new-work candidates remain deferred unless Lance changes direction.

The UI and source checkpoints are committed and pushed. The selected collection page is implemented with one homepage card and all twelve movements grouped by season. Lance subsequently authorized committing, pushing, deploying, and verifying it on Vercel. Canonical URLs and share cards are prepared for the new public routes. The current homepage logo/hero and shared player controls are preserved. See [the implementation and release checklist](four-seasons-collection.md), root `design-qa.md`, and evidence in ignored `scratch/collection-build/` and `scratch/collection-release/`. Public entry: https://playmosso.com/collections/vivaldi-four-seasons/. Verify current deployment status before describing it as live. The original listening-review hub on 8060 remains available.

Older movement/UI notes below are historical checkpoints; the current release authorization above supersedes their local-only boundaries.

## Existing movement and UI review notes

Review the complete **Mozart K.467 Andante** preview following Lance's approval and correction that every wind player must remain separate. See `source/mozart-piano-concerto-21/README.md` and `scratch/mozart-preview-v5/review.md`. Intended port: 8055. There are 13 instruments and 14 staves; only the piano shares one label/portrait across two staves. Keep fit-all, visual-only focus and human audio. Review the piano entrance, edition differences, weak timing passages and ending before promotion. Preserve both existing pieces and homepage experiments.

Lance has now selected **Beethoven's Fifth, first movement** as the second-piece test. Continue from `source/beethoven-symphony-5/README.md` and the generated `scratch/beethoven-preview-v4/review.json`. The next review is the separate 18-part, complete-recording preview: timing, repeat/cadenza handling, readability, portraits, and the explicit notation-review items. Keep Mendelssohn and the homepage experiments intact. The local checkpoint is authorized; publication and further integration remain separate decisions.

The player offers eleven backgrounds behind the moving score. On 3 October Lance selected Wispy blue sky, Soft cumulus, Overcast, Gathering storm, and Moonlit night alongside the six existing scenes. The picture button next to fullscreen opens No background first, followed by skies, lakes, theatres, and abstract light, with the same Image strength slider. Scenery remains visible under the clefs, with a short fade before the instrument names; the sidebar and surrounding UI keep their dark surfaces. All eleven verified 4K source masters are in `source/backgrounds/`; their optimized WebP copies load individually on selection or restoration. All four player pages have the same choices. Browser storage remembers background selections separately for each piece; volume/mute and Image strength remain shared. Lance accepted the local tests and authorized commit, push, and production release. Until a visitor explicitly chooses a background, the piece defaults are Wispy blue sky (Mendelssohn), Moonlit night (Beethoven), Blue-hour lake (Mozart), and Gathering storm (Vivaldi). Displaying a default does not save it; explicit choices, including No background, take precedence only for that piece. On 4 October Lance requested this per-piece behavior; the old shared background override is now ignored. This latest change is local and awaits review/release. Keep every existing scene until he requests culling.

Lance asked to complete the score and timing before adding more visuals. He explicitly chose the complete fourth movement first, rather than all four movements. The local player now covers all 429 bars and the full 6:17 recording. He subsequently authorized checkpointing the finale and building the preparation workflow. No specific timing correction has been supplied.

The accepted 46-second player remains preserved in Git baseline `a67f5a7`. The full finale is saved in commit `7fc4e30`; its source, recipe, and evidence are in `source/mendelssohn-octet/finale/`. The original excerpt source remains a regression fixture. Read `docs/adding-a-piece.md` for the repeatable preparation command, checks, and limits.

## Resume here

1. Check Git status, `HANDOFF.md`, and the current runtime. Homepage files are `app/index.html`, `app/home.css`, and `app/home-motion.css`; existing players are `app/pieces/*/index.html`, sharing the root app runtime/styles. The old `/player.html` is a redirect. Use `node scripts/serve.mjs --port 8057` for the full app and the review guide for the separate Four Seasons hub. Verify listeners before starting another server. Prepared previews are UI snapshots; use the documented `--refresh-player` option when bringing later UI changes into them.
2. Review timing and notation across the whole movement, especially grace notes, trills, alternating tremolos, sparse passages, and the natural ending. Automated alignment and independent acoustic checks are evidence, not exact tracking of every instrument. Keep reviewed timing corrections in the alignment inputs rather than hard-coding visual triggers.
3. Use the movement completion plan to choose the next missing movement within the existing works. Reuse preparation and verification, improving import support only when the selected score requires it. Update the checklist after each completed build and listening review. Do not treat the older library-size target as permission to add unchosen works or redesign library navigation.
4. Preserve the accepted UI, note effects, grayscale/colour portrait activity, and visual-only focus. Review the new information panel and shared typography/colours with Lance. Instrument-specific styling remains a discussion topic.

## Accepted visual direction

V9's five note effects plus dynamics. Ensemble texture, theme handoffs, and phrase arcs were reviewed and rejected; their experiment remains archived. Keep the human recording, readable scrolling notation, fixed portraits, volume, fullscreen, one timeline/bar counter, and the complete source/recording disclosure inside About the piece. No new visual effects were introduced for the complete finale.

The 12/15-part benchmarks remain synthetic; use the concrete prepared scores and their review evidence for current coverage. The latest 4 October request authorizes the complete Four Seasons collection release. No scheduled continuation or additional repertoire import is authorized.
