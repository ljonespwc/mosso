# Four Seasons collection

Lance approved implementing the selected collection-page design on 4 October 2026, with screenshots for remote review. He subsequently authorized committing, pushing, deploying to Vercel, and verifying the live result. This supersedes the initial local-only boundary.

Open [the collection](http://127.0.0.1:8057/collections/vivaldi-four-seasons/) or [the homepage](http://127.0.0.1:8057/) using the existing Node development server. A fresh session can run `node scripts/serve.mjs --port 8057` after checking that the port is free. The earlier twelve-movement review hub on port 8060 remains unchanged.

## Implemented experience

- One homepage card for **The Four Seasons**, showing four concertos, twelve movements, and about forty minutes.
- A dedicated static collection page at `app/collections/vivaldi-four-seasons/`, reusing the current Mosso fonts, logo, colours, and accepted violin-scroll artwork.
- Four season groups, three complete movement links each, exact player duration labels, source-derived coloured notation accents, and a compact credits disclosure.
- Start with Spring opens Spring I. Every row opens its own player; there is no automatic full-cycle playback.
- Existing All pieces/home navigation continues returning to the homepage. Browser Back returns to the collection.

The eleven prepared players from `source/four-seasons-review.json` are packaged at `app/pieces/vivaldi-{season}-{1,2,3}/`, except Summer III, which retains `app/pieces/vivaldi-summer/` and its existing public URL. Each shell uses shared root app JS/CSS, a movement-specific browser title, its original information panel, and byte-identical copies of its prepared musical assets. Source recipes and timing were not modified. The existing Summer finale only loses an obsolete local-preview sentence from its credits; its musical assets are unchanged.

The collection page uses plain HTML/CSS; no dependencies, new services, or client-side catalogue framework were added. `scripts/build-site.mjs` now includes the `collections` directory.

## Review and release

Screenshots and browser evidence: ignored `scratch/collection-build/`. Visual QA: [design-qa.md](../design-qa.md). Score-art provenance: [collection artwork](../app/images/four-seasons/README.md).

Browser checks covered all twelve destinations, Spring I playback, homepage/collection/player navigation, keyboard focus, credits, and widths from 320 to 1920 px. Pattern/runtime checks passed; internal references resolve; all staged musical assets match their pinned prepared originals; all eleven recordings support byte ranges. Existing public social metadata checks passed.

Lance authorized production release after the local build. The eleven new shells and collection now have canonical URLs, static Open Graph/X metadata, and distinct 1200 × 630 PNG share cards. Local-preview/noindex markers are removed. `source/share-cards/cards.json` records each source passage and exact asset revision; the existing five published card images remain unchanged. All fifteen players pass patterns/runtime/dynamics checks; preferences and feedback checks pass too.

Public entry: **https://playmosso.com/collections/vivaldi-four-seasons/**. Movement routes are `/pieces/vivaldi-{spring,summer,autumn,winter}-{1,2,3}/`, except Summer III, which retains **`/pieces/vivaldi-summer/`**. The collection never promises automatic sequential playback: each movement opens a paused player. A fresh visitor sees No background on the eleven new movements, as in the reviewed previews; existing piece defaults remain intact.

Verify Vercel READY against the pushed Git SHA, then the custom domain, routes, share images, playback, and HTTP 206 seeking. Record results in ignored `scratch/collection-release/`. Technical production verification does not claim that Lance has completed a full listening pass of all twelve movements.
