import assert from "node:assert/strict";
import fs from "node:fs";
import { NoteTimeline, InstrumentActivity, validateScore } from "./timeline.mjs";
import { ScoreTiles } from "./score-tiles.mjs";
import { detectPatterns } from "./patterns.mjs";
import { PatternRenderer } from "./pattern-effects.mjs";

const data = JSON.parse(
  fs.readFileSync(process.argv[2] || new URL("./assets/score.json", import.meta.url)),
);
validateScore(data);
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
for (const count of [1, 8, 12, 15, 16]) {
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
      portraitActivityPartCounts: [1, 8, 12, 15, 16],
    },
    null,
    2,
  ),
);
