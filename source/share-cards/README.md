# Mosso share cards

Piece cards use the existing homepage artwork, as requested on 5 October 2026. The local manifest covers twenty players, the Four Seasons collection, and the homepage. Superman, E.T., and Test Drive are local additions awaiting release. No runtime card rendering or external service is needed.

`cards.json` is the small source of truth for artwork, routes, preview copy, and alt text. `cards.mjs` / `cards.css` reproduce the artwork in a browser. `scripts/share-metadata.mjs` writes the initial HTML metadata and checks the exported files. Production serves the static images; this authoring gallery stays outside the site build.

## Current piece artwork

The nine `app/images/share/*-art-v1.png` exports are genuine 1200 × 630 PNGs, each under 1 MB. They use a centered cover crop of the corresponding homepage WebP, without text or score overlays. Titles and descriptions remain in each page's metadata. This explicitly applies to the three new film selections: image-only artwork, with preview details supplied through Open Graph and X metadata. Platforms control where and whether those details appear. All twelve Vivaldi players and the collection share `vivaldi-four-seasons-art-v1.png`, while retaining their individual preview copy.

| Share target | Homepage source in `app/images/` |
| --- | --- |
| Mendelssohn Octet | `mendelssohn-octet-art.webp` |
| Beethoven Symphony No. 5 | `beethoven-symphony-5-art.webp` |
| Mozart Piano Concerto No. 21 | `mozart-piano-concerto-21-art.webp` |
| All Vivaldi movements and collection | `vivaldi-summer-art.webp` |
| Dvořák Symphony No. 9 | `dvorak-symphony-9-art.webp` |
| Jurassic Park | `jurassic-park-theme-art.webp` |
| Superman March — C1 | `superman-march-art.webp` |
| Flying Theme from E.T. — C2 | `et-flying-theme-art.webp` |
| Test Drive — C3 | `test-drive-art.webp` |

The homepage's own `mosso-home-v2.png` card is unchanged. Previous notation images remain available for cached previews. The original six artwork crops were inspected in the browser at 350px wide; Jurassic Park retains the entire skeleton. The three film crops were captured from the same browser authoring layout and visually inspected. Static metadata and image checks pass for all twenty-two pages in both `app/` and the packaged `dist/`. Verify each release against the deployed revision and image bytes; actual Slack and Messages unfurls remain a user check.

## Historical Four Seasons extension, 4 October 2026

The manifest then contained seventeen share targets: the five existing pages, eleven new complete Vivaldi movement players, and the Four Seasons collection. The twelve additional `vivaldi-*-v1.png` files reused the accepted v2 composition and typography; each movement used an actual passage from its own prepared score. Quiet movements retained their sparse notation rather than inventing notes. All twelve exports were inspected at 350px wide and remained under 500 KB. Their passage selections and revisions are preserved in Git history.

For an individual export, use its exact manifest `id`, for example `?card=vivaldi-spring-2` or `?card=vivaldi-four-seasons`. The old preparation manifest remains a historical local-review audit; public routes and sharing are defined here.

## Historical Dvořák extension, 5 October 2026

The eighteenth target added the complete New World finale. `dvorak-symphony-9-v1.png` uses the real dense final passage at 647 seconds, staves 15–24 (three trombones, timpani, cymbals, and strings). The one-line cymbal staff is retained; colour and sparse rests remain faithful. The image uses the accepted composition with large composer/movement text, and was checked at 350px wide. Its revision and passage are preserved in Git history.

## Review or update

Serve the repository root on an unused loopback port (the normal app server serves only `app/`, so it cannot open this authoring gallery):

```sh
python3 -m http.server 8058 --bind 127.0.0.1
```

Open `/source/share-cards/` for the exported images and accompanying descriptions. Open `?card=home`, `mendelssohn`, `beethoven`, `mozart`, or `vivaldi` to render the exact-size artboard. Wait for `document.body.dataset.ready === 'true'`; font and image loading are included. Export the rectangle at x=0, y=0, width=1200, height=630 with browser tooling. Browser screenshot tools may return JPEG bytes despite a `.png` filename: convert to PNG if needed (for example `sips -s format png capture --out app/images/share/name-v2.png`) and run the check below.

Use a new image filename when revising a published card to avoid stale image caches. Update its manifest entry, then:

```sh
node scripts/share-metadata.mjs
node scripts/share-metadata.mjs --check
node scripts/build-site.mjs
node scripts/share-metadata.mjs --check dist
```

The checker verifies matching artwork sources for shared image URLs, exact static metadata, no duplicated principal tags, real PNG signatures, dimensions, and file sizes in the source or packaged site. For a new movement, add one manifest entry and export its homepage artwork (or reuse an existing image for the same artwork) before publishing. Independent preparation previews intentionally inherit neither the Octet's hosted URL nor its social metadata.

## Historical notation-card provenance

| Card | Prepared score | Time | Staves shown (1-based) |
| --- | --- | --- | --- |
| Homepage | Mendelssohn Octet IV | 176 s | All 8 |
| Mendelssohn | Mendelssohn Octet IV | 176 s | All 8 |
| Beethoven | Symphony No. 5 I | 205 s | 11–18: trumpets, timpani, strings |
| Mozart | Piano Concerto No. 21 II | 199 s | 8–14: both piano staves and strings |
| Vivaldi | Summer III | 103 s | All 5 |

The original manifest pinned each prepared score's asset revision; the current homepage entry still does. Notation renderer output uses original note glyphs, beams, rests, accidentals, timing, and relative geometry, with uniform scaling and vertical cropping. Mozart retains the same lilac across both piano staves. This is a **still-poster colour treatment**: notes retain their instrument colours across a passage, with a few deterministic glows. It does not claim all those notes are sounding simultaneously. Source editions, original authors, recording credits, and licenses remain in each piece's source README and player credits. The score passages and instrument colours retain the approved study artwork. Beethoven used a modest 1.28× brightness lift on the engraving only.

## Small-preview refinement, 3 October 2026

Lance supplied actual Slack, Apple Messages, and X screenshots of v1 and approved a simpler hierarchy. V2 removes the image-baked CTA, tiny domain, and homepage subtitle. Piece cards use composer surnames, larger and brighter composer/movement labels, and no catalogue numbers. Preview titles/descriptions remain unchanged. All five cards were inspected at 1200 × 630 and at 350px wide before release; exports remain under 500 KB. The v1 files stay available for previously cached previews, while new metadata points to distinct v2 image URLs.

## Link-preview behavior

Each initial HTML head includes a canonical URL, Open Graph image/title/description, image size/type/alt, and explicit X `summary_large_image` metadata. The logo also serves as an Apple touch icon. Crawlers don't need to run JavaScript, load the score, or start audio to find the card.

The Octet's canonical route is `/pieces/mendelssohn-octet/`. Its homepage links and social metadata use that route; Vercel is configured to redirect `/player.html`, `/player`, and `/player/` there. The old HTML has a browser fallback retaining query/hash on static hosts.

Platforms choose their own crops, title/description visibility, and cache lifetimes. This gallery is illustrative, not a platform simulator. Lance confirmed the original cards in Slack, Apple Messages, and X and supplied screenshots. V2 has local rendering and small-size checks; validate its release against the deployed revision and image bytes. Actual v2 platform presentation remains a user check, and Facebook presentation has not been independently verified. No messages or social posts were sent by the agent.

References: [Open Graph](https://ogp.me/), [Slack link expansion](https://api.slack.com/robots), [Apple rich previews](https://developer.apple.com/documentation/technotes/tn3156-create-rich-previews-for-messages/), [Vercel redirects](https://vercel.com/docs/project-configuration/vercel-json#redirects).
