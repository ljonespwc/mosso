import assert from 'node:assert/strict';
import fs from 'node:fs';
import { detectPatterns } from './patterns.mjs';
import { PatternRenderer } from './pattern-effects.mjs';
import { EnsembleSculptures, selectSculptures, SCULPTURE_LIFE, SCULPTURE_GAP_SECONDS, THREADS_PER_PART } from './ensemble-sculptures.mjs';

const data = JSON.parse(fs.readFileSync(new URL('./assets/score.json', import.meta.url)));
const source = JSON.stringify(data);
const parts = data.piece.parts.map(p => ({ ...p, rgb: p.color.slice(1).match(/../g).map(c => parseInt(c, 16)) }));
const patterns = detectPatterns(data.notes, parts.length, data.piece.beats_per_bar);
const originalCues = JSON.stringify(patterns);
const sculpture = new EnsembleSculptures(patterns, data.layout, parts, data.piece.beats_per_bar);
assert.equal(JSON.stringify(data), source);
assert.equal(JSON.stringify(patterns), originalCues, 'selection never changes musical cues');
assert(sculpture.events.length > 0 && sculpture.events.length < patterns.arrivals.length / 3, 'shared forms remain rare');
for (let i = 0; i < sculpture.events.length; i++) {
  const e = sculpture.events[i];
  assert(patterns.arrivals.includes(e), 'every sculpture has a real ensemble cue');
  assert(e.parts.length >= Math.ceil(parts.length * 0.875));
  if (i) {
    assert(e.start - sculpture.events[i - 1].start >= SCULPTURE_GAP_SECONDS);
    assert(e.beat - sculpture.events[i - 1].beat >= data.piece.beats_per_bar * 16);
  }
}
// Musical spacing and broad participation apply to any supported part count.
for (const count of [1, 4, 8, 13, 18]) {
  const all = Array.from({ length: count }, (_, i) => i);
  const arrivals = [
    { id: 'a', start: 2, beat: 8, bloomStrength: 0.7, parts: all },
    { id: 'b', start: 4, beat: 16, bloomStrength: 0.9, parts: all },
    { id: 'c', start: 30, beat: 120, bloomStrength: 0.8, parts: all },
  ];
  assert.deepEqual(selectSculptures(arrivals, count).map(e => e.id), count === 1 ? [] : ['b', 'c']);
  assert.deepEqual(selectSculptures([...arrivals].reverse(), count), selectSculptures(arrivals, count));
}
assert.deepEqual(selectSculptures([], 8), []);
const sample = sculpture.events[0];
for (const t of [0, sample.start, sample.start + 0.5, 200, 375, 3, sample.start + SCULPTURE_LIFE]) {
  assert.equal(sculpture.at(t), sculpture.events.find(e => e.start <= t && t < e.start + SCULPTURE_LIFE) ?? null);
}

function context() {
  const operations = [];
  return { operations, ctx: new Proxy({}, {
    get: (_, name) => (...args) => {
      for (const value of args) if (typeof value === 'number') assert(Number.isFinite(value));
      operations.push([name, ...args]);
      if (name === 'createRadialGradient' || name === 'createLinearGradient')
        return { stops: [], addColorStop(...stop) { this.stops.push(stop); } };
    },
    set: (_, name, value) => { operations.push([name, value?.stops ? { stops: value.stops } : value]); return true; },
  }) };
}
const draw = (t, focus = null, reduced = false) => {
  const c = context(); sculpture.draw(c.ctx, t, focus, reduced); return c.operations;
};
const t = sample.start + 0.5, frame = draw(t);
assert(frame.some(op => op[0] === 'stroke'), 'visible shared geometry');
assert.deepEqual(sculpture.lastParts, sample.events.map(e => e.part), 'only participating parts contribute');
assert.equal(frame.filter(op => op[0] === 'stroke').length, sample.parts.length * THREADS_PER_PART * 2);
assert.deepEqual(frame.filter(op => op[0] === 'rect'), [['rect', 0, data.layout.TOP - data.layout.SCORETOP + 4,
  data.layout.NOW - data.layout.LEFT - 3, data.layout.BOTTOM - data.layout.TOP - 8]], 'shared geometry stays inside played score');
draw(201); draw(5); draw(t, 0);
assert.deepEqual(draw(t), frame, 'seek history cannot alter geometry');
assert.deepEqual(draw(t, 0), [], 'focus suppresses all cross-row art');
assert.deepEqual(draw(t, null, true), [], 'reduced motion suppresses sculpture');
assert.deepEqual(draw(sample.start - 0.001), [], 'no anticipatory attacks');
assert.deepEqual(draw(sample.start + SCULPTURE_LIFE), [], 'no stale sculpture');
assert.deepEqual(draw(data.layout.DURATION - data.layout.LEAD), [], 'recording ends with no residual shape');

// A participant with a later aligned onset cannot emit early, even if the
// group's earliest part has begun. This fixture reuses real cue structure.
const later = { ...sample, events: sample.events.map((e, i) => i ? e : { ...e, start: e.start + 0.4 }) };
const staggered = new EnsembleSculptures({ arrivals: [later] }, data.layout, parts, 4);
staggered.draw(context().ctx, sample.start + 0.2, null, false);
assert(!staggered.lastParts.includes(later.events[0].part));

for (const count of [4, 13, 18]) {
  const syntheticParts = Array.from({ length: count }, () => parts[0]);
  const layout = { ...data.layout, TOP: 0, BOTTOM: count * 100, SCORETOP: 0 };
  const events = syntheticParts.map((_, part) => ({ part, start: 2, y: part * 100 + 50 }));
  const fixture = { id: 'wide', start: 2, beat: 8, bloomStrength: 0.9,
    parts: events.map(e => e.part), events };
  const renderer = new EnsembleSculptures({ arrivals: [fixture] }, layout, syntheticParts, 4);
  const c = context(); renderer.draw(c.ctx, 2.5, null, false);
  assert.equal(renderer.lastParts.length, count);
  assert.equal(c.operations.filter(op => op[0] === 'stroke').length, count * THREADS_PER_PART * 2);
}

// The combined view replaces only selected ensemble accents. Others, including
// every focused-lane accent, use the accepted renderer unchanged.
const filtered = { ...patterns,
  arrivals: patterns.arrivals.filter(e => !sculpture.replacementIds.has(e.id)),
  events: patterns.events.filter(e => !sculpture.replacementIds.has(e.ensembleId)),
};
const expected = new PatternRenderer(filtered, data.layout, parts);
const actual = new PatternRenderer(patterns, data.layout, parts);
const a = context(), b = context();
expected.draw(a.ctx, sample.start + 0.15, null, false, true);
actual.draw(b.ctx, sample.start + 0.15, null, false, true, sculpture.replacementIds);
assert.deepEqual(b.operations, a.operations);
const c = context(), d = context();
actual.draw(c.ctx, sample.start + 0.15, 0, false, true);
actual.draw(d.ctx, sample.start + 0.15, 0, false, true, sculpture.replacementIds);
assert.deepEqual(d.operations, c.operations, 'focus retains its original lane-local ensemble treatment');
console.log(JSON.stringify({ passed: true, sourceAndCuesUnchanged: true, selectedArrivals: sculpture.events.length,
  deterministicSelectionAndReplay: true, broadParticipation: true, rareAndSpaced: true,
  actualOnsetsOnly: true, playedScoreClipping: true, focusAndReducedMotion: true,
  boundedDrawing: true, selectiveReplacement: true }));
