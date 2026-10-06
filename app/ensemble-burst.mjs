// A short, open firework at the existing rare ensemble cues.
// Its rays are reconstructed from score time, never accumulated between frames.
export const BURST_LIFE = 0.85;
export const MAX_BURST_RAYS = 96;
export const BURST_GAP_SECONDS = 12;
const clamp = (x, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, x));
const smooth = x => { const u = clamp(x); return u * u * (3 - 2 * u); };
const rgba = (rgb, a) => `rgba(${rgb.join(',')},${a})`;
function seedFor(text) {
  let hash = 2166136261;
  for (const char of String(text)) hash = Math.imul(hash ^ char.charCodeAt(0), 16777619);
  return hash >>> 0;
}
function random(seed) {
  let state = seed || 1;
  return () => { state ^= state << 13; state ^= state >>> 17; state ^= state << 5; return (state >>> 0) / 4294967296; };
}

export function selectBursts(arrivals, partCount, beatsPerBar = 4) {
  // A full orchestral accent need not include every harp/percussion part.
  // Use only existing strong cues, with four fifths of the players joining.
  const minimum = Math.max(3, Math.ceil(partCount * 0.8));
  const ranked = arrivals.filter(e => e.bloomStrength > 0 && e.parts.length >= minimum)
    .slice().sort((a, b) => b.bloomStrength - a.bloomStrength || a.start - b.start);
  const chosen = [], gapBeats = Math.max(16, beatsPerBar * 16);
  for (const event of ranked) {
    if (chosen.every(other => Math.abs(event.start - other.start) >= BURST_GAP_SECONDS
      && Math.abs(event.beat - other.beat) >= gapBeats)) chosen.push(event);
  }
  return chosen.sort((a, b) => a.start - b.start);
}

export class EnsembleBurst {
  constructor(patterns, layout, parts, beatsPerBar) {
    this.layout = layout;
    this.events = selectBursts(patterns.arrivals, parts.length, beatsPerBar);
    this.replacementIds = new Set(this.events.map(e => e.id));
    this.colors = parts.map(p => ({
      body: rgba(p.rgb, 0.2),
      ray: rgba(p.rgb.map(c => Math.round(c * 0.7 + 255 * 0.3)), 0.92),
      tip: rgba(p.rgb.map(c => Math.round(c * 0.25 + 255 * 0.75)), 1),
    }));
    this.rays = new Map();
    for (const e of this.events) {
      const rand = random(seedFor(e.id)), count = Math.min(MAX_BURST_RAYS, Math.max(72, e.events.length));
      const rotation = rand() * Math.PI * 2;
      this.rays.set(e.id, Array.from({ length: count }, (_, i) => {
        const cue = e.events[i % e.events.length];
        const angle = rotation + (i + (rand() - 0.5) * 0.65) / count * Math.PI * 2;
        return { part: cue.part, start: cue.start, dx: Math.cos(angle), dy: Math.sin(angle),
          reach: 0.52 + rand() * 0.48, tail: 0.14 + rand() * 0.19, width: 0.8 + rand() * 0.9 };
      }));
    }
    this.lastDrawn = 0;
    this.lastRays = 0;
    this.lastParts = [];
  }

  at(time) {
    let lo = 0, hi = this.events.length;
    while (lo < hi) {
      const mid = (lo + hi) >> 1;
      if (this.events[mid].start <= time) lo = mid + 1;
      else hi = mid;
    }
    const event = this.events[lo - 1];
    return event && time < event.start + BURST_LIFE ? event : null;
  }

  draw(ctx, time, focusedPart, reducedMotion) {
    this.lastDrawn = 0;
    this.lastRays = 0;
    this.lastParts.length = 0;
    if (reducedMotion || focusedPart !== null) return;
    const e = this.at(time), L = this.layout;
    const ending = clamp((L.DURATION - L.LEAD - time) / 0.25);
    if (!e || !ending) return;
    const age = time - e.start;
    const fade = smooth(age / 0.025) * (1 - age / BURST_LIFE) ** 2.3 * ending;
    if (fade < 0.002) return;
    const top = L.TOP - L.SCORETOP, height = L.BOTTOM - L.TOP;
    const x = L.NOW - L.LEFT;
    const y = top + height * 0.5;
    const radiusX = Math.min(L.CW * 0.72, height * 1.05);
    const radiusY = height * 0.58;
    ctx.save();
    ctx.beginPath();
    // The accepted brief burst crosses the score,
    // behind its notation. The instrument portraits and controls stay clear.
    ctx.rect(0, top + 4, L.CW, height - 8);
    ctx.clip();
    ctx.lineCap = 'round';
    const core = Math.exp(-age * 28) * ending;
    if (core > 0.01) {
      const radius = 22 + 75 * (1 - Math.exp(-age * 20));
      const glow = ctx.createRadialGradient(x, y, 0, x, y, radius);
      glow.addColorStop(0, `rgba(255,249,220,${0.6 * core})`);
      glow.addColorStop(0.17, `rgba(255,224,170,${0.22 * core})`);
      glow.addColorStop(1, 'rgba(255,224,170,0)');
      ctx.fillStyle = glow;
      ctx.fillRect(x - radius, y - radius, radius * 2, radius * 2);
    }
    for (const ray of this.rays.get(e.id)) {
      const localAge = time - ray.start;
      if (localAge <= 0) continue;
      const emerge = smooth(localAge / 0.025);
      const travel = 1 - Math.exp(-localAge * 15);
      const reach = ray.reach * travel;
      const tail = Math.max(0, reach - ray.tail * (1 - age / BURST_LIFE));
      const drift = age * age * height * 0.035;
      const ax = x + ray.dx * radiusX * tail;
      const ay = y + ray.dy * radiusY * tail + drift;
      const bx = x + ray.dx * radiusX * reach;
      const by = y + ray.dy * radiusY * reach + drift;
      const colors = this.colors[ray.part];
      ctx.globalAlpha = fade * emerge;
      ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(bx, by);
      ctx.strokeStyle = colors.body; ctx.lineWidth = ray.width * 5; ctx.stroke();
      ctx.strokeStyle = colors.ray; ctx.lineWidth = ray.width; ctx.stroke();
      ctx.fillStyle = colors.tip;
      ctx.beginPath(); ctx.arc(bx, by, ray.width * 1.1, 0, Math.PI * 2); ctx.fill();
      this.lastRays++;
      if (!this.lastParts.includes(ray.part)) this.lastParts.push(ray.part);
    }
    this.lastDrawn = this.lastRays ? 1 : 0;
    ctx.restore();
  }
}
