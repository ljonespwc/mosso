// Exercise the accepted effects against every packaged movement, including
// sparse scores, grand staves, and the full eighteen-part orchestra.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { detectPatterns } from './patterns.mjs';
import { LuminousWakes, MAX_WAKES_PER_PART } from './luminous-wakes.mjs';
import { WovenRepeats, MAX_WEAVE_STRANDS, MAX_WEAVES_PER_PART } from './woven-repeats.mjs';
import { EnsembleSculptures, THREADS_PER_PART } from './ensemble-sculptures.mjs';

const app = path.dirname(fileURLToPath(import.meta.url));
const results = [];
function context() {
  const operations = [];
  const check = values => values.forEach(value => {
    if (typeof value === 'number') assert(Number.isFinite(value), 'finite canvas geometry');
  });
  return { operations, ctx: new Proxy({}, {
    get: (_, name) => (...args) => { check(args); operations.push([name, ...args]); },
    set: (_, name, value) => { check([value]); operations.push([name, value]); return true; },
  }) };
}

// A prepared preview can exercise the same checks before joining the library.
const targets = process.argv[2] ? [{ score: path.resolve(process.argv[2]) }] :
  fs.readdirSync(path.join(app, 'pieces')).sort().flatMap(slug => {
    const page = path.join(app, 'pieces', slug, 'index.html');
    if (!fs.existsSync(page)) return [];
    const html = fs.readFileSync(page, 'utf8');
    return [{ slug, page, score: path.join(path.resolve(path.dirname(page), html.match(/data-assets="([^"]+)"/)?.[1] ?? 'assets'), 'score.json') }];
  });
for (const target of targets) {
  const filename = target.score;
  const assets = path.dirname(filename);
  const slug = target.slug ?? path.basename(path.dirname(assets));
  const data = JSON.parse(fs.readFileSync(filename));
  const source = JSON.stringify(data);
  const parts = data.piece.parts.map(p => ({ ...p,
    rgb: p.color.slice(1).match(/../g).map(c => parseInt(c, 16)),
  }));
  const patterns = detectPatterns(data.notes, parts.length, data.piece.beats_per_bar);
  const cues = JSON.stringify(patterns);
  const wakes = new LuminousWakes(data.notes, data.layout, parts);
  const weave = new WovenRepeats(patterns, data.notes, data.layout, parts);
  const sculpture = new EnsembleSculptures(patterns, data.layout, parts, data.piece.beats_per_bar);
  const end = data.layout.DURATION - data.layout.LEAD;
  const times = [...new Set([
    ...Array.from({ length: 21 }, (_, i) => end * i / 20),
    ...sculpture.events.map(e => Math.min(end, e.start + 0.5)),
    ...weave.lanes.flat().slice(0, 8).map(e => Math.min(end, e.release + 0.3)),
  ])];
  let peakWakes = 0, peakStrands = 0;
  for (const t of times) {
    for (const renderer of [wakes, weave, sculpture]) {
      const full = context(); renderer.draw(full.ctx, t, null, false);
      const focused = context(); renderer.draw(focused.ctx, t, parts.length - 1, false);
      if (renderer === sculpture) assert.deepEqual(focused.operations, [], 'no cross-row art during focus');
      else {
        const [top, bottom] = renderer.bounds.at(-1);
        assert(focused.operations.filter(o => o[0] === 'rect').every(o =>
          o[2] === top - data.layout.SCORETOP + 4 && o[4] === bottom - top - 8), 'focus clips only its lane');
      }
      renderer.draw(context().ctx, end / 3, null, false);
      const replay = context(); renderer.draw(replay.ctx, t, null, false);
      assert.deepEqual(replay.operations, full.operations, `${slug}: deterministic seek at ${t}`);
    }
    assert(wakes.lastDrawn <= parts.length * MAX_WAKES_PER_PART);
    assert(weave.lastDrawn <= parts.length * MAX_WEAVES_PER_PART);
    assert(weave.lastStrands <= parts.length * MAX_WEAVES_PER_PART * MAX_WEAVE_STRANDS);
    assert(sculpture.lastDrawn <= 1);
    const shared = context(); sculpture.draw(shared.ctx, t, null, false);
    assert(shared.operations.filter(o => o[0] === 'stroke').length <= parts.length * THREADS_PER_PART * 2);
    peakWakes = Math.max(peakWakes, wakes.lastDrawn);
    peakStrands = Math.max(peakStrands, weave.lastStrands);
  }
  for (const renderer of [wakes, weave, sculpture]) {
    for (const [time, reduced] of [[end / 2, true], [end, false], [end + 10, false]]) {
      const c = context(); renderer.draw(c.ctx, time, null, reduced);
      assert.deepEqual(c.operations, [], `${slug}: no residual or reduced-motion decoration`);
    }
  }
  assert.equal(JSON.stringify(data), source, 'prepared music remains unchanged');
  assert.equal(JSON.stringify(patterns), cues, 'visuals do not alter musical cues');
  const page = target.page ?? path.join(path.dirname(assets), 'index.html');
  if (fs.existsSync(page)) assert(!/visual-study|instrument-materials|charged-stillness|ending-imprint/.test(fs.readFileSync(page,'utf8')));
  results.push({ slug, parts: parts.length, frames: times.length,
    sharedArrivals: sculpture.events.length, peakWakes, peakStrands });
}
assert(results.length > 0, 'the packaged library was exercised');
console.log(JSON.stringify({ passed: true, library: results, sourceAndCuesUnchanged: true,
  deterministicReplay: true, boundedGeometry: true, focusAndReducedMotion: true,
  cleanEndings: true, noStudyControls: true }, null, 2));
