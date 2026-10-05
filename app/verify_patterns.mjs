import assert from "node:assert/strict";
import fs from "node:fs";
import { detectPatterns, eventsAt, sustainsAt, HOLD_RELEASE } from "./patterns.mjs";
import { PatternRenderer, effectLife, releaseStrength, MAX_EFFECT_LIFE } from "./pattern-effects.mjs";
const renderers = new WeakMap();
function drawPatterns(ctx, patterns, t, L, parts, focus, reduced) {
  if (!renderers.has(patterns))
    renderers.set(patterns, new PatternRenderer(patterns, L, parts));
  renderers.get(patterns).draw(ctx, t, focus, reduced);
}

const note = (id, part, beat, pitch = 60, duration = 0.5, extra = {}) => ({
  id,
  part,
  beat,
  pitch,
  duration,
  start: beat * 0.25,
  end: (beat + duration) * 0.25,
  attack: true,
  tie_stop: false,
  y: 220 + part * 101,
  ...extra,
});
const repeated = Array.from({ length: 6 }, (_, i) => note(`r${i}`, 0, i * 0.5));
const source = [...repeated, note("next", 0, 3, 62), note("return", 0, 7, 65)];
const frozen = JSON.stringify(source),
  p = detectPatterns(source, 2);
assert.equal(JSON.stringify(source), frozen, "source untouched");
assert.equal(p.runs.length, 1);
assert.equal(p.runs[0].length, 6);
assert(p.byNote.get("r5").release, "confirmed final repeat releases");
assert(p.byNote.get("return").kind === "entrance", "rest before return");
assert(
  !detectPatterns(repeated, 2).events.some((e) => e.release),
  "truncated figure has no invented release",
);

const tied = [
  note("start", 0, 0, 60, 4),
  note("tie", 0, 4, 60, 4, { attack: false, tie_stop: true }),
  note("after", 0, 8, 62, 1),
];
const ties = detectPatterns(tied, 2);
const cymbal = tied.map(n => ({...n, pitch:null, unpitched:true}));
const cymbalPatterns = detectPatterns(cymbal, 2);
assert.equal(cymbalPatterns.directionRuns.length,0,"unpitched events have no invented melodic direction");
assert.equal(cymbalPatterns.sustains.length,0,"cymbal ties do not create a pitched sustained halo");
assert(!cymbalPatterns.byNote.has("tie"),"cymbal continuation does not attack again");
assert(!ties.byNote.has("tie"));
assert(!ties.byNote.has("after"));
assert.equal(ties.events.filter((e) => e.kind === "entrance").length, 1);
assert.equal(ties.events[0].attackInterval, 2, "ties do not count as attacks for trail length");
const ambiguousTie = [
  ...repeated.slice(0, 3),
  note("still-tied", 0, 1.5, 60, 0.5, { attack: true, tie_stop: true }),
];
assert.equal(
  detectPatterns(ambiguousTie, 2).runs.length,
  0,
  "ties cannot pad repeat count",
);
assert.equal(
  detectPatterns(
    [note("long", 0, 0, 60, 12), note("inside", 0, 8, 65)],
    2,
  ).events.filter((e) => e.kind === "entrance").length,
  1,
  "sustained polyphony is not silence",
);

const chord = Array.from({ length: 8 }, (_, i) => note(`c${i}`, 0, 0, 60 + i));
assert.equal(detectPatterns(chord.map((n,i)=>({...n,staff:i%2+1})),8).arrivals.length,0,
  "two piano staves still count as one instrument");
assert.equal(
  detectPatterns(chord, 8).arrivals.length,
  0,
  "chord notes are not eight instruments",
);
assert.equal(
  detectPatterns(chord, 8).runs.length,
  0,
  "chord notes are not repeated attacks",
);
const changedChord = Array.from({ length: 4 }, (_, i) => [
  note(`a${i}`, 0, i, 60, 1),
  note(`b${i}`, 0, i, 64 + i, 1),
]).flat();
assert.equal(
  detectPatterns(changedChord, 2).runs.length,
  0,
  "compare entire chord",
);

const partCounts = [];
for (const count of [1, 4, 6, 8, 10, 12, 15, 16, 18]) {
  const tutti = [];
  for (let b = 0; b <= 16; b++)
    for (let part = 0; part < count; part++)
      tutti.push(note(`${part}-${b}`, part, b, 60 + part, 1));
  for (let part = 0; part < count; part++)
    tutti.push(note(`return-${part}`, part, 24, 60 + part, 1));
  const result = detectPatterns(tutti, count);
  assert.equal(
    result.arrivals.length,
    count === 1 ? 0 : 2,
    "continuous tutti cannot retrigger from cooldown alone",
  );
  if (count > 1)
    assert.deepEqual(
      result.arrivals.map((e) => e.beat),
      [0, 24],
    );
  assert.equal(
    new Set(result.events.map((e) => `${e.part}:${e.beat}`)).size,
    result.events.length,
    "one cue per part/onset",
  );
  partCounts.push(count);
}
const semantic = (events) =>
  events.map(({ id, kind, beat, part, progress, release }) => ({
    id,
    kind,
    beat,
    part,
    progress,
    release,
  }));
// Bigger accents remain musical-data rules, with no part-count or bar exceptions.
for (const count of [2, 8, 15]) {
  const spaced = [0, 8, 16].flatMap(beat => Array.from({ length: count }, (_, part) =>
    note(`bloom-${beat}-${part}`, part, beat)));
  const found = detectPatterns(spaced, count);
  assert.deepEqual(found.arrivals.map(e => e.beat), [0, 8, 16]);
  assert.deepEqual(found.arrivals.filter(e => e.bloomStrength).map(e => e.beat), [0, 16],
    "larger blooms have their own four-bar cooldown");
  assert.deepEqual(detectPatterns([...spaced].reverse(), count), found);
}
const modestArrival = detectPatterns([
  ...[0, 1, 2, 3].flatMap(beat => [note(`quiet-a-${beat}`, 0, beat), note(`quiet-b-${beat}`, 1, beat)]),
  ...[0, 1, 2].map(part => note(`modest-${part}`, part, 4)),
], 4);
assert.equal(modestArrival.arrivals.length, 1);
assert.equal(modestArrival.arrivals[0].bloomStrength, 0, "ordinary arrivals retain the smaller pulse");
const longRepeat = Array.from({ length: 16 }, (_, i) => note(`long-repeat-${i}`, 0, i * 0.5));
const longEnd = detectPatterns([...longRepeat, note("changed-pitch", 0, 8, 65)], 1).events.find(e => e.release);
assert(releaseStrength(longEnd) > releaseStrength({ ...longEnd, runLength: 8 }));
assert.equal(releaseStrength({ ...longEnd, runLength: 7 }), 0);
assert.equal(releaseStrength({ ...longEnd, release: false }), 0);
assert(!detectPatterns(longRepeat, 1).events.some(e => releaseStrength(e)), "cut-off figures never produce fans");
assert(effectLife(longEnd) <= MAX_EFFECT_LIFE);
const slower = detectPatterns(
  source.map((n) => ({ ...n, start: n.start * 2.3, end: n.end * 2.3 })),
  2,
);
assert.deepEqual(
  semantic(p.events),
  semantic(slower.events),
  "tempo changes do not change musical classification",
);
assert(
  effectLife(slower.byNote.get("r2")) > effectLife(p.byNote.get("r2")),
  "slower repeated attacks allow more breathing room between trails",
);
const chordSpacing = detectPatterns(
  [...chord, note("next-chord-onset", 0, 0.5, 67)], 1,
);
assert.equal(chordSpacing.events[0].attackInterval, 0.125, "chord is one onset");
const isolated = detectPatterns([note("isolated", 0, 0)], 1).events[0];
assert.equal(isolated.attackInterval, null);
assert(Number.isFinite(effectLife(isolated)), "isolated notes have a bounded fallback");
for (const kind of ["entrance", "repeat", "direction", "ensemble"])
  for (const release of [false, true]) {
    const fast = { kind, release, attackInterval: 0.09 };
    const sparse = { ...fast, attackInterval: 1 };
    assert(effectLife(fast) < effectLife(sparse), `${kind} adapts to actual attack spacing`);
    assert(effectLife(sparse) <= 0.44, "tails have a fixed upper bound");
    assert(effectLife({ ...fast, attackInterval: 0.001 }) >= 0.14, "very fast cues remain visible");
  }
assert.deepEqual(
  detectPatterns([...source].reverse(), 2),
  p,
  "input order does not change results",
);
assert.deepEqual(
  eventsAt(p.events, 1.4),
  eventsAt(p.events, 1.4),
  "seek-independent event lookup",
);

const ascending = Array.from({ length: 5 }, (_, i) =>
  note(`up${i}`, 0, i * 0.5, 60 + i * 2),
);
const descending = ascending.map((n, i) => ({
  ...n,
  id: `down${i}`,
  pitch: 76 - i * 2,
}));
for (const [input, sign] of [
  [ascending, 1],
  [descending, -1],
]) {
  const found = detectPatterns(input, 1);
  assert.equal(found.directionRuns.length, 1);
  assert.equal(found.directionRuns[0].direction, sign);
  assert.equal(found.directionRuns[0].length, 5);
  assert(
    found.events
      .filter((e) => e.kind === "direction")
      .every((e) => e.direction === sign),
  );
}
assert.equal(
  detectPatterns(ascending.slice(0, 3), 1).directionRuns.length,
  0,
  "three pitches are not a run",
);
for (const patch of [
  { beat: 1.25, start: 0.3125 }, // Rest in the line.
  { attack: false, tie_stop: true },
  { duration: 1 }, // Overlap with the next note.
  { pitch: 90 }, // More than an octave in either direction.
]) {
  const input = ascending.map((n, i) => (i === 2 ? { ...n, ...patch } : n));
  assert.equal(
    detectPatterns(input, 1).directionRuns.length,
    0,
    "ambiguous line is excluded",
  );
}
assert.equal(
  detectPatterns([...ascending, note("chord-in-run", 0, 1, 67)], 1)
    .directionRuns.length,
  0,
);
assert.equal(
  detectPatterns([note("underneath", 0, -1, 40, 12), ...ascending], 1)
    .directionRuns.length,
  0,
  "older held voice blocks a guessed melody",
);
const reversal = [60, 62, 64, 65, 64, 62, 60].map((pitch, i) =>
  note(`turn${i}`, 0, i * 0.5, pitch),
);
const turn = detectPatterns(reversal, 1);
assert.deepEqual(
  turn.directionRuns.map((r) => r.direction),
  [1, -1],
);
assert.equal(
  new Set(turn.events.map((e) => e.beat)).size,
  turn.events.length,
  "pivot has one attack effect",
);

const quick = [0, 0.5, 1].map((beat, i) => note(`quick${i}`, 0, beat, 60 + i));
const held = [
  ...quick,
  note("held", 0, 1.5, 65, 2),
  note("held-tie", 0, 3.5, 65, 2, { attack: false, tie_stop: true }),
  note("resume", 0, 5.5, 67),
];
const holding = detectPatterns(held, 1),
  h = holding.sustains[0];
assert.equal(holding.sustains.length, 1);
assert.equal(h.endBeat, 5.5);
assert.equal(h.end, 5.5 * 0.25);
assert.deepEqual(h.sourceNoteIds, ["held", "held-tie"]);
assert(!holding.byNote.has("held-tie"), "tie never emits an attack");
assert.equal(
  sustainsAt(holding, h.start - 0.001).length,
  0,
  "halo does not precede its attack",
);
assert.equal(sustainsAt(holding, 0.9).length, 1, "same halo spans tie");
assert.equal(
  sustainsAt(holding, h.end + HOLD_RELEASE).length,
  0,
  "halo finishes after short fade",
);
assert.equal(
  sustainsAt(holding, 0.9, 1).length,
  0,
  "focus excludes other held cues",
);
assert.equal(
  detectPatterns([note("only-long", 0, 0, 60, 8)], 1).sustains.length,
  1,
  "long note receives a glow without preceding activity",
);
assert.equal(
  detectPatterns([...quick, note("short", 0, 1.5, 65, 1)], 1).sustains.length,
  0,
  "short notes do not receive a held glow",
);
assert.equal(
  detectPatterns([...held, note("extra", 0, 2, 70, 1)], 1).sustains.length,
  0,
  "overlapping held interval excluded",
);
assert.equal(
  detectPatterns([note("underneath", 0, -1, 40, 12), ...held], 1).sustains
    .length,
  0,
  "earlier sounding voice excluded",
);
assert.equal(
  detectPatterns([...held, note("chord", 0, 1.5, 69, 2)], 1).sustains.length,
  0,
  "chord landing excluded",
);
const gapBeforeHold = held.map((n) =>
  n.id === "quick2" ? { ...n, duration: 0.25, end: 1.25 * 0.25 } : n,
);
assert.equal(
  detectPatterns(gapBeforeHold, 1).sustains.length,
  1,
  "rest before a held note does not change its duration cue",
);
const consecutiveHolds = detectPatterns(
  [
    note("first-half", 0, 0, 60, 2),
    note("second-half", 0, 2, 60, 2),
    note("after-rest", 0, 6, 62, 2),
  ],
  1,
);
assert.deepEqual(
  consecutiveHolds.sustains.map((e) => e.sourceNoteIds),
  [["first-half"], ["second-half"], ["after-rest"]],
  "equal held notes receive equal treatment, including after a rest",
);
assert.deepEqual(
  sustainsAt(consecutiveHolds, 0.5).map((e) => e.sourceNoteIds),
  [["second-half"]],
  "a new held attack replaces the preceding glow without lingering overlap",
);
const tiedQuarters = detectPatterns(
  [
    note("quarter-start", 0, 0, 60, 1),
    note("quarter-tie", 0, 1, 60, 1, { attack: false, tie_stop: true }),
  ],
  1,
);
assert.deepEqual(
  tiedQuarters.sustains.map((e) => e.sourceNoteIds),
  [["quarter-start", "quarter-tie"]],
  "tied durations count as one held sound without preceding activity",
);
const transformed = held.map((n) => ({
  ...n,
  start: n.start * 1.7,
  end: n.end * 1.7,
}));
assert.deepEqual(
  detectPatterns(transformed, 1).sustains.map((e) => e.sourceNoteIds),
  holding.sustains.map((e) => e.sourceNoteIds),
  "held classification uses beats",
);
assert.deepEqual(
  detectPatterns([...held].reverse(), 1),
  holding,
  "new pattern detection is input-order invariant",
);

// The renderer must produce exactly the same commands on replay, obey focus,
// and omit decorative motion under reduced motion.
function mock() {
  const calls = [];
  return {
    calls,
    ctx: new Proxy(
      {},
      {
        get(_, key) {
          if (key.startsWith("create"))
            return (...args) => {
              calls.push([key, ...args]);
              return { addColorStop: (...a) => calls.push(["stop", ...a]) };
            };
          return (...args) => calls.push([key, ...args]);
        },
        set(_, key, value) {
          calls.push([key, typeof value === "object" ? "gradient" : value]);
          return true;
        },
      },
    ),
  };
}
const ensembleNotes = [note("left", 0, 0), note("right", 1, 0, 64)],
  ensemble = detectPatterns(ensembleNotes, 2);
const L = {
  TOP: 183,
  BOTTOM: 992,
  CY: [385, 789],
  SCORETOP: 155,
  CW: 1472,
  NOW: 737,
  LEFT: 390,
  SPEED: 240,
};
const parts = [{ rgb: [255, 0, 0] }, { rgb: [0, 255, 0] }];
const onsetFrame = (event, age) => {
  const frame = mock();
  const patterns = { ...ensemble, events: [event], arrivals: [] };
  drawPatterns(frame.ctx, patterns, event.start + age, L, parts, null, false);
  return frame.calls;
};
const firstEntry = { ...isolated, initial: true, attackInterval: 0.2 };
const briefReturn = { ...firstEntry, initial: false, silenceBeats: 2 };
const longReturn = { ...briefReturn, silenceBeats: 8 };
const alpha = (call) => Number(call[2].match(/,([^,]+)\)$/)[1]);
const entryBrightness = (event) => alpha(onsetFrame(event, 0.08).find(c => c[0] === "stop" && c[1] === 0));
assert(entryBrightness(firstEntry) > entryBrightness(briefReturn), "first entry stands out above a short rest");
assert.equal(entryBrightness(firstEntry), entryBrightness(longReturn), "long silence earns full entrance emphasis");
const entry = onsetFrame(firstEntry, 0.08);
assert.equal(entry.filter(c => c[0] === "arc").length, 1, "entrance has one round ring");
assert(!entry.some(c => c[0] === "ellipse"), "no second entrance shock ring");
const repeatEnd = { ...firstEntry, kind: "repeat", release: true, progress: 1 };
const endPop = onsetFrame(repeatEnd, 0.08);
assert(endPop.some(c => c[0] === "lineTo"), "repeat ending uses a geometric pop");
assert(!endPop.some(c => c[0] === "arc" || c[0] === "ellipse"), "repeat ending is distinct from an entrance");
assert(
  endPop.find(c => c[0] === "createRadialGradient")[6] < entry.find(c => c[0] === "createRadialGradient")[6],
  "repeat ending stays more compact than an entrance",
);
for (const event of [firstEntry, repeatEnd, ensemble.events[0], p.byNote.get("r2")]) {
  assert.equal(onsetFrame(event, -0.001).length, 0, "no early effects");
  assert(onsetFrame(event, effectLife(event) - 0.001).length > 0, "tail remains until its envelope ends");
  assert.equal(onsetFrame(event, effectLife(event) + 0.001).length, 0, "no stale trail after fade");
}
const washOnly = { ...ensemble, events: [] };
for (const age of [0, 0.08, 0.2]) {
  const frame = mock();
  drawPatterns(frame.ctx, washOnly, age, L, parts, null, false);
  const rowStrengths = frame.calls.filter(c => c[0] === "stop" && c[1] === 0.5).map(alpha);
  assert.equal(rowStrengths.length, 2);
  assert(rowStrengths[0] > 0);
  assert.equal(rowStrengths[0], rowStrengths[1], "ensemble rows pulse together with equal brightness");
}
assert(
  !onsetFrame(ensemble.events[0], 0.08).some(c => c[0] === "arc" || (c[0] === "ellipse" && Math.max(c[3], c[4]) > 3)),
  "ensemble accents do not stack individual shock rings",
);
assert(onsetFrame(longEnd, 0.1).filter(c => c[0] === "stroke").length > endPop.filter(c => c[0] === "stroke").length,
  "long confirmed figures receive the curved release fan");
for (const event of [longEnd, ensemble.events[0]]) {
  assert.equal(onsetFrame(event, -0.001).length, 0);
  assert(onsetFrame(event, 0.46).length > 0 || effectLife(event) <= 0.46);
  assert.equal(onsetFrame(event, effectLife(event) + 0.001).length, 0);
}
// Reuse the same renderer across enhanced, focused and ordinary states. This
// catches invalid cached particle lengths as well as history-dependent effects.
const bloomRenderer = new PatternRenderer(ensemble, L, parts), bloomFrame = mock(), afterFocus = mock(), bloomReplay = mock();
bloomRenderer.draw(bloomFrame.ctx, 0.12, null, false);
bloomRenderer.draw(afterFocus.ctx, 0.12, 0, false);
bloomRenderer.draw(bloomReplay.ctx, 0.12, null, false);
assert.deepEqual(bloomFrame.calls, bloomReplay.calls, "bloom replay is stable across focus changes");
assert(afterFocus.calls.flat().filter(v => typeof v === "number").every(Number.isFinite));
const lateBloom = mock(), lateFocused = mock();
bloomRenderer.draw(lateBloom.ctx, 0.48, null, false);
bloomRenderer.draw(lateFocused.ctx, 0.48, 0, false);
assert(lateBloom.calls.length > 0, "bloom tail survives beyond the previous 0.44-second query window");
assert.equal(lateFocused.calls.length, 0, "focus retains the ordinary short ensemble accent");
// Isolate the hold from onset accents so we can verify its visual envelope.
const glowOnly = { ...holding, events: [], arrivals: [] };
const heldFrame = (time) => {
  const frame = mock();
  drawPatterns(frame.ctx, glowOnly, time, L, parts, null, false);
  return frame.calls;
};
const centerOpacity = (calls) => {
  const stop = calls.find((c) => c[0] === "stop" && c[1] === 0);
  return stop ? Number(stop[2].match(/,([^,]+)\)$/)[1]) : 0;
};
const steadyHold = heldFrame(0.9);
assert(steadyHold.some((c) => c[0] === "createRadialGradient"));
assert(
  !steadyHold.some((c) => ["stroke", "arc", "ellipse"].includes(c[0])),
  "held sound uses a soft glow without an outlined ring",
);
assert(centerOpacity(heldFrame(h.start + 0.02)) > 0, "glow enters promptly");
assert(centerOpacity(heldFrame(h.end - 0.001)) > 0, "glow lasts through the note");
assert(centerOpacity(heldFrame(h.end + 0.03)) < centerOpacity(steadyHold));
assert.equal(heldFrame(h.end + HOLD_RELEASE).length, 0, "prompt release");
const focused = mock();
drawPatterns(focused.ctx, ensemble, 0.1, L, parts, 0, false);
assert(
  !JSON.stringify(focused.calls).includes("rgba(0,255,0,"),
  "unselected part has no effects",
);
assert(!focused.calls.some(c => c[0] === "createLinearGradient"), "focus suppresses the shared ensemble pulse");
const replay = mock();
drawPatterns(replay.ctx, ensemble, 0.1, L, parts, 0, false);
assert.deepEqual(replay.calls, focused.calls);
const reduced = mock();
drawPatterns(reduced.ctx, ensemble, 0.1, L, parts, null, true);
assert.equal(reduced.calls.length, 0);
const bothParts = [
  ...held,
  ...held.map((n) => ({ ...n, id: `other-${n.id}`, part: 1, y: n.y + 404 })),
];
const allPatterns = detectPatterns(bothParts, 2);
for (const time of [0.3, 0.65, 0.9]) {
  const a = mock(),
    b = mock();
  drawPatterns(a.ctx, allPatterns, time, L, parts, 0, false);
  drawPatterns(b.ctx, allPatterns, time, L, parts, 0, false);
  assert.deepEqual(a.calls, b.calls, "new effects replay exactly");
  assert(
    !JSON.stringify(a.calls).includes("rgba(0,255,0,"),
    "new effects honor focus",
  );
  const quiet = mock();
  drawPatterns(quiet.ctx, allPatterns, time, L, parts, null, true);
  assert.equal(quiet.calls.length, 0);
}
const rise = mock(),
  fall = mock();
drawPatterns(
  rise.ctx,
  detectPatterns(ascending, 1),
  0.3,
  L,
  [parts[0]],
  null,
  false,
);
drawPatterns(
  fall.ctx,
  detectPatterns(descending, 1),
  0.3,
  L,
  [parts[0]],
  null,
  false,
);
assert(
  rise.calls.some((c) => c[0] === "rotate" && c[1] < 0),
  "rising pitch fragments move up",
);
assert(
  fall.calls.some((c) => c[0] === "rotate" && c[1] > 0),
  "falling pitch fragments move down",
);

const d = JSON.parse(
  fs.readFileSync(process.argv[2] || new URL("./assets/score.json", import.meta.url)),
);
const original = JSON.stringify(d.notes),
  actual = detectPatterns(d.notes, d.piece.parts.length, d.piece.beats_per_bar);
const mendelssohnFixture = d.piece.work === "Octet in E-flat major, Op. 20" && d.piece.composer === "FELIX MENDELSSOHN";
assert.equal(JSON.stringify(d.notes), original);
for (const e of actual.events)
  for (const id of e.noteIds) {
    const n = d.notes.find((n) => n.id === id);
    assert(n?.attack && !n.tie_stop);
    assert.equal(n.part, e.part);
    assert(Math.abs(n.start - e.start) < 0.001);
  }
if (mendelssohnFixture) assert(
  Object.values(actual.examples).every(Boolean),
  "all five patterns occur in the actual piece",
);
for (const arrival of actual.arrivals) {
  const lives = arrival.events.map(effectLife);
  assert(lives.every(life => life === effectLife(arrival)), "ensemble parts and shared pulse use one envelope despite different rhythms");
}
if (mendelssohnFixture && d.piece.bars === 51)
  assert.equal(actual.arrivals.filter(e => e.bloomStrength).length, 2, "two selective blooms in the accepted excerpt");
if (mendelssohnFixture) assert(actual.events.some(e => releaseStrength(e)), "the fixture has confirmed long figures to preview");
for (const e of actual.sustains) {
  assert(e.end > e.start);
  assert(e.endBeat - e.beat >= 2 - 1e-5);
  for (const [i, s] of e.segments.entries()) {
    const n = d.notes.find((n) => n.id === s.id);
    assert.equal(n.part, e.part);
    assert.deepEqual([s.start, s.end, s.y], [n.start, n.end, n.y]);
    if (i) assert(n.tie_stop && !n.attack);
    else assert(n.attack && !n.tie_stop);
  }
}
// This is a Mendelssohn regression fixture, not a requirement that every new
// work contain two half notes in these particular bars.
if (mendelssohnFixture)
for (const measure of [37, 41])
  for (let part = 0; part < d.piece.parts.length; part++) {
    const halves = d.notes.filter((n) => n.measure === measure && n.part === part);
    assert.equal(halves.length, 2);
    assert(halves.every((n) => n.duration === 2));
    assert(
      halves.every((n) => actual.sustains.some((e) => e.sourceNoteIds.includes(n.id))),
      `both half notes in bar ${measure}, part ${part + 1} have a held glow`,
    );
  }
const report = {
  passed: true,
  partCounts,
  sourceUnchanged: true,
  tiesExcluded: true,
  chordsGrouped: true,
  tempoInvariant: true,
  stableReplay: true,
  focusRespected: true,
  reducedMotionRespected: true,
  noTruncatedRepeatRelease: true,
  directionalRunsRespectPitch: true,
  restsChordsAndOverlapsExcluded: true,
  tiedHaloContinuous: true,
  consecutiveHeldNotesConsistent: true,
  softGlowWithoutOutline: true,
  promptHeldRelease: true,
  densityResponsiveTails: true,
  entranceEmphasisRespectsSilence: true,
  distinctCompactRepeatEndings: true,
  simultaneousEnsemblePulse: true,
  selectiveEnsembleBlooms: true,
  longRepeatReleaseFans: true,
  ensembleBlooms: actual.arrivals.filter(e => e.bloomStrength).length,
  enhancedRepeatReleases: actual.events.filter(e => releaseStrength(e)).length,
  sourceNotes: d.notes.length,
  events: actual.events.length,
  entrances: actual.events.filter((e) => e.kind === "entrance").length,
  repeatRuns: actual.runs.length,
  repeatReleases: actual.events.filter((e) => e.kind === "repeat" && e.release)
    .length,
  ensembleArrivals: actual.arrivals.length,
  directionalRuns: actual.directionRuns.length,
  directionalAttacks: actual.events.filter((e) => e.kind === "direction")
    .length,
  sustainedNotes: actual.sustains.length,
  examples: Object.fromEntries(
    Object.entries(actual.examples).map(([k, e]) => [
      k,
      e ? +(e.start + d.layout.LEAD).toFixed(3) : null,
    ]),
  ),
  rules: actual.rules,
};
console.log(JSON.stringify(report, null, 2));
