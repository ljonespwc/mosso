import assert from "node:assert/strict";
import fs from "node:fs";
import { NoteTimeline, InstrumentActivity, validateScore, measureAtBeat } from "./timeline.mjs";
import { ScoreTiles } from "./score-tiles.mjs";
import { detectPatterns } from "./patterns.mjs";
import { PatternRenderer } from "./pattern-effects.mjs";
import { prepareLabelColors } from "./portraits.mjs";
import { preparePartBounds } from "./score-layout.mjs";

// One piano instrument spans two staff positions. Either staff keeps its
// shared portrait active; seeking does not leave one staff's activity behind.
const grandBounds = [[0,10],[10,30],[30,40]];
assert.deepEqual(preparePartBounds({TOP:0,BOTTOM:40,PART_BOUNDS:grandBounds},3),grandBounds);
assert.deepEqual(preparePartBounds({TOP:0,BOTTOM:30},3),[[0,10],[10,20],[20,30]]);
assert.throws(() => preparePartBounds({TOP:0,BOTTOM:40,PART_BOUNDS:[[0,10],[11,30],[30,40]]},3),/Invalid instrument layout/);
const pianoActivity = new InstrumentActivity([
  {part:1,staff:2,start:0,end:1}, {part:1,staff:1,start:1,end:2},
  {part:1,staff:2,start:1.5,end:3},
],3);
const pianoLevels = new Float64Array(3);
for (const time of [0.5,1.2,2.5,0.5])
  assert.deepEqual([...pianoActivity.at(time,pianoLevels)],[0,1,0]);
assert.deepEqual([...pianoActivity.at(3.2,pianoLevels)],[0,0,0]);

const data = JSON.parse(
  fs.readFileSync(process.argv[2] || new URL("./assets/score.json", import.meta.url)),
);
validateScore(data);
// Real unpitched percussion retains its rhythmic events without a MIDI pitch.
const percussionFixture = structuredClone(data);
percussionFixture.notes[0].unpitched = true;
percussionFixture.notes[0].pitch = null;
validateScore(percussionFixture);
percussionFixture.notes[0].pitch = 60;
assert.throws(() => validateScore(percussionFixture), /pitch/);
percussionFixture.notes[0].unpitched = false;
percussionFixture.notes[0].pitch = null;
assert.throws(() => validateScore(percussionFixture), /pitch/);
// Resting labels stay readable; active colours have comparable brightness,
// including saturated palettes, and use exactly the portrait frame count.
const labelFixture = {
  piece: { parts: [...data.piece.parts, ...['#ff0000','#00ff00','#0000ff','#ffffff','#000000'].map(color => ({color}))] },
  portraits: [...data.portraits, ...Array.from({length:5}, () => Array(17).fill(0))],
};
const labelColors = prepareLabelColors(labelFixture);
const linearLuminance = rgb => rgb.reduce((sum,channel,i) => {
  const c = channel/255;
  return sum + [0.2126,0.7152,0.0722][i] * (c <= .04045 ? c/12.92 : ((c+.055)/1.055)**2.4);
},0);
for (const [p, colors] of labelColors.entries()) {
  assert.equal(colors.length,labelFixture.portraits[p].length);
  assert.equal(colors[0],labelColors[0][0]);
  const rgb = colors.map(color => color.match(/\d+/g).map(Number));
  assert(rgb.flat().every(channel => channel >= 0 && channel <= 255));
  const levels = rgb.map(linearLuminance);
  assert((levels[0]+.05)/(linearLuminance([18,28,32])+.05) >= 4.5);
  assert(levels.at(-1) >= .60 && levels.at(-1) <= .70);
  assert(levels.every((level,i) => i === 0 || level >= levels[i-1]));
}
assert.deepEqual(prepareLabelColors(labelFixture),labelColors);
// A cadenza occupies one extended measure; later bars must not drift.
const irregular = { bars: 4, beats_per_bar: 2, bar_beats: [0, 2, 12, 14, 16] };
for (const [beat, bar] of [[0,1],[1.99,1],[2,2],[11.99,2],[12,3],[16,4]])
  assert.equal(measureAtBeat(irregular, beat), bar);
assert.equal(measureAtBeat({bars:8, beats_per_bar:4}, 19), 5);
const notes = data.notes;
const timeline = new NoteTimeline(notes),
  out = [];
for (let t = -1; t < data.layout.DURATION + 1; t += Math.max(0.037, data.layout.DURATION / 1500)) {
  const expected = notes.filter(
    (n) => n.start <= t && Math.max(n.end + 0.18, n.start + 0.27) > t,
  );
  assert.deepEqual(
    timeline.at(t, out).map((n) => n.id),
    expected.map((n) => n.id),
  );
}
// One held sound under 120,000 short notes must retain the right active set.
const dense = Array.from({ length: 120000 }, (_, i) => ({
  id: String(i),
  start: i * 0.01,
  end: i * 0.01 + 0.03,
}));
dense[0].end = 1200;
const large = new NoteTimeline(dense);
for (const t of [500, 1000, 1199, 20, 0, 600]) {
  assert.deepEqual(
    large.at(t, out),
    dense.filter(
      (n) => n.start <= t && Math.max(n.end + 0.18, n.start + 0.27) > t,
    ),
  );
}
// Portrait activity follows sounding intervals, not note attacks or bar edges.
const activityNotes = [
  { part: 0, start: 0, end: 0.4 },
  { part: 0, start: 0.2, end: 0.5 }, // overlapping chord/voice
  { part: 0, start: 0.58, end: 0.8 }, // brief gap remains connected
  { part: 1, start: 0.7, end: 1.2 },
  { part: 1, start: 1.2, end: 1.8, attack: false, tie_stop: true },
  { part: 0, start: 1.4, end: 1.7 }, // genuine rest, mid-bar re-entry
].sort((a, b) => a.start - b.start);
const activitySource = JSON.stringify(activityNotes);
const activity = new InstrumentActivity(activityNotes, 3);
const activityOut = new Float64Array(3);
const levels = (time) => [...activity.at(time, activityOut)];
assert.equal(JSON.stringify(activityNotes), activitySource, "activity does not change source events");
assert.deepEqual(levels(-0.1), [0, 0, 0], "no portrait colour before the first note");
assert(levels(0.02)[0] > 0 && levels(0.02)[0] < 1, "quick smooth entry into colour");
assert.equal(levels(0.05)[0], 1);
for (const t of [0.2, 0.4, 0.54, 0.58, 0.79])
  assert.equal(levels(t)[0], 1, "connected notes do not flicker on re-attacks or tiny gaps");
assert(levels(0.88)[0] > 0 && levels(0.88)[0] < 1, "gentle release after the last note");
assert.equal(levels(1.1)[0], 0, "real rest returns to grayscale");
assert.equal(levels(1.2)[1], 1, "ties do not restart the portrait transition");
assert.equal(levels(1.38)[0], 0, "mid-bar entrance is not coloured early");
assert.equal(levels(1.45)[0], 1, "mid-bar entrance becomes coloured promptly");
const replayLevels = levels(0.88);
levels(1.6);
assert.deepEqual(levels(0.88), replayLevels, "activity is deterministic when seeking backwards");
assert.equal(activity.at(0.1, activityOut), activityOut, "per-frame activity reuses its buffer");
for (const count of [1, 8, 12, 15, 16, 18]) {
  const poly = Array.from({ length: count }, (_, part) => ({ part, start: part, end: part + 2 }));
  const a = new InstrumentActivity(poly, count);
  const values = new Float64Array(count);
  a.at(count - 0.5, values);
  assert.equal(values.length, count);
  assert.equal(values[count - 1], 1, "activity uses the supplied part count");
}
const denseActivity = new InstrumentActivity(dense.map(n => ({ ...n, part: 0 })), 1);
assert.equal(denseActivity.lanes[0].length, 1, "long overlapping activity is merged once at load time");
assert.equal(denseActivity.at(900, new Float64Array(1))[0], 1);
for (const change of [
  (d) => d.notes.reverse(),
  (d) => (d.notes[0].part = 99),
  (d) => (d.notes[0].end = NaN),
  (d) => (d.notes[1].id = d.notes[0].id),
  (d) => (d.anchors[1].time = d.anchors[0].time),
  (d) => (d.piece.bar_beats = [0, 2, 2]),
  (d) => {
    d.piece.source_measures = Array(d.piece.bars).fill(1);
    delete d.piece.written_bars;
  },
]) {
  const invalid = structuredClone(data);
  change(invalid);
  assert.throws(() => validateScore(invalid), /Invalid score/);
}

const L = { PAD: 0, SPEED: 1, LEAD: 0, NOW: 0, LEFT: 0, CW: 150, TW: 100 };
const pending = [],
  loads = [];
const cache = new ScoreTiles(
  Array.from({ length: 1000 }, (_, i) => String(i)),
  L,
  (path) =>
    new Promise((resolve, reject) => {
      loads.push(path);
      pending.push({ path, resolve, reject });
    }),
);
const tick = async () => {
  for (let i = 0; i < 8; i++) await Promise.resolve();
};
const first = cache.ensure(0);
await tick();
assert.equal(pending.length, 3);
const latest = cache.ensure(1000);
assert.equal(await first, false, "superseded window resolves");
for (const load of pending.splice(0)) load.resolve(load.path);
await tick();
assert(cache.pending.size <= 3);
assert.equal(cache.images.size, 0, "late old tiles discarded");
for (const load of pending.splice(0)) load.resolve(load.path);
await latest;
assert(cache.has(1000));
assert.deepEqual([...cache.images.keys()], [10, 11, 12]);
for (let i = 0; i < 10000; i++)
  assert.equal(cache.prefetch(1001), null, "same window has no promise work");
assert.equal(loads.length, 6);
const stale = cache.ensure(2000);
await tick();
const final = cache.ensure(4000);
for (const load of pending.splice(0))
  load.reject(new Error("stale request failed"));
await tick();
assert.equal(await stale, false);
for (const load of pending.splice(0)) load.resolve(load.path);
assert.equal(await final, true, "old failure cannot fail the latest seek");
assert(cache.images.size <= 3);
const bad = cache.ensure(6000);
const rejects = assert.rejects(bad, /current/);
await tick();
for (const load of pending.splice(0))
  load.reject(new Error("current tile failed"));
await rejects;
await tick();
const calls = loads.length;
cache.prefetch(6000);
await tick();
assert.equal(loads.length, calls, "failure does not spin retries");
cache.dispose();
assert.equal(cache.images.size, 0);

const parts = data.piece.parts.map((p) => ({
  ...p,
  rgb: p.color
    .slice(1)
    .match(/../g)
    .map((x) => parseInt(x, 16)),
}));
const renderer = new PatternRenderer(
  detectPatterns(notes, parts.length),
  data.layout,
  parts,
);
for (let i = 0; i < 10000; i++) renderer.particles({ id: String(i) }, 14);
assert.equal(renderer.particleCache.size, 256, "effect cache stays bounded");
const a = [...renderer.particles({ id: "repeatable" }, 14)];
for (let i = 10000; i < 11000; i++) renderer.particles({ id: String(i) }, 14);
assert.deepEqual(
  [...renderer.particles({ id: "repeatable" }, 14)],
  a,
  "eviction does not change particles",
);
console.log(
  JSON.stringify(
    {
      passed: true,
      sourceNoteQueries: 1298,
      longHeldFixtureNotes: dense.length,
      timelineMatchesFullScan: true,
      invalidDataRejected: true,
      tileConcurrencyBound: 3,
      staleLoadsDiscarded: true,
      sameWindowNoAsyncWork: true,
      effectCacheBound: 256,
      cacheEvictionDeterministic: true,
      portraitActivityBridgesBriefGaps: true,
      portraitActivityPreservesTiesAndRests: true,
      portraitActivitySeekDeterministic: true,
      activityLabelsReadableAndBalanced: true,
      portraitActivityPartCounts: [1, 8, 12, 15, 16, 18],
    },
    null,
    2,
  ),
);
