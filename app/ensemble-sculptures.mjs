// Rare shared forms, selected from existing score-derived ensemble arrivals.
// Cross-row geometry is confined to the played score and reconstructed on seek.
import { preparePartBounds } from './score-layout.mjs';

export const SCULPTURE_LIFE = 2.4;
export const SCULPTURE_GAP_SECONDS = 12;
export const THREADS_PER_PART = 7;
const SEGMENTS = 32;
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const smooth = x => { const u = clamp(x); return u * u * (3 - 2 * u); };
const rgba = (rgb, a) => `rgba(${rgb.join(',')},${a})`;

export function selectSculptures(arrivals, partCount, beatsPerBar = 4) {
  const minimum = Math.max(3, Math.ceil(partCount * 0.875));
  const gapBeats = Math.max(16, beatsPerBar * 16);
  // Prefer the greatest rise in coordinated participation within a quiet
  // interval. This is a score-coordination measure, not instrument loudness.
  const ranked = arrivals.filter(e => e.bloomStrength > 0 && e.parts.length >= minimum)
    .slice().sort((a, b) => b.bloomStrength - a.bloomStrength || a.start - b.start);
  const chosen = [];
  for (const e of ranked) {
    if (chosen.every(other => Math.abs(e.start - other.start) >= SCULPTURE_GAP_SECONDS
      && Math.abs(e.beat - other.beat) >= gapBeats)) chosen.push(e);
  }
  return chosen.sort((a, b) => a.start - b.start);
}

export class EnsembleSculptures {
  constructor(patterns, layout, parts, beatsPerBar) {
    this.layout = layout;
    this.bounds = preparePartBounds(layout, parts.length);
    this.events = selectSculptures(patterns.arrivals, parts.length, beatsPerBar);
    this.replacementIds = new Set(this.events.map(e => e.id));
    this.colors = parts.map(p => ({
      body: rgba(p.rgb, 0.065),
      thread: rgba(p.rgb, 0.7),
      edge: rgba(p.rgb.map(c => Math.round(c * 0.6 + 255 * 0.4)), 0.85),
    }));
    this.x = new Float64Array(SEGMENTS + 1);
    this.y = new Float64Array(SEGMENTS + 1);
    this.lastDrawn = 0;
    this.lastParts = [];
  }

  at(time) {
    let lo = 0, hi = this.events.length;
    while (lo < hi) {
      const mid = (lo + hi) >> 1;
      if (this.events[mid].start <= time) lo = mid + 1;
      else hi = mid;
    }
    const e = this.events[lo - 1];
    return e && time < e.start + SCULPTURE_LIFE ? e : null;
  }

  draw(ctx, time, focusedPart, reducedMotion) {
    this.lastDrawn = 0;
    this.lastParts.length = 0;
    // Focus returns to the existing lane-local treatment. Shared sculpture
    // must not illuminate dimmed rows or imply isolated instrument audio.
    if (reducedMotion || focusedPart !== null) return;
    const e = this.at(time), L = this.layout;
    const ending = clamp((L.DURATION - L.LEAD - time) / 0.7);
    if (!e || !ending) return;
    const age = time - e.start;
    const fade = smooth(age / 0.12) * (1 - smooth((age - 0.65) / (SCULPTURE_LIFE - 0.65))) * ending;
    if (fade < 0.003) return;
    const now = L.NOW - L.LEFT;
    const opening = 1 - (1 - clamp(age / 0.55)) ** 3;
    const relax = smooth((age - 0.8) / 1.3);
    const size = clamp((L.BOTTOM - L.TOP) / this.bounds.length / 101, 0.45, 1.2);
    let upper = Infinity, lower = -Infinity;
    for (const cue of e.events) {
      upper = Math.min(upper, cue.y);
      lower = Math.max(lower, cue.y);
    }
    const centre = (upper + lower) / 2 - L.SCORETOP;
    const length = Math.min(now - 30, 265 * size) * opening * (1 + relax * 0.1);
    const anchor = now - 9 - age * L.SPEED * 0.12;
    ctx.save();
    ctx.beginPath();
    // Shared arrivals may cross rows; keep the entire sculpture behind played
    // notation, clear of names and future notes.
    ctx.rect(0, L.TOP - L.SCORETOP + 4, Math.max(0, now - 3), L.BOTTOM - L.TOP - 8);
    ctx.clip();
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    for (const cue of e.events) {
      const localAge = time - cue.start;
      if (localAge <= 0) continue;
      const colors = this.colors[cue.part];
      const [top, bottom] = this.bounds[cue.part];
      const origin = clamp(cue.y, top + 8, bottom - 8) - L.SCORETOP;
      this.lastParts.push(cue.part);
      const opacity = fade * smooth(localAge / 0.08) * (0.78 + e.bloomStrength * 0.22);
      for (let j = 0; j < THREADS_PER_PART; j++) {
        const thread = j - (THREADS_PER_PART - 1) / 2;
        for (let k = 0; k <= SEGMENTS; k++) {
          const u = k / SEGMENTS, arch = Math.sin(Math.PI * u);
          const fold = smooth(u) * opening * (0.86 - relax * 0.64);
          this.x[k] = anchor - length * u + arch * thread * 1.1 * size;
          this.y[k] = origin + (centre - origin) * fold
            + arch * thread * (2.3 + relax * 2.5) * size
            + Math.sin(u * Math.PI * 2 + j * 0.55) * arch * (4 + relax * 12) * size;
        }
        ctx.globalAlpha = opacity;
        ctx.beginPath();
        ctx.moveTo(this.x[0], this.y[0]);
        for (let k = 1; k <= SEGMENTS; k++) ctx.lineTo(this.x[k], this.y[k]);
        ctx.strokeStyle = colors.body;
        ctx.lineWidth = 7 * size;
        ctx.stroke();
        ctx.strokeStyle = j % 3 === 0 ? colors.edge : colors.thread;
        ctx.lineWidth = (j % 3 === 0 ? 1.45 : 0.9) * size;
        ctx.stroke();
      }
    }
    this.lastDrawn = this.lastParts.length ? 1 : 0;
    ctx.restore();
  }
}
