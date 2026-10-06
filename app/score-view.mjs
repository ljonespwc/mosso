// A camera over the prepared score: musical coordinates and timing stay intact.
export function heightScoreView(source, width, height) {
  const top = Math.max(0, source.SCORETOP - 11);
  const bottom = source.BOTTOM + 8;
  // Keep the name/clef rail and a useful musical window on narrower desktops.
  const scale = Math.min(height / (bottom - top), width / (source.LEFT + 600));
  const viewHeight = height / scale;
  const viewTop = top - (viewHeight - (bottom - top)) / 2;
  const viewWidth = width / scale;
  const right = viewWidth - (source.W - source.RIGHT);
  const now = source.LEFT + (right - source.LEFT) *
    (source.NOW - source.LEFT) / source.CW;
  return { width: viewWidth, height: viewHeight, top: viewTop, scale, right, now };
}

// Fixed clefs and the playhead retain their proportions. Only the plain staff
// lines between them extend with the visible time window. No notation is warped.
export function drawScoreFurniture(context, image, source, layout) {
  const sx = image.width / source.W;
  const strip = (from, size, to, width) => context.drawImage(image,
    from * sx, 0, size * sx, image.height, to, 0, width, source.H);
  strip(0, source.LEFT, 0, source.LEFT);
  strip(source.LEFT, source.NOW - source.LEFT - 24, source.LEFT, layout.CW);
  strip(source.RIGHT, source.W - source.RIGHT, layout.RIGHT, layout.W - layout.RIGHT);
  // The small NOW caption and its vertical line move together.
  strip(source.NOW - 18, 36, layout.NOW - 18, 36);
}
