# Selected background defaults: Dvořák and The Four Seasons

5 October 2026. **Assigned and approved for production release.** Lance selected Amber auditorium for Dvořák, accepted every recommended Vivaldi default below, and authorized commit/push/deployment on 5 October 2026. Verify the resulting production deployment independently; release evidence is in `scratch/dvorak-release/`.

Current state: Dvořák and all twelve Vivaldi movements have declared defaults. Summer III retains `gathering-storm`. All use existing 4K assets, one still scene per movement, and the current 38% starting image strength unless a visitor has saved another strength. Saved visitor choices, including No background, continue to win for that piece. Dvořák's existing local Soft cumulus selection was changed to Amber auditorium to reflect Lance's explicit selection; his 28% strength was preserved.

Original visual proposal: http://127.0.0.1:8061/background-review/ (served by the existing Dvořák preview). Its dimmed thumbnails approximate the flat veil only, not actual score compositing. The selected list in this document supersedes its original Dvořák ranking. Review the applied defaults in [Dvořák in the shared app](http://127.0.0.1:8057/pieces/dvorak-symphony-9/) and the [local Four Seasons collection](http://127.0.0.1:8057/collections/vivaldi-four-seasons/).

## Dvořák: IV. Allegro con fuoco

| Rank | Background | Reason |
| --- | --- | --- |
| Selected by Lance | Amber auditorium (`amber-auditorium`) | Gold, burgundy, and a sense of occasion for the complete orchestra. |
| Alternative | Midnight theatre (`midnight-theatre`) | A dark central stage, cool depth, and restrained gold at the edges. It gives the full orchestra scale while leaving the dense 24-row score and brass colours in charge. |
| More elemental | Gathering storm (`gathering-storm`) | The most dramatic alternative: a broad, turbulent sky behind the big orchestral arrivals. Effective, but more insistent and less distinct from Summer III. |

## Vivaldi: all twelve movements

| Movement | Selected default | Reason | Alternative |
| --- | --- | --- | --- |
| Spring — I. Allegro | Wispy blue sky (`wispy-blue-sky`) | Open blue space gives the familiar opening a fresh, buoyant setting. The birdsong, water, and brief storm can come from the music and notes. | Soft cumulus |
| Spring — II. Largo e pianissimo sempre | Lake at first light (`lake-at-first-light`) | Still water and soft warm haze suit the resting shepherd and suspended violin line. An atmosphere of rest, rather than a literal illustration. | Wispy blue sky |
| Spring — III. Allegro pastorale | Soft cumulus (`soft-cumulus`) | Round clouds and open daylight feel generous and pastoral. A brighter, fuller finish to Spring, with the notes providing the dance. | Lake at first light |
| Summer — I. Allegro non molto | Lake at first light (`lake-at-first-light`) | The golden haze and stillness are our closest existing fit for the heavy, waiting heat. This is a mood match; it does not depict the sonnet’s midday setting. | Overcast |
| Summer — II. Adagio — Presto | Overcast (`overcast`) | A grey, unsettled ceiling holds the tension between the slow melody and its sudden interruptions. It leaves the darkest storm for the finale. | Gathering storm |
| Summer — III. Presto | Gathering storm (`gathering-storm`) — keep existing | Keep the existing choice. Dark cloud masses suit the movement’s storm and give the fast, coloured attacks a strong contrast. | Overcast |
| Autumn — I. Allegro | Amber auditorium (`amber-auditorium`) | Warm gold and burgundy give the harvest celebration a festive, human warmth. This suggests the mood of a gathering, not the literal village scene. | Velvet light |
| Autumn — II. Adagio molto | Moonlit night (`moonlit-night`) | A spacious dark sky suits the dancers falling asleep. Its quiet centre gives the slow changes of harmony room to register. | Blue-hour lake |
| Autumn — III. Allegro | Lake at first light (`lake-at-first-light`) | Forested edges and early light return us outdoors for the hunt. The still image supplies the setting; the violin’s movement supplies the chase. | Wispy blue sky |
| Winter — I. Allegro non molto | Overcast (`overcast`) | Cold grey light fits the shivering opening without adding another layer of visual movement. Coloured repetitions should remain the brightest thing. | Blue-hour lake |
| Winter — II. Largo | Velvet light (`velvet-light`) | Amber light against dark plum suggests warmth and shelter while the pizzicato rain stays in the score. The warm exception makes the surrounding winter feel colder. | Amber auditorium |
| Winter — III. Allegro | Blue-hour lake (`blue-hour-lake`) | Blue mountain silhouettes and a broad, quiet centre carry the cold outdoor atmosphere. The music supplies the slips and gusts; the image is not a literal frozen-lake illustration. | Northern light |

## Selection principles

- Match atmosphere and visual contrast; these are aesthetic recommendations, not claims that each picture illustrates the score literally. Musical context comes from the current per-movement listening panels.
- Reuse scenes deliberately. The score supplies motion and colour; scenery provides a quiet setting.
- Lance accepted the small literal mismatches for Summer I and Autumn I. No image generation was needed.
- Keep current score-area placement and the fade before instrument names. No fullscreen background treatment or redesign is proposed.
- Image strength continues to persist globally; this assignment adds no per-movement strength system.
- This approval covers local assignment only. Commit, push, and deployment remain separate decisions.

## Current artifacts checked

- `app/pieces/vivaldi-*/index.html`: all twelve pages declare their selected `data-default-background`.
- `scratch/prepared-dvorak-finale-v4/player/index.html`: declares `amber-auditorium`.
- All thirteen source recipes retain the selection as `piece.default_background`. Preparation and UI refresh apply it without rebuilding musical assets. The eleven final scratch previews listed in `source/four-seasons-review.json` also received their selected attributes.
- `app/background.mjs` and `app/player-preferences.mjs`: per-piece choices override page defaults; image strength remains shared.
- `source/backgrounds/README.md`, `source/backgrounds/masters/`, and the eleven `app/backgrounds/*.webp` assets: established library, with original images unchanged.
- `source/backgrounds/atmosphere-study/`: excluded because these are composite UI studies, not runtime scenery.

## Verification

All twelve Vivaldi pages initialized with the selected backgrounds in the browser, without saving the defaults as visitor choices. Dvořák loads Amber auditorium and preserves its existing 28% image strength and volume. Ten preparation checks, preference checks, and all seventeen share-metadata checks pass. The refresh regression confirms a selected default survives repeated refresh while score/audio bytes remain unchanged. Browser evidence and screenshots are in ignored `scratch/background-defaults-2026-10-05/`.
