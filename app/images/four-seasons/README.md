# Four Seasons collection artwork

The hero reuses `../vivaldi-summer-art.webp`, the accepted generated violin-scroll artwork. The logo and navigation icons reuse Mosso's existing assets; `arrow-right.svg` is the homepage's existing arrow, and `play.svg` is the player's existing play icon.

The four coloured score excerpts are extracted from the exact Verovio staff groups and glyph definitions in the prepared first movements. No notes have been redrawn or invented. Only the SVG viewport, ink colour, and staff-line opacity change. The collection page includes a credits disclosure with source and license links.

| Asset | Original notation | Viewing excerpt | Ink |
| --- | --- | --- | --- |
| `spring.svg` | Mutopia-2010/02/08-301; Anonymous; Spring I | Solo violin, pickup and first full bar (source measures 1–2) | `#a5d6c5` |
| `summer.svg` | Mutopia-2010/02/08-336; smailliw; Summer I | Solo violin, bars 1–3 | `#ec9eaf` |
| `autumn.svg` | Mutopia-2010/02/08-350; smailliw; Autumn I | Solo violin, bar 1 | `#ddbd80` |
| `winter.svg` | Mutopia-2010/02/08-351; Anonymous; Winter I | Cello, bar 1 | `#bcb3f0` |

Source scores and derived excerpts: [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), based on Performers’ Facsimiles. Original editions and provenance remain in `source/vivaldi-{spring,summer,autumn,winter}/`. Exact prepared builds are in `source/four-seasons-review.json`. These seasonal ink colours are decorative accents on the collection page, not changes to instrument colours in the players.

Extraction evidence: ignored `scratch/collection-build/excerpts.json` and `create-page.py`. Do not rerun the original staging/design scripts over accepted edits; the HTML and CSS are maintained directly after generation.
