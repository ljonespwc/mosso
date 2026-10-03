# Mosso sculpted instrument portraits

Lance selected the image-generated set on 3 October 2026. This is the style reference for subsequent instrument portraits. The first five PNGs and their original prompts are preserved unchanged.

## Approved visual references

- `imagegen/violin.png`: warm varnished wood, carved forms, ebony fittings, and string-family composition.
- `imagegen/clarinet.png`: dark wood/ebony, rounded silver keywork, upright wind composition.
- `imagegen/horn.png`: golden brass, broad curved forms, and open-bell treatment.
- `imagegen/flute.png` and `imagegen/oboe.png`: additional accepted family references.

Use the actual images as attachments. Prompt wording alone is not sufficient to establish consistency. The exact first-generation prompts are in `prompts.json`; the seven continuation prompts and their actual reference-image paths are in `remaining-prompts.json`.

## Shared treatment

One isolated instrument, sculpted as an elegant compact miniature. Broad bodies, shortened thin extensions, enlarged identifying features, simplified fittings, and selective realistic material detail. Rounded modeled edges, tactile natural materials, warm key light from upper left, and a restrained cool edge light from upper right. Clear midtones against the player's dark surface. A modest three-quarter view, centered square composition, complete silhouette with margins, and genuine transparent alpha.

No character faces, people, hands, props, pedestals, scenery, labels, logos, background glows, external cast shadows, or extra instruments. Instrument anatomy supplies the differences; finish and lighting should stay within the accepted family. Match the closest family reference before adding any extra stylistic language.

## Instrument-specific choices

- Winds: distinguish the flute lip plate, oboe double reed, clarinet mouthpiece/bell, and bassoon's paired wooden tubes plus curved silver bocal.
- Brass: retain the horn's coiled silhouette and the trumpet's three piston valves, folded tube, and forward bell.
- Strings: keep common wood/fitting treatment. Viola has a fuller body; cello has rounded shoulders and an endpin; double bass has sloping shoulders, geared tuners, and an endpin. Numbered violin parts and solo violin can share the violin asset.
- Timpani: one copper kettle and broad cream drumhead on a short support.
- Piano: grand-piano silhouette, readable keyboard, raised lid, black body, and warm interior.

These are illustrative miniatures, not technical diagrams. At very small sizes, similar string instruments still depend on their existing text labels.

## Preservation and review

Store each deliverable at `imagegen/<instrument-type>.png`. Preserve generated originals without pixel edits. Save the exact prompt, attached references, original generation path, image dimensions, alpha bounds, and SHA-256 hash. Do not overwrite an accepted portrait when trying a revision; save a sibling version and retain the earlier file.

Inspect new portraits individually and beside the approved set, at a large review size and at 25/32/56 px row heights, in playing and resting treatments. Check subject identity, style consistency, full framing, alpha, and readability. Review-gallery canvases may trim transparent padding for display without changing the PNG.

The image-generation task originally withheld player integration. On 3 October 2026, Lance subsequently authorized local integration across all four pieces, reviewed and accepted it, then requested a commit and production push. See `README.md` for the current integration checkpoint.
