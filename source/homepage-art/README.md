# Mosso repertoire artwork — approved direction A

Lance selected **Instrument detail** on 3 October 2026 to replace the dense notation screenshots on all three homepage cards. This is the reference style for additional pieces.

The original PNGs live in [masters](masters/). [prompts.json](prompts.json) preserves each exact generation prompt, piece mapping, dimensions, image hash, exported asset path, and crop position. These files are part of the project, outside ignored scratch folders. The images were generated with the built-in Image Generation tool; they illustrate instruments and are not photographs of the featured performances.

## The visual style

- One instrument detail, one clear focal point: a bridge and strings, a bell rim, keys, or another recognisable material/form. Suggest the piece with an instrument actually in its ensemble; do not try to show the entire ensemble.
- Photorealistic editorial macro photography, close and tactile. Natural wood grain, subdued metal, polished black surfaces, soft selective focus, and believable instrument construction.
- A near-black charcoal environment, approximately `#101211`, with quiet edges. The original wide composition leaves about 60% dark negative space so it can be cropped for different card sizes.
- Restrained light: amber for wood, bronze for brass, ivory/silver with a faint mint reflection for piano. Material provides the colour. No rainbow lighting, heavy glow, bright white backgrounds, or large blown highlights.
- A wide original around **2.2:1**, approximately 1,860 × 845 pixels or larger. The important instrument detail must remain legible at roughly 540 × 245 pixels and survive a tighter crop.
- No text, notation, staff lines, logos, people, hands, sheet music, stage clutter, instrument collections, or collage. No decorative particles or abstract light ribbons: those belonged to other, unselected directions.

## Reusable generation prompt

Use the built-in image tool. Attach the closest approved master as a **style reference**, after inspecting it; the subject may change, but the lighting, restraint, texture, and dark background should remain consistent.

```text
Use case: photorealistic-natural.
Asset type: repertoire-card artwork for Mosso, a modern classical-music website on a charcoal #101211 background.
Piece: [COMPOSER — WORK — MOVEMENT].
Primary request: one photorealistic premium macro photograph of [ONE INSTRUMENT AND ITS RECOGNISABLE DETAIL]. A single clean graphic gesture, tactile and elegant, expressing [TWO OR THREE MOOD WORDS] through material, framing, and light.
Style reference: the attached approved Mosso Instrument detail image is a reference for photographic treatment, darkness, restrained lighting, and material quality. Do not copy its subject if a different instrument is requested.
Composition: a wide horizontal original, approximately 2.2:1. One focal detail with about 60% dark negative space and soft falloff at the edges. Keep the recognisable detail intact within a tighter 3:2 or 16:9 crop; avoid essential features touching the frame. Readable at thumbnail size.
Lighting and palette: precise low-key editorial studio lighting, natural [MATERIAL], restrained [MATERIAL-APPROPRIATE HIGHLIGHT], optional very faint mint reflection, near-black charcoal #101211 shadows. Soft selective focus; no bright white areas or overpowering glare.
Constraints: one instrument only, physically plausible construction. No text, typography, musical notation, staff lines, clefs, UI, logos, watermarks, people, hands, stage, sheet music, extra instruments, collage, grids, particles, smoke, neon, or exaggerated bloom. This is an instrument illustration, not a documentary photograph of the featured performance.
```

For another string piece, vary the crop or detail instead of adding more instruments. For a concerto, start with the solo instrument. For orchestral works, choose a recognisable instrument or material that suits the piece; avoid implying the artwork documents the recording.

## Images and current placement

| Piece | Original | Web asset in `app/images/` | CSS focal position |
| --- | --- | --- | --- |
| Mendelssohn Octet, Finale | [Violin](masters/mendelssohn-octet.png) | `mendelssohn-octet-art.webp` | `15% 50%` |
| Beethoven Symphony No. 5, I | [French horn](masters/beethoven-symphony-5.png) | `beethoven-symphony-5-art.webp` | `80% 50%` |
| Mozart Piano Concerto No. 21, II | [Grand piano](masters/mozart-piano-concerto-21.png) | `mozart-piano-concerto-21-art.webp` | `80% 50%` |
| Vivaldi Summer, III | [Violin scroll](masters/vivaldi-summer.png) | `vivaldi-summer-art.webp` | `80% 50%` |
| Dvořák Symphony No. 9, IV (local review) | [Trombone](masters/dvorak-symphony-9.png) | `dvorak-symphony-9-art.webp` | `80% 50%` |

Vivaldi extends the selected style with a carved violin scroll and pegbox. Its generation used the approved Octet master as a style reference, keeping the same restrained light while choosing a distinct violin detail.

Dvořák adds a trombone bell and straight slide, using the approved Beethoven master for style and the revised trombone portrait for instrument identity. The 1,860 × 846 original and exact prompt are preserved; its 91 KB WebP is included in Lance’s 5 October release approval.

The web copies preserve the approved composition and colour at original dimensions, exported as WebP at quality 91, method 6. Trimming is reversible: `object-fit: cover` and a per-subject `object-position` fill the card's artwork panel. Desktop artwork follows the text panel's height; mobile artwork uses a 16:9 frame. Keep the focus on the bridge, bell rim, or keys when choosing a new crop.

## Adding another piece

1. Confirm the work and instrument against the project's actual piece details.
2. Generate one new image using the template and a relevant approved master. Inspect instrument construction and judge the result at card size.
3. Save the selected original under `masters/`, and append the exact final prompt and provenance to `prompts.json`. Preserve the originals; export a separate WebP into `app/images/`.
4. Use the existing homepage card structure and adjust its image focal position as needed. Give the image a concise description of what it shows. Do not label generated artwork as a score screenshot or a photograph of the performance.
5. Check desktop and narrow mobile crops, image loading, and the card's existing destination. Keep this work separate from player and score changes.
