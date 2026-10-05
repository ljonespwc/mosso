# Mosso background masters

These are the canonical 4K source images, generated on 2–3 October 2026. All eleven are **3840 × 2160 RGB PNGs** returned directly by the OpenAI Image API (`gpt-image-2`, high quality). No local enlargement or sharpening was applied.

| Master | Direction |
| --- | --- |
| [Amber auditorium](masters/01-opera-amber.png) | Warm gold balconies and a closed burgundy curtain |
| [Midnight theatre](masters/02-opera-midnight.png) | A dark blue theatre with restrained warm lights |
| [Blue-hour lake](masters/03-lake-blue-hour.png) | Cool mountains, mist, and still water |
| [Lake at first light](masters/04-lake-first-light.png) | Forested hills with warm light at the horizon |
| [Velvet light](masters/05-light-velvet.png) | Broad amber, rose, and violet forms |
| [Northern light](masters/06-light-mint-indigo.png) | Mint and indigo atmospheric forms |
| [Wispy blue sky](masters/07-sky-wispy.png) | Open blue sky with sparse high cloud |
| [Soft cumulus](masters/08-sky-cumulus.png) | Broad white clouds framing clear blue sky |
| [Overcast](masters/09-sky-overcast.png) | Soft layers of grey cloud |
| [Gathering storm](masters/10-sky-storm.png) | Deep storm clouds with restrained distant light |
| [Moonlit night](masters/11-sky-moonlit.png) | Indigo sky with a small moon near the corner |

Each edit attached its original 1672 × 941 generated image, preserved in `references/`. The originals were created with the built-in Image Generation tool; no stock photography or real-venue reference was used. The API edits closely retain their composition but reinterpret some fine details and contrast. They are generative recreations, not pixel-identical enlargements.

`prompts/` contains the exact 4K edit prompts. `manifest.json` records the originals' generation prompts, file paths, dimensions, byte sizes, and SHA-256 hashes. The first amber master is the accepted pilot result, copied unchanged; it was not generated again with the other five.

Keep the PNG masters unchanged. Derive browser assets from them and preserve their dimensions unless a deliberately smaller delivery version is needed. All eleven are available in the player through `app/backgrounds/*.webp`, encoded at quality 88 with Pillow/WebP method 6, retaining all 3840 × 2160 pixels. The delivery files total about 3.8 MB, and each downloads only when selected, restored from the saved browser preference, or displayed as a piece’s default. The selector remembers each piece’s scene choice separately across reloads, including No background; image strength remains shared. Without an explicit saved background, Mendelssohn starts with Wispy blue sky, Beethoven with Moonlit night, Mozart with Blue-hour lake, and Vivaldi with Gathering storm. Defaults are not saved as preferences; an explicit selection, including No background, overrides only that piece’s default. The 5 October local assignments for all twelve Vivaldi movements and Dvořák are recorded in [the selected defaults](../../docs/background-recommendations.md). Image strength starts at 38% or the saved level; an unavailable saved scene leaves the score usable on its original dark backdrop.

On 3 October Lance selected sky study images 1, 2, 3, 4, and 6 for local integration and subsequently approved their production release with the saved browser preferences. Their API masters, original references, and exact prompts are preserved here as assets 07–11. Fog and Quiet starlight remain unselected studies in `scratch/mood-sky-review/`. The picker order is No background; the five skies from daylight through moonlight; the two lakes from first light to blue hour; the two theatres; then the abstract light scenes. Every existing option remains available, and all four player pages use this order and the same Image strength control.

The dark overlay belongs to the player, not these source images. Lance selected a **score-only** treatment, refined to keep the image visible beneath the clefs and fade it out quickly toward the left before it reaches the instrument names. It ends before the recording credits; portraits and names stay on the original dark background. Notes, staff lines, labels, and effects are separate from the environment artwork. No API keys belong in this folder or in the browser application.
