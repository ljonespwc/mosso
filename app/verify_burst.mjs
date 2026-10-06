import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { detectPatterns } from './patterns.mjs';
import { PatternRenderer } from './pattern-effects.mjs';
import { EnsembleBurst, selectBursts, BURST_LIFE, MAX_BURST_RAYS, BURST_GAP_SECONDS } from './ensemble-burst.mjs';

const app = path.dirname(fileURLToPath(import.meta.url));
function context() {
  const operations = [];
  const check = args => args.forEach(value => {
    if (typeof value === 'number') assert(Number.isFinite(value), 'finite canvas geometry');
  });
  return { operations, ctx: new Proxy({}, {
    get: (_, name) => (...args) => {
      check(args); operations.push([name, ...args]);
      if (name === 'createRadialGradient') return { addColorStop(...stop) { check(stop); operations.push(['stop', ...stop]); } };
    },
    set: (_, name, value) => {
      check([value]);
      operations.push([name, typeof value === 'object' ? 'gradient' : value]); return true;
    },
  }) };
}
const draw = (renderer, time, focus = null, reduced = false) => {
  const c = context(); renderer.draw(c.ctx, time, focus, reduced); return c.operations;
};
const pieces = [];
for (const directory of fs.readdirSync(path.join(app, 'pieces')).sort()) {
  const page = path.join(app, 'pieces', directory, 'index.html');
  if (!fs.existsSync(page)) continue;
  const html = fs.readFileSync(page, 'utf8');
  const assets = path.resolve(path.dirname(page), html.match(/data-assets="([^"]+)"/)?.[1] ?? 'assets');
  const data = JSON.parse(fs.readFileSync(path.join(assets, 'score.json'))), before = JSON.stringify(data);
  const parts = data.piece.parts.map(p => ({ ...p, rgb: p.color.slice(1).match(/../g).map(c => parseInt(c, 16)) }));
  const patterns = detectPatterns(data.notes, parts.length, data.piece.beats_per_bar), cues = JSON.stringify(patterns);
  const burst = new EnsembleBurst(patterns, data.layout, parts, data.piece.beats_per_bar);
  assert.deepEqual(selectBursts([...patterns.arrivals].reverse(), parts.length, data.piece.beats_per_bar), burst.events);
  for (let i = 0; i < burst.events.length; i++) {
    const e = burst.events[i];
    assert(e.bloomStrength > 0 && e.parts.length >= Math.max(3, Math.ceil(parts.length * 0.8)));
    if (i) {
      assert(e.start - burst.events[i - 1].start >= BURST_GAP_SECONDS);
      assert(e.beat - burst.events[i - 1].beat >= Math.max(16, data.piece.beats_per_bar * 16));
    }
  }
  // Replace only selected ensemble accents. Focus retains lane-local accents;
  // suppressing repeats never removes ordinary note attacks or other patterns.
  if (burst.events.length) {
    const sample = burst.events[0], time = sample.start + 0.15;
    const filtered = { ...patterns,
      arrivals: patterns.arrivals.filter(e => !burst.replacementIds.has(e.id)),
      events: patterns.events.filter(e => !burst.replacementIds.has(e.ensembleId)) };
    const expected = new PatternRenderer(filtered, data.layout, parts);
    const actual = new PatternRenderer(patterns, data.layout, parts);
    const a = context(), b = context();
    expected.draw(a.ctx, time, null, false, true);
    actual.draw(b.ctx, time, null, false, true, burst.replacementIds);
    assert.deepEqual(b.operations, a.operations, 'only selected ensemble accents are replaced');
    const c = context(), d = context();
    actual.draw(c.ctx, time, 0, false, true);
    actual.draw(d.ctx, time, 0, false, true, burst.replacementIds);
    assert.deepEqual(d.operations, c.operations, 'focus retains lane-local accents');
  }
  const end = data.layout.DURATION - data.layout.LEAD;
  for (const e of burst.events) {
    assert(patterns.arrivals.includes(e), 'the music supplies every trigger');
    for (const age of [0.035, 0.14, 0.45, 0.86]) {
      const time = e.start + age, frame = draw(burst, time);
      assert(burst.lastDrawn <= 1 && burst.lastRays <= MAX_BURST_RAYS);
      assert.equal(frame.filter(o => o[0] === 'stroke').length, burst.lastRays * 2);
      if (age >= BURST_LIFE) assert.deepEqual(frame, [], 'the burst clears in under one second');
      const clip = frame.find(o => o[0] === 'rect');
      if (clip) assert.deepEqual(clip, ['rect', 0, data.layout.TOP - data.layout.SCORETOP + 4,
        data.layout.CW, data.layout.BOTTOM - data.layout.TOP - 8], 'portraits stay outside the burst');
      draw(burst, 0); draw(burst, end / 2);
      assert.deepEqual(draw(burst, time), frame, 'forward and backward seeks reconstruct identical art');
      assert.deepEqual(draw(burst, time, 0), [], 'focus suppresses cross-row decoration');
      assert.deepEqual(draw(burst, time, null, true), [], 'reduced motion suppresses decoration');
    }
  }
  assert.deepEqual(draw(burst, -1), []);
  assert.deepEqual(draw(burst, end), [], 'no residual burst at recording end');
  assert.equal(JSON.stringify(data), before); assert.equal(JSON.stringify(patterns), cues);
  pieces.push({ piece: directory, parts: parts.length, bursts: burst.events.length,
    times: burst.events.map(e => +(e.start + data.layout.LEAD).toFixed(3)) });
}
for (const count of [4, 8, 18, 26, 36, 48, 128]) {
  const parts = Array.from({ length: count }, () => ({ rgb: [90, 180, 220] }));
  const layout = { TOP: 20, BOTTOM: 900, SCORETOP: 0, NOW: 400, LEFT: 0, CW: 1400, DURATION: 100, LEAD: 0 };
  const event = { id: 'fixture', start: 2, beat: 8, bloomStrength: 0.9,
    parts: parts.map((_, i) => i), events: parts.map((_, part) => ({ part, start: part === 0 ? 2.3 : 2 })) };
  const burst = new EnsembleBurst({ arrivals: [event] }, layout, parts, 4);
  const frame = draw(burst, 2.14);
  assert(frame.length > 0); assert(burst.lastRays <= MAX_BURST_RAYS);
  assert(!burst.lastParts.includes(0), 'a delayed participant never emits before its real onset');
  const second = new EnsembleBurst({ arrivals: [event] }, layout, parts, 4);
  assert.deepEqual(draw(second, 2.14), frame, 'reloading reconstructs the same rays');
}
console.log(JSON.stringify({ passed: true, burstLife: BURST_LIFE, maxRays: MAX_BURST_RAYS,
  sourceAndCuesUnchanged: true, deterministicSeekAndReload: true, focusAndReducedMotion: true,
  actualOnsetsOnly: true, finiteBoundedGeometry: true, pieces }, null, 2));
