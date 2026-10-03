# Mosso instrument miniature study

## Complete image-generated collection

Lance selected the generated style and requested the remaining current-project instrument types, with no player integration. The seven new portraits are **bassoon, trumpet, timpani, viola, cello, double bass, and piano**. Together with the first five they cover all **12 instrument types** in the Mendelssohn, Beethoven, Mozart, and Vivaldi source recipes.

Open **`library.html`** for the new collection review. All twelve selected generated PNGs live together in **`imagegen/`**. The original five, original two-method comparison, Blender scenes, and player files are preserved.

- `INVENTORY.md` / `inventory.json`: the instrument inventory and exact source-part mapping.
- `STYLE.md`: shared style rules and approved visual reference files.
- `remaining-prompts.json`: exact seven new generation prompts and attached reference paths.
- `remaining-refinement-prompts.json`: exact targeted corrections for trumpet transparency and the viola/cello string counts.
- `remaining-provenance.json`: original generation paths and selected deliverables.
- `library-assets.json`: selected asset dimensions, display crops, hashes, and review notes.
- `preservation-check.json`: unchanged-file checks for the original five, initial comparison, and player files captured at the start of this addition.

All new images were made with the built-in image generation tool, using the approved violin, clarinet, and horn as attached family references. The trumpet's unwanted background glow was removed in a tool edit. The viola and cello were corrected to show four strings. Earlier attempts remain in `imagegen/revisions/`; the review gallery uses only the selected versions. New images are ready for Lance's visual review; integration remains explicitly deferred.

## Original five-instrument comparison

Ten new assets for review: flute, oboe, clarinet, violin, and French horn, each produced with image generation and with Blender. Created 3 October 2026. Nothing is integrated into the player.

Open `index.html` in a browser or serve this directory locally. The comparison includes large views, the existing playing/resting appearance, and narrow-row samples alongside the actual Beethoven player sprites. Click an image for its original file; Blender entries also link to the editable scene.

- `imagegen/`: five unmodified transparent PNGs from the built-in image generation tool. These are generated 3D-style images, not 3D models.
- `blender/`: five transparent PNGs genuinely rendered in Blender 4.5.9 LTS with Cycles, plus the corresponding editable `.blend` files. The wind and horn geometry was created for this study; violin geometry adapts the project's preserved procedural model with a wider body and shorter neck.
- `prompts.json`: exact prompt set for the five built-in generations.
- `render_miniatures.py`: standalone Blender modeling and rendering script. Run `blender --background --python render_miniatures.py`. Add `-- horn` to render just one instrument. Output paths are relative to the script.
- `miniature_geometry.py`: the study-specific geometry and studio setup used in the standalone script.
- `assets.json`: source dimensions, display crop bounds, and SHA-256 hashes. `assets.js` embeds this metadata for file-based viewing.
- `references/`: atlas copies from the existing Beethoven preview, used only for the current-player comparison.

The shared direction is intentionally exaggerated: shortened bodies/necks, broader silhouettes, enlarged keys, a clear flute lip plate, exposed oboe double reed, clarinet mouthpiece and bell, and a compact horn coil. These are visual prototypes with simplified fittings, not exact technical instrument models.

For comparison, the gallery trims transparent padding at display time without changing the source PNGs. New portraits use the player's proportional maximum width and 89% row-height limit. The 25 px sample represents the dense Beethoven view inspected at a 1280 × 720 browser viewport; 32 px and 56 px are additional review sizes. The current reference sprites already include the player's active brightness, so the gallery compensates before applying its state preview. The comparison does not change the live player, notation, timing, or audio.

Checkpointed from `scratch/instrument-miniatures-v1/` on 3 October 2026 with Lance’s authorization. The original study remains intact there. This durable copy includes the selected PNGs, earlier revisions, both review galleries, original Blender comparison scenes, prompts, and provenance. Render logs and automatic Blender backup files are omitted. Player integration is still deferred; this commit does not select additional revisions or change any recipe. Absolute paths in provenance record the original generation locations, not runtime dependencies.
