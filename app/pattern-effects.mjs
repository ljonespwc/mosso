// These effects are pure functions of cue + audio time. No animation state or
// random generator can drift after a seek. All marks are clipped to their lane.
import { eventsAt, sustainsAt, HOLD_RELEASE } from "./patterns.mjs?v=blooms-2";
import { preparePartBounds } from "./score-layout.mjs";
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const color = (rgb, a) => `rgba(${rgb.join(",")},${clamp(a, 0, 1)})`;
export const MAX_EFFECT_LIFE = 0.68;
export const releaseStrength = (e) => e.kind === "repeat" && e.release && e.runLength >= 8
  ? 0.45 + 0.55 * clamp((e.runLength - 8) / 24, 0, 1) : 0;
function hash(s) {
  let h = 2166136261;
  for (const c of s) h = Math.imul(h ^ c.charCodeAt(0), 16777619);
  return h >>> 0;
}

// These are decorative tails, not sounding durations. About two nearby attacks
// may overlap, with a small visibility floor and a cap for sparse passages.
export function effectLife(e) {
  if (e.bloomStrength > 0 || releaseStrength(e)) {
    const bloom = e.bloomStrength > 0;
    const min = bloom ? 0.6 : 0.36, max = bloom ? MAX_EFFECT_LIFE : 0.52;
    return Number.isFinite(e.attackInterval) && e.attackInterval > 0
      ? clamp(e.attackInterval * 1.6 + (bloom ? 0.38 : 0.24), min, max) : max;
  }
  return ordinaryEffectLife(e);
}

function ordinaryEffectLife(e) {
  let min = 0.24, max = 0.44;
  if (e.kind === "direction") { min = 0.16; max = 0.38; }
  else if (e.kind === "repeat") {
    min = e.release ? 0.18 : 0.14;
    max = e.release ? 0.3 : 0.28;
  } else if (e.kind === "ensemble") { min = 0.26; max = 0.42; }
  return Number.isFinite(e.attackInterval) && e.attackInterval > 0
    ? clamp(e.attackInterval * 1.8 + 0.04, min, max) : max;
}

// A small fixed set of curved filaments opens, slows, then sheds its tails.
// Absolute cue time controls every point, including after a backwards seek.
function lightFan(ctx, e, age, life, x, y, size, rgb, bright, particles, top, bottom) {
  const bloom = e.bloomStrength > 0,
    strength = bloom ? e.bloomStrength : releaseStrength(e),
    u = age / life,
    reach = 1 - (1 - u) ** 3,
    fade = Math.min(1, age / 0.025) * (1 - u) ** 0.9,
    width = (bloom ? 80 : 48) * size * (0.75 + reach * 0.5),
    height = (bloom ? 25 : 19) * size;
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(width, height);
  const glow = ctx.createRadialGradient(0, 0, 0, 0, 0, 1);
  glow.addColorStop(0, color(bright, 0.36 * fade * strength));
  glow.addColorStop(0.35, color(rgb, 0.26 * fade * strength));
  glow.addColorStop(1, color(rgb, 0));
  ctx.fillStyle = glow;
  ctx.fillRect(-1, -1, 2, 2);
  ctx.restore();
  ctx.lineCap = "round";
  const pairs = particles.length / 2;
  for (let j = 0; j < particles.length; j++) {
    const seed = particles[j], side = j % 2 ? 1 : -1,
      band = Math.floor(j / 2) / (pairs - 1) * 2 - 1,
      length = (bloom ? 150 : 95) * size * (0.8 + (seed % 31) / 100) * (0.75 + strength * 0.25),
      room = band < 0 ? Math.max(0, y - top - 4) : Math.max(0, bottom - y - 4),
      lift = band * Math.min(room * 0.9, (bloom ? 38 : 29) * size),
      tail = Math.max(0, reach - (0.7 - u * 0.4));
    let px = x + side * length * tail,
      py = y + lift * Math.sin(tail * Math.PI * 0.8);
    // Nine tapered segments per filament; no particles or paths accumulate.
    for (let k = 1; k <= 9; k++) {
      const f = k / 9, v = tail + (reach - tail) * f,
        nx = x + side * length * v,
        ny = y + lift * Math.sin(v * Math.PI * 0.8);
      ctx.strokeStyle = color(f > 0.75 ? bright : rgb, fade * (0.18 + f * 1.05) * strength);
      ctx.lineWidth = (0.65 + f * 2) * size;
      ctx.beginPath();
      ctx.moveTo(px, py);
      ctx.lineTo(nx, ny);
      ctx.stroke();
      px = nx; py = ny;
    }
    ctx.fillStyle = color(bright, fade * strength);
    ctx.beginPath();
    ctx.ellipse(px, py, 2.2 * size, 1.3 * size, 0, 0, Math.PI * 2);
    ctx.fill();
  }
}

function directionalSparks(ctx, e, age, life, x, y, size, rgb, bright, particles) {
  const fade = (1 - age / life) ** 1.8,
    up = -e.direction;
  const glow = ctx.createRadialGradient(x, y, 0, x, y, 21 * size);
  glow.addColorStop(0, color(rgb, 0.36 * fade));
  glow.addColorStop(1, color(rgb, 0));
  ctx.fillStyle = glow;
  ctx.fillRect(x - 22 * size, y - 22 * size, 44 * size, 44 * size);
  // Five short fragments follow pitch direction, with no connecting lines
  // between notes and no extra flash on the end of a figure.
  for (let j = 0; j < 5; j++) {
    const h = particles[j],
      vx = ((h % 80) - 50) * size,
      vy = up * (55 + ((h >>> 8) % 90)) * size;
    const travel = (1 - Math.exp(-age * 3)) / 3,
      px = x + vx * travel,
      py = y + vy * travel;
    const length = (4 + ((h >>> 16) % 5)) * size * (0.65 + 0.35 * e.progress);
    ctx.save();
    ctx.translate(px, py);
    ctx.rotate(Math.atan2(vy, vx));
    ctx.fillStyle = color(bright, fade * 0.9);
    ctx.fillRect(-length, -1.15 * size, length, 2.3 * size);
    ctx.restore();
  }
}

function heldHalo(ctx, e, t, L, parts, size, bounds) {
  const age = t - e.start;
  // The note sprite supplies the crisp attack. This smaller glow only marks
  // the continuing sound, without an expanding ring or another pulse at ties.
  const attack = clamp(age / 0.035, 0, 1),
    release = clamp((e.end + HOLD_RELEASE - t) / HOLD_RELEASE, 0, 1);
  const level = attack * release;
  const radius = 12 * size,
    rgb = parts[e.part].rgb;
  let lo = 0,
    hi = e.segments.length;
  while (lo < hi) {
    const mid = (lo + hi) >> 1;
    if (e.segments[mid].start <= t) lo = mid + 1;
    else hi = mid;
  }
  const index = lo - 1;
  if (index < 0) return;
  const top = bounds[e.part][0] - L.SCORETOP + 3;
  const laneHeight = bounds[e.part][1] - bounds[e.part][0];
  ctx.save();
  ctx.beginPath();
  ctx.rect(0, top, L.CW, laneHeight - 6);
  ctx.clip();
  // Crossfade the notation heads at a tie without resetting the sound envelope.
  for (let i = Math.max(0, index - 1); i <= index; i++) {
    const s = e.segments[i];
    const transfer =
      i < index
        ? clamp((s.end + 0.12 - t) / 0.12, 0, 1)
        : i === 0
          ? 1
          : clamp((t - s.start) / 0.12, 0, 1);
    const opacity = level * transfer;
    if (opacity <= 0) continue;
    const x = L.NOW + (s.start - t) * L.SPEED - L.LEFT,
      y = s.y - L.SCORETOP;
    ctx.save();
    ctx.translate(x, y);
    ctx.scale(1.25, 0.8);
    const glow = ctx.createRadialGradient(0, 0, 0, 0, 0, radius * 1.4);
    glow.addColorStop(0, color(rgb, 0.3 * opacity));
    glow.addColorStop(0.48, color(rgb, 0.1 * opacity));
    glow.addColorStop(1, color(rgb, 0));
    ctx.fillStyle = glow;
    ctx.fillRect(-radius * 1.4, -radius * 1.4, radius * 2.8, radius * 2.8);
    ctx.restore();
  }
  ctx.restore();
}

export class PatternRenderer {
  constructor(patterns, layout, parts) {
    this.patterns = patterns;
    this.layout = layout;
    this.parts = parts;
    this.bounds = preparePartBounds(layout, parts.length);
    this.bright = parts.map((p) =>
      p.rgb.map((c) => Math.round(c * 0.55 + 255 * 0.45)),
    );
    this.directionBright = parts.map((p) =>
      p.rgb.map((c) => Math.round(c * 0.65 + 255 * 0.35)),
    );
    this.particleCache = new Map();
  }

  particles(event, count) {
    let values = this.particleCache.get(event.id);
    if (!values) {
      values = new Uint32Array(count);
      const seed = hash(event.id);
      for (let j = 0; j < count; j++) values[j] = hash(`${seed}:${j}`);
      // Fixed memory even after a long piece or repeated scrubbing.
      if (this.particleCache.size >= 256)
        this.particleCache.delete(this.particleCache.keys().next().value);
      this.particleCache.set(event.id, values);
    }
    return values;
  }

  draw(ctx, t, focusedPart, reducedMotion, suppressRepeats = false, sharedArrivals = null) {
    const { patterns, layout: L, parts, bounds } = this;
    if (reducedMotion) return;
    const size = clamp((L.LANE ?? (L.BOTTOM - L.TOP) / parts.length) / 101, 0.48, 1.25);
    for (const e of sustainsAt(patterns, t, focusedPart))
      heldHalo(ctx, e, t, L, parts, size, bounds);
    if (focusedPart === null)
      for (const arrival of eventsAt(patterns.arrivals, t, MAX_EFFECT_LIFE)) {
        if (sharedArrivals?.has(arrival.id)) continue;
        const age = t - arrival.start,
          life = effectLife(arrival);
        if (age < 0 || age >= life) continue;
        const fade = (1 - age / life) ** 1.7;
        // Every participating row lights together, with equal strength. The
        // collective pulse supplies scale without eight separate shock rings.
        for (const p of arrival.parts) {
          const rgb = parts[p].rgb,
            y = bounds[p][0] - L.SCORETOP + 3;
          const laneHeight = bounds[p][1] - bounds[p][0];
          const x = L.NOW - L.LEFT,
            width = (20 + 12 * (1 - fade) + (arrival.bloomStrength || 0) * 18) * size,
            g = ctx.createLinearGradient(x - width, 0, x + width, 0);
          g.addColorStop(0, color(rgb, 0));
          g.addColorStop(0.5, color(rgb, 0.24 * fade));
          g.addColorStop(1, color(rgb, 0));
          ctx.fillStyle = g;
          ctx.fillRect(x - width, y, width * 2, laneHeight - 6);
        }
      }
    for (const e of eventsAt(patterns.events, t, MAX_EFFECT_LIFE)) {
      if (focusedPart !== null && e.part !== focusedPart) continue;
      if (suppressRepeats && e.kind === 'repeat') continue;
      if (focusedPart === null && e.kind === 'ensemble' && sharedArrivals?.has(e.ensembleId)) continue;
      const charge = e.kind === "repeat" && !e.release;
      const life = focusedPart !== null && e.kind === "ensemble" ? ordinaryEffectLife(e) : effectLife(e),
        age = t - e.start;
      if (age < 0 || age >= life) continue;
      const u = age / life,
        fade = (1 - u) ** 1.7,
        rgb = parts[e.part].rgb;
      const x = L.NOW + (e.start - t) * L.SPEED - L.LEFT,
        y = e.y - L.SCORETOP;
      const top = bounds[e.part][0] - L.SCORETOP + 3;
      const laneHeight = bounds[e.part][1] - bounds[e.part][0];
      ctx.save();
      ctx.beginPath();
      ctx.rect(0, top, L.CW, laneHeight - 6);
      ctx.clip();
      const enhanced = (e.kind === "ensemble" && e.bloomStrength > 0 && focusedPart === null)
        || releaseStrength(e) > 0;
      if (enhanced) {
        lightFan(ctx, e, age, life, x, y, size, rgb, this.bright[e.part],
          this.particles(e.kind === "ensemble" ? { id: e.ensembleId } : e, e.kind === "ensemble" ? 8 : 6),
          top, top + laneHeight - 6);
      }
      if (e.kind === "direction") {
        directionalSparks(
          ctx,
          e,
          age,
          life,
          x,
          y,
          size,
          rgb,
          this.directionBright[e.part],
          this.particles(e, 5),
        );
        ctx.restore();
        continue;
      }
      const power = charge
        ? 0.3 + 0.7 * e.progress
        : e.kind === "ensemble"
          ? 0.85 + 0.3 * e.strength
          : e.kind === "entrance"
            ? e.initial ? 1 : 0.45 + 0.55 * clamp((e.silenceBeats - 2) / 6, 0, 1)
            : 0.85;
      const emphasis = e.kind === "entrance" ? 0.65 + 0.35 * power : 1;
      const expansion = 1 - (1 - u) ** 2;
      const radius = (charge ? 14 - 6 * e.progress + u * 6
        : e.kind === "repeat" ? 7 + expansion * 9
        : 9 + expansion * 23) * size * emphasis;
      const glowRadius = (charge ? 20 : e.kind === "repeat" ? 25
        : e.kind === "ensemble" ? 34 : 32) * size * emphasis;
      const glow = ctx.createRadialGradient(
        x,
        y,
        0,
        x,
        y,
        glowRadius,
      );
      glow.addColorStop(0, color(rgb, (charge ? 0.35 : 0.58) * fade * power));
      glow.addColorStop(0.35, color(rgb, 0.2 * fade * power));
      glow.addColorStop(1, color(rgb, 0));
      ctx.fillStyle = glow;
      ctx.fillRect(x - glowRadius, y - glowRadius, glowRadius * 2, glowRadius * 2);
      if (e.kind !== "ensemble") {
        ctx.lineWidth = (charge ? 1.5 : 1.7) * size;
        ctx.strokeStyle = color(rgb, fade * 0.8 * power);
        ctx.beginPath();
        if (e.kind === "repeat" && e.release) {
          // A compact four-sided pop closes the repeated figure.
          ctx.moveTo(x, y - radius * 0.7);
          ctx.lineTo(x + radius, y);
          ctx.lineTo(x, y + radius * 0.7);
          ctx.lineTo(x - radius, y);
          ctx.closePath();
        } else if (charge) {
          ctx.ellipse(x, y, radius, radius * 0.8, 0, 0, Math.PI * 2);
        } else {
          // One round entrance ring; first entries and long silences stand out.
          ctx.arc(x, y, radius, 0, Math.PI * 2);
        }
        ctx.stroke();
      }
      if (age < 0.065) {
        ctx.fillStyle = color([244, 253, 255], (1 - age / 0.065) * 0.85 * power);
        const w = (charge ? 4 + 3 * e.progress : e.kind === "ensemble" ? 10 : 7) * size * emphasis;
        ctx.beginPath();
        ctx.roundRect(x - w, y - 3.5 * size, w * 2, 7 * size, 2 * size);
        ctx.fill();
      }
      const count = enhanced ? 0 : charge ? 4 : e.kind === "ensemble" ? 8 : 6,
        particles = count ? this.particles(e, count) : [];
      for (let j = 0; j < count; j++) {
        const h = particles[j],
          side = j % 2 ? 1 : -1;
        const spread = (e.kind === "repeat" ? 0.55 : 0.8) * emphasis;
        const vx = side * (70 + (h % 160)) * size * spread,
          vy = (((h >>> 8) % 150) - 75) * size * spread;
        const drag = (1 - Math.exp(-age * 4)) / 4,
          px = x + vx * drag,
          py = y + vy * drag + 30 * age * age * size;
        const w = (2 + ((h >>> 16) % 4)) * size * (charge ? 0.65 : 1),
          rotation = ((h >>> 20) % 628) / 100 + age * side * 2;
        ctx.save();
        ctx.translate(px, py);
        ctx.rotate(rotation);
        ctx.fillStyle = color(this.bright[e.part], fade * (charge ? 0.6 : 0.9) * power);
        ctx.fillRect(-w, -w * 0.45, w * 2, w * 0.9);
        ctx.restore();
      }
      ctx.restore();
    }
  }
}
