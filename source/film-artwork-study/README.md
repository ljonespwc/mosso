# Film artwork review — 5 October 2026

Lance selected the following artwork on 5 October 2026. It is now integrated into the local homepage and three packaged players, with image-only share cards. Lance subsequently authorized the combined film-player commit, push, and production deployment. See the root handoff for the current release scope.

| Piece | Selected homepage/share artwork | Default player background | Local player |
| --- | --- | --- | --- |
| Superman | C1 — Scarlet and sky | B2 — The crystal sanctuary | http://127.0.0.1:8057/pieces/superman-march/ |
| E.T. | C2 — Glowing fingertips | B1 — Forest clearing | http://127.0.0.1:8057/pieces/et-flying-theme/ |
| Test Drive | C3 — Dragon and hand | B1 — The island kingdom | http://127.0.0.1:8057/pieces/test-drive/ |

The exact selections are in `selected.json`. `selected-exports.json` records native-size WebP encoding and source/output hashes. Homepage art lives under `app/images/`, backgrounds under `app/backgrounds/`, and 1200 × 630 image-only share crops under `app/images/share/`. The original PNGs remain unchanged. Share images contain no logo, title, caption, or other baked-in text; page metadata supplies the preview details, with each platform controlling its presentation.

The main homepage is http://127.0.0.1:8057/. Each selected scene is included in its player's picker and preparation recipe. The shared unsaved strength default is now 15%; saved visitor preferences are preserved. Integration changes no score, timing, recording, or portrait assets. Musical listening acceptance remains separate from visual selection.

Only the six selected image masters and their provenance are included in this release. Unselected alternatives and the comparison gallery remain local study material.

## Review

Open `http://127.0.0.1:8062/artwork/` while the existing film-listening review server is running. Its `artwork` symlink points here. The gallery retains three card options and two backgrounds per film, starts with the chosen cards, and links to the integrated players. Its adjustable dark-overlay study is illustrative; the actual player uses the shared score-background treatment.

All 15 PNGs were generated using the built-in `image_gen` tool. Masters were copied without alteration. Exact final prompts and initial directions are in `prompts.json`; original generation paths, SHA-256 hashes, and pixel dimensions are in `outputs.json`.

Cards are 1254 × 1254. Backgrounds are 1672 × 941, except E.T. B1 at 1672 × 940. These are native review outputs, not upscaled or 4K masters. No claim about publication rights is made by this study.

The image tool rejected the direct Superman emblem/character concepts and direct Toothless portrait with `moderation_blocked`, category `other`, at output. The alternatives are materially different concepts: original cape fabric, city and crystal environments, and an original sapphire dragon with copper horns and amber eyes. The dragon is not represented as Toothless. E.T. concepts completed successfully.

## Historical initial recommendations

| Piece | Card | Background |
| --- | --- | --- |
| Superman | C1 — Scarlet and sky | B2 — The crystal sanctuary |
| E.T. | C1 — Across the moon | B2 — One last ride home |
| Test Drive | C1 — The sapphire dragon | B1 — The island kingdom |

These initial recommendations were superseded by Lance's selections above. The gallery's comparison controls do not change the actual homepage or player defaults.

## Original generation verification

- All 15 copied masters match their recorded SHA-256 hashes and return HTTP 200 from the local gallery.
- Browser verified all images loaded, all three film switches, card-image selection and expanded homepage context, and the overlay slider updating CSS opacity from 0 to 0.85 and back.
- No browser console errors observed; desktop document width matches the viewport without horizontal overflow.
- Browser screenshots: `review-superman.png`, `review-et.png`, and `review-dragon.png`.
- This initial generation stage did not edit runtime, score, timing, homepage, or existing player files. The later integration is documented above, with verification evidence in ignored `scratch/film-artwork-integration/`.
