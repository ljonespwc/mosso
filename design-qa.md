# Homepage visual QA — 2 October 2026

**Final result: passed**

## Latest hero refinement

Final accepted copy: “Watch the music move you.” and “Choose a piece to experience:”. The card CTA remains “Watch & listen”. Both headings were verified in the browser; the latest native-viewport capture is `scratch/homepage-hero-refinement/approved-copy.png` (1532 × 1588 pixels).

Lance accepted the feature card and requested more expansive copy, natural heading wrapping, removal of the music-reading disclaimer, clearer collection wording, and darkened instruments behind the text. This supersedes the original two-column hero described below.

- Compared `scratch/homepage-upgrade/homepage-final.png` and `scratch/homepage-hero-refinement/desktop.png` together: both 1532 × 1085 pixels, top of page, one image pixel per CSS pixel. Header and feature-card geometry remain identical. The hero text now extends over softly darkened artwork; the heading wraps naturally with no `<br>`. Copy and collection heading follow the requested direction.
- Typography, spacing, shared colours, retained artwork quality, and copy were checked in that comparison. The intentional overlap is readable and the illustration is less prominent. No new P0/P1/P2 findings.
- Browser width checks at 1280, 900, 768, 390, and 320 CSS pixels found no horizontal overflow and all images loaded. The 390px hero was visually inspected; its screenshot has a browser capture artifact below y=720 and is not treated as full-page evidence. The DOM contains one logo. The temporary viewport override was cleared and test tab closed.
- “Explore the music” reaches the collection section. No console warnings/errors observed. `git diff --check` passed. No player runtime changes or new tests were needed for this HTML/CSS refinement.

## Findings

No actionable P0/P1/P2 findings remain in the reviewed homepage. The body is an authorized redesign; fidelity applies to the accepted header, shared palette, and instrument art direction, not the replaced body layout.

## Visual truth and comparison

- Source capture: `scratch/homepage-upgrade/before-build.png` (1280 × 720 pixels, desktop page at the top). Accepted brief and hierarchy review: `scratch/homepage-upgrade/REVIEW.md`.
- Instrument style references: `source/mendelssohn-octet/assets/violin-1.png` and `cello.png`. Generated composition and prompt: `app/images/README.md`.
- Final implementation: `http://127.0.0.1:8051/`, captured in `scratch/homepage-upgrade/homepage-final.png` (1532 × 1085 pixels, full content crop from the native desktop viewport).
- Source and final were opened together in one comparison input, alongside `mobile-hero.png` and `mobile-feature.png` (390 × 844 each). Screenshots use one image pixel per CSS pixel. The desktop captures have different viewport widths; no pixel-perfect whole-page match is claimed. Both use the same capped content width; the preserved header has the same size and internal alignment, with its horizontal position following the centered page.
- State: dark theme, homepage loaded, no playback. The mobile feature capture is scrolled to the feature and shows its full content and footer. Desktop text and logo are readable at full size; the separate mobile feature capture supplies a focused check of card typography, image crop, spacing, and CTA.

## Required surfaces

- **Typography:** accepted Helvetica Neue wordmark and Avenir-based system text remain. New sans-serif hero and piece headings establish clear hierarchy without a decorative serif. Desktop and 390px wrapping is deliberate; no clipped text appeared in the checked widths.
- **Layout:** centered 1152px outer page, two-column desktop hero and feature, stacked phone layouts. Header spacing and proportions remain. Card padding, restrained radius, and a small footer replace the old sparse listing. Five viewport checks (1280, 900, 768, 390, 320 CSS pixels) found no horizontal document overflow; evidence is in `responsive-checks.json`.
- **Colour:** existing neutral dark theme, off-white text, mint actions, and subdued gold composer credit. The original colourful logo remains unchanged. The illustration supplies warm wood and brass rather than introducing bright page backgrounds.
- **Images:** generated transparent cello/violin/horn/clarinet artwork follows the existing rendered-instrument style. It is decorative and separate from the Octet feature. The real player preview includes all eight staves. Both WebP images load correctly and total 276,220 bytes. The source logo was retained rather than recreated.
- **Copy:** the hero explains the moving score and welcomes listeners who do not read music. The feature clearly identifies Mendelssohn, the Octet finale, duration, and eight string parts. No fictitious library entries or unavailable actions appear. Copyright is concise.

## Comparison history

1. Initial desktop rendering: the score capture clipped the bottom staff (P2, preview completeness). The page structure and illustration were retained.
2. Fixed by exporting the actual renderer's complete staff region at the same musical position, including all eight rows. The final desktop and focused mobile feature screenshots show the corrected image. No remaining crop or responsive issue was observed.

## Interaction and implementation checks

- Hero anchor reaches the featured work; one link covers the entire card.
- Keyboard Tab displays a 2px focus outline. Enter opens the player with Play enabled, paused at bar 1 of 429 and the full 6:17 duration. Browser Back returns home.
- Reduced-motion mode uses instant anchor scrolling and removes link transitions.
- No browser console warnings or errors observed during navigation.
- All nine preparation tests passed; `git diff --check` passed. Homepage work does not change player runtime or musical data.

## Implementation checklist

- [x] Preserve approved header and shared identity.
- [x] Add compact hero and consistent generated instrument artwork.
- [x] Present one complete, accessible featured-piece link with a real score preview.
- [x] Check desktop and narrow browser layouts, navigation, focus, and reduced motion.
- [x] Retain asset provenance and record local evidence.

## Open questions and follow-up polish

Lance accepted the refined homepage and requested a clean commit checkpoint. No additional polish is required for this handoff. Physical-device and assistive-technology testing were not performed; viewport and keyboard checks are desktop-browser evidence. No publication or deployment occurred.
