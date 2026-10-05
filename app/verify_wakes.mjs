import assert from 'node:assert/strict';
import fs from 'node:fs';
import { LuminousWakes, WAKE_LIFE, MAX_WAKES_PER_PART } from './luminous-wakes.mjs';

const data = JSON.parse(fs.readFileSync(new URL('./assets/score.json', import.meta.url)));
const parts = data.piece.parts.map(p => ({ ...p, rgb: p.color.slice(1).match(/../g).map(c => parseInt(c, 16)) }));
const before = JSON.stringify(data);
const renderer = new LuminousWakes(data.notes, data.layout, parts);
// Compare temporal queries to a full scan at distant and backwards positions.
for (const t of [0, 0.36, 2, 20.2, 160, 375.9, 80, 4.4, 20.2, 380]) {
  for (let part = 0; part < parts.length; part++) {
    const expected = data.notes.filter(n => n.part === part && n.attack && !n.tie_stop &&
      n.start <= t && n.start > t - WAKE_LIFE).slice(-MAX_WAKES_PER_PART).map(n => n.id);
    assert.deepEqual(renderer.at(t, part).map(n => n.id), expected);
  }
}
assert.equal(JSON.stringify(data), before, 'prepared musical data is unchanged');

function drawAt(time, focus = null, reduced = false) {
  const operations = [];
  const ctx = new Proxy({}, {
    get: (_, name) => (...args) => {
      for (const n of args.filter(a => typeof a === 'number')) assert(Number.isFinite(n));
      operations.push([name, ...args]);
    },
    set: (_, name, value) => { operations.push([name, value]); return true; },
  });
  renderer.draw(ctx, time, focus, reduced);
  return operations;
}
const originalFrame = drawAt(20.2);
drawAt(301); drawAt(0.5); drawAt(20.2, 4);
assert.deepEqual(drawAt(20.2), originalFrame, 'replay produces identical geometry and opacity');
assert.deepEqual(drawAt(20.2, null, true), [], 'reduced motion draws no decorative wakes');
assert.equal(renderer.lastDrawn, 0);
const focused = drawAt(20.2, 4);
const clips = focused.filter(op => op[0] === 'rect');
assert.equal(clips.length, 1, 'focus emits in only one lane');
const [top, bottom] = renderer.bounds[4];
assert.deepEqual(clips[0].slice(1), [0, top - data.layout.SCORETOP + 4,
  data.layout.NOW - data.layout.LEFT - 3, bottom - top - 8]);
assert.equal(drawAt(-1).filter(op => op[0] === 'stroke').length, 0);
assert.equal(drawAt(380).filter(op => op[0] === 'stroke').length, 0, 'no stale trails after ending');
assert.deepEqual(drawAt(data.layout.DURATION - data.layout.LEAD), [], 'natural ending leaves no frozen wake');

// The rendering bound holds even for a dense score across many instruments.
for (const count of [1, 8, 18]) {
  const notes = Array.from({ length: 10000 }, (_, i) => ({
    id: String(i), part: i % count, start: i / 10000, y: 50, pitch: 60, attack: true,
  }));
  const r = new LuminousWakes(notes, { TOP: 0, BOTTOM: 100 * count }, Array(count).fill(parts[0]));
  for (let p = 0; p < count; p++) assert(r.at(1, p).length <= MAX_WAKES_PER_PART);
}
// Tied heads never become fresh decorative attacks; chords share brightness.
const fixture = new LuminousWakes([
  { id: 'a', part: 0, start: 0, y: 50, pitch: 60, attack: true },
  { id: 'chord', part: 0, start: 0, y: 60, pitch: 64, attack: true },
  { id: 'tie', part: 0, start: 1, y: 50, pitch: 60, attack: false, tie_stop: true },
], { TOP: 0, BOTTOM: 100 }, [parts[0]]);
assert.deepEqual(fixture.at(1, 0).map(n => n.id), ['a', 'chord']);
assert(fixture.lanes[0].every(n => n.weight < 1));
console.log(JSON.stringify({ passed: true, deterministicReplay: true, sourceUnchanged: true,
  tiesExcluded: true, chordsBalanced: true, focusAndReducedMotion: true,
  futureScoreClipped: true, maxWakesPerPart: MAX_WAKES_PER_PART }));
