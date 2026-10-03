# Mosso background masters

These are the canonical 4K source images, generated on 2 October 2026. All six are **3840 × 2160 RGB PNGs** returned directly by the OpenAI Image API (`gpt-image-2`, high quality). No local enlargement or sharpening was applied.

| Master | Direction |
| --- | --- |
| [Amber auditorium](masters/01-opera-amber.png) | Warm gold balconies and a closed burgundy curtain |
| [Midnight theatre](masters/02-opera-midnight.png) | A dark blue theatre with restrained warm lights |
| [Blue-hour lake](masters/03-lake-blue-hour.png) | Cool mountains, mist, and still water |
| [Lake at first light](masters/04-lake-first-light.png) | Forested hills with warm light at the horizon |
| [Velvet light](masters/05-light-velvet.png) | Broad amber, rose, and violet forms |
| [Northern light](masters/06-light-mint-indigo.png) | Mint and indigo atmospheric forms |

Each edit attached its original 1672 × 941 generated image, preserved in `references/`. The originals were created with the built-in Image Generation tool; no stock photography or real-venue reference was used. The API edits closely retain their composition but reinterpret some fine details and contrast. They are generative recreations, not pixel-identical enlargements.

`prompts/` contains the exact 4K edit prompts. `manifest.json` records the originals' generation prompts, file paths, dimensions, byte sizes, and SHA-256 hashes. The first amber master is the accepted pilot result, copied unchanged; it was not generated again with the other five.

Keep the PNG masters unchanged. Derive browser assets from them and preserve their dimensions unless a deliberately smaller delivery version is needed. All six are available in the player through `app/backgrounds/*.webp`, encoded at quality 88 with Pillow/WebP method 6, retaining all 3840 × 2160 pixels. The six delivery files total about 2.7 MB, and each downloads only when selected. The selector keeps the latest choice and strength during playback; reloading starts at No background.

The dark overlay belongs to the player, not these source images. Lance selected a **score-only** treatment, refined to keep the image visible beneath the clefs and fade it out quickly toward the left before it reaches the instrument names. It ends before the recording credits; portraits and names stay on the original dark background. Notes, staff lines, labels, and effects are separate from the environment artwork. No API keys belong in this folder or in the browser application.
