import assert from 'node:assert/strict';
import fs from 'node:fs';
import { detectPatterns } from './patterns.mjs';
import { PatternRenderer } from './pattern-effects.mjs';
import { WovenRepeats, MAX_WEAVE_STRANDS, MAX_WEAVES_PER_PART } from './woven-repeats.mjs';

const data = JSON.parse(fs.readFileSync(new URL('./assets/score.json', import.meta.url)));
const source = JSON.stringify(data);
const parts = data.piece.parts.map(p => ({ ...p, rgb: p.color.slice(1).match(/../g).map(c => parseInt(c, 16)) }));
const patterns = detectPatterns(data.notes, parts.length, data.piece.beats_per_bar);
const w = new WovenRepeats(patterns, data.notes, data.layout, parts);
assert.equal(JSON.stringify(data), source, 'score is unchanged');
assert.equal(w.lanes.flat().length, patterns.runs.length, 'every detected repeated figure is represented');

// Compare indexed queries to a full scan, including arbitrary backward seeks.
for (const t of [0, 15.3, 20.2, 100, 250, 374, 5, 15.3]) {
  for (let part = 0; part < parts.length; part++) {
    const eligible = w.lanes[part].filter(r => r.start <= t).slice(-MAX_WEAVES_PER_PART);
    assert.deepEqual(w.at(t, part), eligible.filter(r => t < r.expires));
  }
}

function context() {
  const operations = [];
  return { operations, ctx: new Proxy({}, {
    get: (_, name) => (...args) => {
      for (const a of args) if (typeof a === 'number') assert(Number.isFinite(a), `${name}: finite geometry`);
      operations.push([name, ...args]);
      if (name === 'createRadialGradient' || name === 'createLinearGradient') return { addColorStop() {} };
    },
    set: (_, name, value) => { operations.push([name, value]); return true; },
  }) };
}
const draw = (r, t, focus = null, reduced = false) => {
  const c = context(); r.draw(c.ctx, t, focus, reduced); return c.operations;
};
const sample = w.lanes.flat().find(r => r.confirmedEnd && r.times.length >= 12);
const time = sample.release - 0.08;
const frame = draw(w, time);
draw(w, 300); draw(w, 0); draw(w, time, 1);
assert.deepEqual(draw(w, time), frame, 'replay is deterministic');
assert.deepEqual(draw(w, time, null, true), [], 'reduced motion adds nothing');
assert.equal(w.lastDrawn, 0);
assert.deepEqual(draw(w, data.layout.DURATION - data.layout.LEAD), [], 'no frozen form at recording end');
assert.equal(draw(w, -1).filter(op => op[0] === 'stroke').length, 0, 'no future attacks');

const clips = draw(w, time, sample.part).filter(op => op[0] === 'rect');
const [top, bottom] = w.bounds[sample.part];
assert.deepEqual(clips, [['rect', 0, top - data.layout.SCORETOP + 4,
  data.layout.NOW - data.layout.LEFT - 3, bottom - top - 8]], 'only focused lane and past score receive the weave');
assert(w.lastDrawn <= MAX_WEAVES_PER_PART);
assert(w.lastStrands <= MAX_WEAVE_STRANDS * MAX_WEAVES_PER_PART);

const note = (id, beat, pitch = 60, extra = {}) => ({ id, part: 0, beat, pitch,
  duration: 0.5, start: beat * 0.3, end: (beat + 0.5) * 0.3, y: 50,
  attack: true, tie_stop: false, ...extra });
const repeat = Array.from({ length: 12 }, (_, i) => note(`n${i}`, i * 0.5));
const layout = { TOP: 0, BOTTOM: 100, SCORETOP: 0, NOW: 350, LEFT: 0, SPEED: 100, DURATION: 50, LEAD: 0 };
const prepare = notes => new WovenRepeats(detectPatterns(notes, 1), notes, layout, [parts[0]]);
const truncated = prepare(repeat);
assert.equal(truncated.lanes[0][0].confirmedEnd, false, 'truncated repetitions never unfurl');
const confirmed = prepare([...repeat, note('next', 6, 62)]);
assert.equal(confirmed.lanes[0][0].confirmedEnd, true);
assert.equal(confirmed.lanes[0][0].release, repeat.at(-1).start, 'release uses existing final-attack cue');
draw(confirmed, repeat[0].start + 0.11);
assert.equal(confirmed.lastStrands, 1, 'one strand after one onset');
draw(confirmed, repeat[5].start + 0.11);
assert.equal(confirmed.lastStrands, 6, 'successive attacks add strands');
assert.notDeepEqual(draw(confirmed, 2), draw(truncated, 2), 'confirmed release opens while a truncated figure only settles');
const chord = repeat.flatMap(n => [n, { ...n, id: `${n.id}-chord`, pitch: 64, y: 55 }]);
assert.equal(prepare(chord).lanes[0][0].times.length, 12, 'chord heads are one strand per onset');
const tied = repeat.slice(0, 3).concat(note('tie', 1.5, 60, { attack: false, tie_stop: true }));
assert.equal(prepare(tied).lanes[0].length, 0, 'ties cannot manufacture a repeat');

// Synthetic long, fast figure: the mesh never grows with the full note count.
const dense = Array.from({ length: 2000 }, (_, i) => note(`d${i}`, i * 0.5,
  60, { start: i / 100, end: (i + 1) / 100 }));
const bounded = prepare(dense);
draw(bounded, 15);
assert.equal(bounded.lastStrands, MAX_WEAVE_STRANDS);

// The new view suppresses only repeat accents; all other accepted effects stay.
const filtered = { ...patterns, events: patterns.events.filter(e => e.kind !== 'repeat') };
const ordinary = new PatternRenderer(filtered, data.layout, parts);
const experimental = new PatternRenderer(patterns, data.layout, parts);
const a = context(), b = context();
ordinary.draw(a.ctx, time, null, false);
experimental.draw(b.ctx, time, null, false, true);
assert.deepEqual(b.operations, a.operations, 'replacement preserves non-repeat effects');
console.log(JSON.stringify({ passed: true, sourceUnchanged: true, deterministicReplay: true,
  tiesAndChords: true, confirmedReleasesOnly: true, incrementalStrands: true,
  focusAndReducedMotion: true, boundedGeometry: true, otherEffectsPreserved: true }));
