# Next conversation

Updated 3 October 2026 for the completion-first repertoire direction.

Hosting update, 3 October 2026: Lance subsequently authorized and completed private GitHub/Vercel setup at playmosso.com. See `hosting.md`. This supersedes the older no-deployment statements below for that setup; future publication still follows the current request. All four existing players are now committed under `app/` and served from one origin.

## Current priority

**Complete the works already started before adding new compositions.** Lance's durable checklist is [the movement completion plan](movement-completion-plan.md): every movement of the Mendelssohn Octet, Beethoven's Fifth, Mozart K.467, and the complete Four Seasons cycle, with built/missing status and continuation links. Four complete movements are built; 19 remain. Summer I and II are the recommended next milestone. This documentation request does not start those builds. Moonlight, Berlioz, and other new-work candidates are deferred unless Lance changes direction.

Summer III is built in `scratch/vivaldi-preview-v7/`; read [its review](../source/vivaldi-summer/REVIEW.md) and collect Lance's listening feedback. “Preview” describes development review, not an excerpt or limited recording.

## Existing movement and UI review notes

Review the complete **Mozart K.467 Andante** preview following Lance's approval and correction that every wind player must remain separate. See `source/mozart-piano-concerto-21/README.md` and `scratch/mozart-preview-v5/review.md`. Intended port: 8055. There are 13 instruments and 14 staves; only the piano shares one label/portrait across two staves. Keep fit-all, visual-only focus and human audio. Review the piano entrance, edition differences, weak timing passages and ending before promotion. Preserve both existing pieces and homepage experiments.

Lance has now selected **Beethoven's Fifth, first movement** as the second-piece test. Continue from `source/beethoven-symphony-5/README.md` and the generated `scratch/beethoven-preview-v4/review.json`. The next review is the separate 18-part, complete-recording preview: timing, repeat/cadenza handling, readability, portraits, and the explicit notation-review items. Keep Mendelssohn and the homepage experiments intact. The local checkpoint is authorized; publication and further integration remain separate decisions.

The player offers eleven backgrounds behind the moving score. On 3 October Lance selected Wispy blue sky, Soft cumulus, Overcast, Gathering storm, and Moonlit night alongside the six existing scenes. The picture button next to fullscreen opens No background first, followed by skies, lakes, theatres, and abstract light, with the same Image strength slider. Scenery remains visible under the clefs, with a short fade before the instrument names; the sidebar and surrounding UI keep their dark surfaces. All eleven verified 4K source masters are in `source/backgrounds/`; their optimized WebP copies load individually on selection or restoration. All four player pages have the same choices. Browser storage remembers background selections separately for each piece; volume/mute and Image strength remain shared. Lance accepted the local tests and authorized commit, push, and production release. Until a visitor explicitly chooses a background, the piece defaults are Wispy blue sky (Mendelssohn), Moonlit night (Beethoven), Blue-hour lake (Mozart), and Gathering storm (Vivaldi). Displaying a default does not save it; explicit choices, including No background, take precedence only for that piece. On 4 October Lance requested this per-piece behavior; the old shared background override is now ignored. This latest change is local and awaits review/release. Keep every existing scene until he requests culling.

Lance asked to complete the score and timing before adding more visuals. He explicitly chose the complete fourth movement first, rather than all four movements. The local player now covers all 429 bars and the full 6:17 recording. He subsequently authorized checkpointing the finale and building the preparation workflow. No specific timing correction has been supplied.

The accepted 46-second player remains preserved in Git baseline `a67f5a7`. The full finale is saved in commit `7fc4e30`; its source, recipe, and evidence are in `source/mendelssohn-octet/finale/`. The original excerpt source remains a regression fixture. Read `docs/adding-a-piece.md` for the repeatable preparation command, checks, and limits.

## Resume here

1. Check Git status and the local homepage at http://127.0.0.1:8051/, then follow its listing to `/player.html`. Continue player work in `app/player.html`; `app/index.html` and `app/home.css` now own the separately requested entry page. The recipe command creates a separate preview on port 8054 when started; verify current process and Git state before assuming a preview is still running.
2. Review timing and notation across the whole movement, especially grace notes, trills, alternating tremolos, sparse passages, and the natural ending. Automated alignment and independent acoustic checks are evidence, not exact tracking of every instrument. Keep reviewed timing corrections in the alignment inputs rather than hard-coding visual triggers.
3. Use the movement completion plan to choose the next missing movement within the existing works. Reuse preparation and verification, improving import support only when the selected score requires it. Update the checklist after each completed build and listening review. Do not treat the older library-size target as permission to add unchosen works or redesign library navigation.
4. Preserve the accepted UI, note effects, grayscale/colour portrait activity, and visual-only focus. Review the new information panel and shared typography/colours with Lance. Instrument-specific styling remains a discussion topic.

## Accepted visual direction

V9's five note effects plus dynamics. Ensemble texture, theme handoffs, and phrase arcs were reviewed and rejected; their experiment remains archived. Keep the human recording, readable scrolling notation, fixed portraits, volume, fullscreen, one timeline/bar counter, and the complete source/recording disclosure inside About the piece. No new visual effects were introduced for the complete finale.

The 12/15-part benchmarks remain synthetic. This new eight-part, full-recording test adds real duration evidence but does not prove arbitrary-score ingestion, arbitrary instrument support, or performance on every device. No deployment, external publication, or scheduled continuation is authorized.
