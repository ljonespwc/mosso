# Four Seasons collection design QA

Date: 4 October 2026. Initial local implementation followed by explicitly authorized production release.

## Visual evidence

- Selected visual truth: `scratch/mosso-design/library-architecture/01-collection-page.png`, 1070 × 1470 pixels.
- Final implementation: `scratch/collection-build/collection-desktop.jpg`, 1070 × 1470 pixels, CSS viewport 1070 × 1470, density 1. No density resizing. Actual document height is 1511 px; the capture includes all twelve rows and footer text, with the remaining bottom padding below the viewport.
- State: collection page at the top, credits collapsed, no hovered/focused row, default dark theme.
- The reference and final implementation were opened together in one image comparison input. The source and implementation were both readable at their native width; individual row titles, time labels, arrows, score glyphs, and section rules could be checked directly.
- Focused supporting evidence: `scratch/collection-build/homepage-card.jpg` (1280 × 396, actual browser crop), `collection-mobile.jpg` (390 × 844). The homepage capture isolates the complete updated card; the mobile capture verifies hero wrapping, art contrast, and complete first-season rows.
- Local route: `http://127.0.0.1:8057/collections/vivaldi-four-seasons/`.

## Findings and comparison history

1. **P2, resolved: artwork had a visible rectangular boundary.** The initial hero's isolated blend group did not include its surrounding background. Moved the blend boundary to the existing page surface; the final capture shows the violin fading into the page without a rectangle. Mobile artwork is clipped at the hero boundary so it does not intrude on Spring.
2. **P2, resolved: season sections were too loose vertically.** The first implementation was 1615 px tall at the reference width; excessive group padding pushed the last season unnecessarily far down. Reduced desktop section padding and footer spacing. The final 1511 px document follows the reference rhythm while retaining the current approved brand lockup and 60 px movement targets.
3. **P2, resolved: tablet arrow exceeded its row by one pixel.** At 768 px, an unnecessary 6 px icon margin exceeded the row's 5 px right padding. Removed that margin, retained the grid gap, and repeated all five responsive checks. No row or document overflow remains.
4. **Resolved content discrepancy:** original mockup durations rounded to the nearest second. The actual player rounds duration upward. Collection labels and accessible names now match all twelve actual player transport values exactly, including Spring I 3:36 and Winter II 2:13.

The final captures were taken after these fixes and compared again with the selected reference. No actionable P0/P1/P2 findings remain.

## Required fidelity surfaces

- **Typography:** existing Mosso Avenir Next/Avenir/Segoe UI stack and current Helvetica Neue logo retained. Clear composer → work → season → movement hierarchy. Full movement names wrap naturally; no truncation. The current approved logo is intentionally larger than the old mockup's logo.
- **Spacing/layout:** same dedicated page, left season introductions, right three-row lists, full-width separators, one hero action. Mobile stacks each introduction above its rows. Existing homepage hero/layout remains unchanged; only its Vivaldi card changes.
- **Colours:** shared `theme.css` colours, warm composer ink, mint actions, restrained mint/rose/amber/lavender score excerpts. Hover and keyboard focus are distinct. No new palette system.
- **Imagery:** accepted generated violin-scroll art reused. Seasonal motifs use extracted staff groups and glyph definitions from the actual prepared scores, not the mockup's invented notation. Winter's opening cello notation intentionally replaces the mockup's treble-clef motif. The hero omits the mockup's decorative invented floating notes. Existing brand and navigation assets retained.
- **Copy/content:** all four seasons, twelve exact musical titles, full recording lengths, and the agreed short listening descriptions. No excerpt/preview labels on the collection. A collapsed source-credit disclosure preserves attribution. Start with Spring opens the full first movement, initially paused like other players; it does not promise a continuous playlist.

## Interaction and technical verification

- Homepage card opens the collection; Start with Spring opens Spring I.
- Browser Back returns from the player to the collection. Existing All pieces returns to the actual homepage.
- All twelve destinations initialized with five instrument rows and enabled transport; the eleven new local players show Copy local link, while existing Summer III retains its public Copy link.
- Spring I playback advanced to 26.5 seconds/bar 11 before pausing. Audio was temporarily muted for QA, then navigation discarded that temporary state. No saved preference changed.
- Keyboard Tab from Start with Spring reaches the first movement with a visible outline. Credits disclosure expands/collapses and exposes the correct source/license links.
- 320, 390, 768, 1440, and 1920 px widths: no horizontal document or row overflow, twelve rows retained, minimum movement target 60 px. `scratch/collection-build/responsive.json`.
- All internal references in the homepage, collection, and eleven new player shells resolve. Every copied musical asset is byte-identical to its pinned prepared build. All eleven recordings return HTTP 206 to byte-range requests.
- Browser console warning/error check: none. `movement-browser.json` records all twelve ready players and their displayed durations.
- Pattern and runtime checks passed for staged Spring I. No runtime algorithm or musical asset was modified. Static share metadata checks passed for the existing five public share targets. Build packaging passed with the collection included.
- Full-page capture in this IAB session did not reliably paint content below the viewport. Invalid early captures are not QA evidence. The final desktop uses the reference's exact 1070 × 1470 viewport and a normal browser screenshot.

## Release follow-up

Lance subsequently authorized commit, push, deployment, and live verification. New players now carry public canonical/share metadata and no local-preview/noindex markers. All fifteen score packages passed patterns/runtime/dynamics checks; preferences and feedback API tests passed. All seventeen share targets passed PNG and static metadata checks. Twelve new cards retain the accepted composition and were inspected at 350px wide; evidence: `scratch/collection-release/cards-small-*.jpg`. The release preserves the local collection design and all musical assets. Verify the pushed SHA and public deployment after release; these local checks do not assert production success or complete listening acceptance.

## Implementation checklist

- [x] Match the selected collection layout within current Mosso branding.
- [x] Wire the homepage card and every movement.
- [x] Preserve all current music, source provenance, and player UI.
- [x] Verify responsive layouts, keyboard navigation, credits, and player loading.
- [x] Save and inspect final screenshots.
- [x] Prepare the subsequently authorized production release with canonical URLs and share cards.

Follow-up polish: none required for local review.

final result: passed
