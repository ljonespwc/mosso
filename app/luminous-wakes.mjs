// Decorative afterimages of real attacks. Geometry is reconstructed from audio
// time, so pause and backwards seeks cannot leave ghosts.
import { preparePartBounds } from './score-layout.mjs';

export const WAKE_LIFE = 2.4;
export const MAX_WAKES_PER_PART = 32;
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const rgba = (rgb, alpha) => `rgba(${rgb.join(',')},${alpha})`;

function upperBound(events, time) {
  let lo = 0, hi = events.length;
  while (lo < hi) {
    const mid = (lo + hi) >> 1;
    if (events[mid].start <= time) lo = mid + 1;
    else hi = mid;
  }
  return lo;
}

export class LuminousWakes {
  constructor(notes, layout, parts) {
    this.layout = layout;
    this.bounds = preparePartBounds(layout, parts.length);
    this.lanes = Array.from({ length: parts.length }, () => []);
    this.colors = parts.map(p => ({
      body: rgba(p.rgb, 0.19),
      core: rgba(p.rgb.map(c => Math.round(c * 0.7 + 255 * 0.3)), 0.82),
      fine: rgba(p.rgb, 0.36),
    }));
    // Chord heads remain separate; their combined brightness is restrained.
    for (const n of notes) {
      if (!n.attack || n.tie_stop) continue;
      this.lanes[n.part].push({ id: n.id, start: n.start, y: n.y,
        seed: (((Number.isFinite(n.pitch) ? n.pitch : 0) * 13 + n.part * 17) % 31) / 31, weight: 1 });
    }
    for (const lane of this.lanes) {
      for (let i = 0; i < lane.length;) {
        let end = i + 1;
        while (end < lane.length && Math.abs(lane[end].start - lane[i].start) < 0.001) end++;
        const spacing = Math.min(i ? lane[i].start - lane[i - 1].start : Infinity,
          end < lane.length ? lane[end].start - lane[i].start : Infinity);
        const weight = Math.sqrt(clamp(spacing / 0.23, 0.22, 1) / (end - i));
        for (let j = i; j < end; j++) lane[j].weight = weight;
        i = end;
      }
    }
    this.visible = [];
    this.lastDrawn = 0;
  }

  at(time, part, result = this.visible) {
    result.length = 0;
    const lane = this.lanes[part];
    const end = upperBound(lane, time);
    const start = Math.max(upperBound(lane, time - WAKE_LIFE), end - MAX_WAKES_PER_PART);
    for (let i = start; i < end; i++) result.push(lane[i]);
    return result;
  }

  draw(ctx, time, focusedPart, reducedMotion) {
    this.lastDrawn = 0;
    if (reducedMotion) return;
    const L = this.layout, now = L.NOW - L.LEFT;
    // The recording may end sooner than a wake's lifespan. Finish the visual
    // fade on the same clock instead of leaving a frozen trail after playback.
    const ending = clamp((L.DURATION - L.LEAD - time) / 0.7, 0, 1);
    if (ending <= 0) return;
    ctx.save();
    ctx.lineCap = 'round';
    for (let part = 0; part < this.lanes.length; part++) {
      if (focusedPart !== null && focusedPart !== part) continue;
      const [top, bottom] = this.bounds[part];
      const height = bottom - top;
      const size = clamp(height / 101, 0.45, 1.2);
      const colors = this.colors[part];
      ctx.save();
      ctx.beginPath();
      // Keep the future score and neighbouring instruments completely clear.
      ctx.rect(0, top - L.SCORETOP + 4, Math.max(0, now - 3), height - 8);
      ctx.clip();
      for (const e of this.at(time, part)) {
        const age = time - e.start;
        const fade = Math.min(1, age / 0.12) * (1 - age / WAKE_LIFE) ** 1.4;
        const x = now - age * L.SPEED * 0.72;
        const edge = clamp((x + 35) / 80, 0, 1);
        if (fade * edge < 0.008) continue;
        this.lastDrawn++;
        const growth = 1 - Math.exp(-age * 4);
        const length = (65 + 100 * growth) * size;
        const lift = (9 + 11 * e.seed) * size * growth;
        const y = e.y - L.SCORETOP - Math.sin(age * 0.9 + e.seed * 3) * 4 * size;
        ctx.globalAlpha = fade * edge * e.weight * ending;
        // A soft body and a fine illuminated edge give each curl some depth.
        ctx.beginPath();
        ctx.moveTo(x, y);
        ctx.bezierCurveTo(x + length * 0.28, y - lift,
          x + length * 0.65, y + lift * 0.55, x + length, y - lift * 0.35);
        ctx.strokeStyle = colors.body;
        ctx.lineWidth = 7 * size;
        ctx.stroke();
        ctx.strokeStyle = colors.core;
        ctx.lineWidth = 1.6 * size;
        ctx.stroke();
        // Two neighbouring filaments separate as the trace relaxes.
        for (const side of [-1, 1]) {
          const spread = side * (2 + age * 3) * size;
          ctx.beginPath();
          ctx.moveTo(x + length * 0.04, y + spread * 0.2);
          ctx.bezierCurveTo(x + length * 0.3, y - lift + spread,
            x + length * 0.7, y + lift * 0.55 + spread,
            x + length * (0.92 + e.seed * 0.08), y - lift * 0.35 + spread * 0.65);
          ctx.strokeStyle = colors.fine;
          ctx.lineWidth = 0.65 * size;
          ctx.stroke();
        }
      }
      ctx.restore();
    }
    ctx.restore();
  }
}
