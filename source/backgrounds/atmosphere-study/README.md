# Atmosphere around the player

Design exploration from the **Explore Player Background Ideas** chat, 3 October 2026. Preserved with Lance's authorization during the player/repertoire checkpoint. These are generated interface mockups, not implemented player backgrounds or standalone scenery masters.

## Direction discussed

Lance found detailed scenery behind the notation too busy and preferred exploring a “room beyond the score”: imagery visible around the outer edges, fading into a quiet, dark area beneath the whole player. It should adapt to the viewport and player bounds. He liked the first two concepts and questioned whether the real player leaves enough space around it.

- `01-gilded-distance.png`: warm architectural depth with auditorium balconies at the perimeter.
- `02-beyond-blue-hour.png`: a misty lake and distant mountain silhouettes.
- `03-luminous-expanse.png`: abstract layers of muted light and translucent forms.

Exact returned generation prompts, original output paths, dimensions, and hashes are in `prompts-and-provenance.json`. The attached player reference is preserved as `screenshots/01-amber-auditorium-38.jpg`; the folder also retains the lake comparison and actual-layout screenshot. Existing 4K scenery masters remain in `../masters/`.

## Layout constraint and next comparison

The generated mockups make the player smaller than the actual application. They demonstrate atmosphere but do not establish how much scenery will be visible at the real score size. The prior chat measured narrow surrounding margins on typical desktop windows; those measurements are a historical observation, not a responsive-layout guarantee.

The proposed next comparison is the auditorium and lake at the actual player size versus a modestly smaller player. A suggested 8–10% margin on roomy desktop windows remains a proposal: preserve notation readability on smaller windows and compare before choosing. Fullscreen would need the scenery inside the fullscreen container.

No layout change, new background mode, replacement image, or player integration has been made by this checkpoint. Do not use these composite UI mockups as runtime background textures. Original scratch screenshots and generated outputs remain intact.
