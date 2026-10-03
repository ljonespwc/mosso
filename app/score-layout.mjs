// One hit/focus/effect region per instrument, including a piano grand staff.
// Legacy assets have uniform rows. Compute their fallback once at load time.
export function preparePartBounds(layout, count) {
  const bounds = layout.PART_BOUNDS ?? Array.from({ length: count }, (_, p) => [
    layout.TOP + p * (layout.BOTTOM - layout.TOP) / count,
    layout.TOP + (p + 1) * (layout.BOTTOM - layout.TOP) / count,
  ]);
  if (bounds.length !== count || bounds.some(([a,b],p) =>
    !Number.isFinite(a) || !Number.isFinite(b) || b <= a ||
    Math.abs(a - (p ? bounds[p-1][1] : layout.TOP)) > 1e-6) ||
    Math.abs(bounds.at(-1)[1] - layout.BOTTOM) > 1e-6)
    throw new Error('Invalid instrument layout');
  return bounds;
}
