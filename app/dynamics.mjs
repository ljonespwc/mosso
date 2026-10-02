// Prepared recording energy, sampled against absolute audio time. No score
// interpretation, live analysis, or accumulated animation state.
export function energyAt(envelope, time) {
  if (!envelope || !Number.isFinite(time)) return 0;
  const index = time / envelope.step;
  if (index < 0 || index > envelope.values.length - 1) return 0;
  const i = Math.floor(index), f = index - i;
  return envelope.values[i] * (1 - f) +
    envelope.values[Math.min(i + 1, envelope.values.length - 1)] * f;
}

export function validEnergy(envelope) {
  return Number.isFinite(envelope?.step) && envelope.step > 0 &&
    Array.isArray(envelope.values) && envelope.values.length > 1 &&
    envelope.values.every(v => Number.isFinite(v) && v >= 0 && v <= 1);
}

function glow(color) {
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 128;
  const c = canvas.getContext("2d"), g = c.createRadialGradient(64, 64, 0, 64, 64, 64);
  g.addColorStop(0, color + "dd");
  g.addColorStop(.3, color + "66");
  g.addColorStop(1, color + "00");
  c.fillStyle = g;
  c.fillRect(0, 0, 128, 128);
  return canvas;
}

export class DynamicsRenderer {
  constructor(layout, envelope) {
    this.layout = layout;
    this.envelope = validEnergy(envelope) ? envelope : null;
    this.blue = glow("#559cb5");
    this.gold = glow("#b09362");
  }

  draw(ctx, time, focusedPart, reducedMotion) {
    const energy = energyAt(this.envelope, time);
    if (energy <= .002) return;
    const L = this.layout;
    ctx.save();
    ctx.beginPath();
    ctx.rect(35, L.SCORETOP, L.W - 70, L.BOTTOM - L.SCORETOP);
    ctx.clip();
    // Focus reduces this global cue; it never represents solo volume.
    const opacity = energy * (focusedPart === null ? .38 : .12);
    const breadth = reducedMotion ? 1 : .65 + energy * .55;
    const bloom = (sprite, x, y, w, h, alpha) => {
      ctx.globalAlpha = alpha;
      ctx.drawImage(sprite, x - w / 2, y - h / 2, w, h);
    };
    bloom(this.blue, L.NOW, L.SCORETOP + 35, L.CW * breadth, 430, opacity);
    bloom(this.gold, L.NOW + 160, L.BOTTOM + 40, L.CW * breadth, 520, opacity * .9);
    bloom(this.blue, L.RIGHT + 35, (L.TOP + L.BOTTOM) / 2, 400 * breadth, L.CH, opacity * .65);
    ctx.restore();
  }
}
