// One developing form per score-derived repeated figure. Every point depends
// on musical cue time, so seeking reconstructs the same braid and release.
import { preparePartBounds } from './score-layout.mjs';

export const WEAVE_RELEASE = 1.05;
export const MAX_WEAVE_STRANDS = 20;
export const MAX_WEAVES_PER_PART = 2;
const SEGMENTS = 24;
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const smooth = x => { const u = clamp(x); return u * u * (3 - 2 * u); };
const color = (rgb, a) => `rgba(${rgb.join(',')},${a})`;

function upperBound(items, time, key) {
  let lo = 0, hi = items.length;
  while (lo < hi) {
    const mid = (lo + hi) >> 1;
    if ((key ? items[mid][key] : items[mid]) <= time) lo = mid + 1;
    else hi = mid;
  }
  return lo;
}

export class WovenRepeats {
  constructor(patterns, notes, layout, parts) {
    this.layout = layout;
    this.bounds = preparePartBounds(layout, parts.length);
    this.lanes = parts.map(() => []);
    this.colors = parts.map(p => ({
      body: color(p.rgb, 0.12),
      thread: color(p.rgb, 0.82),
      edge: color(p.rgb.map(c => Math.round(c * 0.55 + 255 * 0.45)), 0.95),
    }));
    const byId = new Map(notes.map(n => [n.id, n]));
    for (const source of patterns.runs) {
      const groups = new Map();
      for (const id of source.noteIds) {
        const n = byId.get(id);
        if (!n?.attack || n.tie_stop) continue;
        const beat = Math.round(n.beat * 1e5);
        if (!groups.has(beat)) groups.set(beat, []);
        groups.get(beat).push(n);
      }
      const attacks = [...groups.values()].map(ns => ({
        time: Math.min(...ns.map(n => n.start)),
        end: Math.max(...ns.map(n => n.end)),
        y: ns.reduce((sum, n) => sum + n.y, 0) / ns.length,
      })).sort((a, b) => a.time - b.time);
      if (attacks.length < 4) continue;
      const first = attacks[0], last = attacks.at(-1);
      this.lanes[source.part].push({
        part: source.part, start: first.time, times: attacks.map(a => a.time),
        y: first.y, confirmedEnd: source.confirmedEnd === true,
        release: last.time, end: last.end,
        // A cut-off figure settles quietly; it never opens into a release fan.
        expires: (source.confirmedEnd ? last.time : last.end) + WEAVE_RELEASE,
      });
    }
    for (const lane of this.lanes) lane.sort((a, b) => a.start - b.start);
    this.visible = [];
    this.x = new Float64Array(SEGMENTS + 1);
    this.y = new Float64Array(SEGMENTS + 1);
    this.lastDrawn = 0;
    this.lastStrands = 0;
  }

  at(time, part, result = this.visible) {
    result.length = 0;
    const lane = this.lanes[part], end = upperBound(lane, time, 'start');
    for (let i = Math.max(0, end - MAX_WEAVES_PER_PART); i < end; i++)
      if (time < lane[i].expires) result.push(lane[i]);
    return result;
  }

  draw(ctx, time, focusedPart, reducedMotion) {
    this.lastDrawn = 0;
    this.lastStrands = 0;
    if (reducedMotion) return;
    const L = this.layout;
    const ending = clamp((L.DURATION - L.LEAD - time) / 0.7);
    if (!ending) return;
    const now = L.NOW - L.LEFT;
    ctx.save();
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    for (let part = 0; part < this.lanes.length; part++) {
      if (focusedPart !== null && part !== focusedPart) continue;
      const [top, bottom] = this.bounds[part], height = bottom - top;
      const size = clamp(height / 101, 0.45, 1.2), colors = this.colors[part];
      ctx.save();
      ctx.beginPath();
      ctx.rect(0, top - L.SCORETOP + 4, Math.max(0, now - 3), height - 8);
      ctx.clip();
      for (const run of this.at(time, part)) {
        const count = upperBound(run.times, time);
        const strands = Math.min(count, MAX_WEAVE_STRANDS);
        const progress = clamp((count - 1) / 15);
        const age = time - run.start;
        const after = Math.max(0, time - (run.confirmedEnd ? run.release : run.end));
        const opening = run.confirmedEnd ? smooth(after / 0.72) : 0;
        const fade = smooth(age / 0.1) * (1 - clamp(after / WEAVE_RELEASE)) ** 1.25 * ending;
        if (fade < 0.004) continue;
        this.lastDrawn++;
        const pulse = Math.exp(-(time - run.times[count - 1]) * 18);
        const length = (105 + 95 * smooth(age / 0.85) + 55 * opening) * size;
        const anchor = now - (12 + after * L.SPEED * 0.45) * size;
        // Centre outlying pitches inside their row so the fan has room to open.
        const centre = clamp(run.y, top + height * 0.27, bottom - height * 0.27) - L.SCORETOP;
        const room = Math.min(centre - (top - L.SCORETOP) - 5, bottom - L.SCORETOP - centre - 5);
        const amplitude = (9 + progress * 7 + pulse * 2) * size;
        const opacity = fade * (0.68 + progress * 0.32) / Math.sqrt(Math.max(1, strands * 0.42));
        for (let j = 0; j < strands; j++) {
          const emerge = smooth((time - run.times[j]) / 0.1);
          if (!emerge) continue;
          this.lastStrands++;
          // A fixed strand identity prevents earlier threads from jumping as
          // new attacks join. Release preserves each thread's own trajectory.
          const phase = j * 2.399963;
          const band = Math.sin(phase + 0.8);
          for (let k = 0; k <= SEGMENTS; k++) {
            const u = k / SEGMENTS;
            const envelope = Math.sin(Math.PI * u) ** 0.7;
            const braid = Math.sin(u * Math.PI * 3.5 + phase + Math.min(age, run.release - run.start) * 0.6);
            this.x[k] = anchor - length * u;
            this.y[k] = centre + braid * amplitude * envelope * (1 - opening * 0.85)
              + band * room * 0.88 * opening * Math.sin(u * Math.PI * 0.62)
              + band * 2 * size * (1 - u);
          }
          ctx.globalAlpha = opacity * emerge;
          ctx.beginPath();
          ctx.moveTo(this.x[0], this.y[0]);
          for (let k = 1; k <= SEGMENTS; k++) ctx.lineTo(this.x[k], this.y[k]);
          ctx.strokeStyle = colors.body;
          ctx.lineWidth = 6 * size;
          ctx.stroke();
          ctx.strokeStyle = j % 3 === 0 ? colors.edge : colors.thread;
          ctx.lineWidth = (j % 3 === 0 ? 1.5 : 1.05) * size;
          ctx.stroke();
        }
      }
      ctx.restore();
    }
    ctx.restore();
  }
}
