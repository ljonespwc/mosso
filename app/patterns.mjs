// Score-derived visual cues. Input notes are never edited. Beats are the score's
// quarter-note units; seconds only position cues against the human recording.
const EPS = 1e-5;
export const HOLD_RELEASE = 0.06;
const beatKey = (b) => Math.round(b / EPS);
const order = (a, b) =>
  a.beat - b.beat ||
  a.start - b.start ||
  String(a.id).localeCompare(String(b.id));

export function detectPatterns(notes, partCount, beatsPerBar = 4) {
  const lanes = Array.from({ length: partCount }, () => new Map());
  for (const n of notes) {
    if (
      !lanes[n.part] ||
      !Number.isFinite(n.beat) ||
      !Number.isFinite(n.duration) ||
      n.duration <= 0
    )
      continue;
    const key = beatKey(n.beat),
      groups = lanes[n.part];
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(n);
  }
  const grouped = lanes.map((lane, part) =>
    [...lane.values()]
      .map((ns) => {
        ns.sort(order);
        const attacks = ns.filter((n) => n.attack && !n.tie_stop);
        return {
          part,
          beat: ns[0].beat,
          start: Math.min(...ns.map((n) => n.start)),
          endBeat: Math.max(...ns.map((n) => n.beat + n.duration)),
          notes: ns,
          attacks,
          signature: ns
            .map((n) => n.unpitched ? `unpitched:${n.part}` : n.pitch)
            .sort((a, b) => Number.isFinite(a) && Number.isFinite(b) ? a - b : String(a).localeCompare(String(b)))
            .join(","),
        };
      })
      .sort((a, b) => a.beat - b.beat),
  );
  const candidates = [],
    runs = [],
    directionRuns = [],
    sustains = [];
  // Compute local attack spacing once, from the aligned performance. Chords
  // count as one onset and tied continuations do not shorten decorative tails.
  for (const groups of grouped) {
    const attacks = groups.filter((g) => g.attacks.length);
    const times = attacks.map((g) => Math.min(...g.attacks.map((n) => n.start)));
    attacks.forEach((g, i) => {
      const interval = Math.min(
        i ? times[i] - times[i - 1] : Infinity,
        i + 1 < times.length ? times[i + 1] - times[i] : Infinity,
      );
      g.attackInterval = Number.isFinite(interval) && interval > 0 ? interval : null;
    });
  }
  const cue = (kind, g, extra = {}) => ({
    id: `${kind}:${g.part}:${beatKey(g.beat)}`,
    kind,
    part: g.part,
    beat: g.beat,
    start: Math.min(...g.attacks.map((n) => n.start)),
    attackInterval: g.attackInterval,
    y: g.attacks.reduce((sum, n) => sum + (n.y || 0), 0) / g.attacks.length,
    noteIds: g.attacks.map((n) => n.id),
    ...extra,
  });

  for (const groups of grouped) {
    let previousEnd = -Infinity,
      run = [],
      interval = null;
    const flush = (confirmedEnd = true) => {
      if (run.length >= 4) {
        runs.push({
          confirmedEnd,
          part: run[0].part,
          beat: run[0].beat,
          length: run.length,
          noteIds: run.flatMap((g) => g.attacks.map((n) => n.id)),
        });
        run.forEach((g, i) =>
          candidates.push(
            cue("repeat", g, {
              progress: (i + 1) / run.length,
              release: confirmedEnd && i === run.length - 1,
              runLength: run.length,
              runIndex: i,
            }),
          ),
        );
      }
      run = [];
      interval = null;
    };
    for (const g of groups) {
      const silence = g.beat - previousEnd;
      if (g.attacks.length && silence >= 2 - EPS)
        candidates.push(
          cue("entrance", g, {
            initial: previousEnd === -Infinity,
            silenceBeats: previousEnd === -Infinity ? null : silence,
          }),
        );
      previousEnd = Math.max(previousEnd, g.endBeat);
      // A sustained/tied voice prevents a polyphonic group being mistaken for
      // a repeated attack. Actual chords are compared as complete pitch sets.
      if (!g.attacks.length || g.attacks.length !== g.notes.length) {
        flush();
        continue;
      }
      const prev = run.at(-1),
        step = prev ? g.beat - prev.beat : 0;
      const contiguous =
        prev &&
        g.signature === prev.signature &&
        step > EPS &&
        step <= 1 + EPS &&
        g.beat - prev.endBeat >= -EPS &&
        g.beat - prev.endBeat <= 0.125 + EPS &&
        (interval === null ||
          Math.abs(step - interval) <= Math.max(EPS, interval * 0.15));
      if (prev && !contiguous) flush();
      if (run.length === 1) interval = step;
      run.push(g);
    }
    // An excerpt can cut off a repeated figure. Without a following musical
    // event we do not pretend its final visible attack is a resolved ending.
    flush(false);
  }

  const singleAttack = (g) => g.notes.length === 1 && g.attacks.length === 1;
  const connected = (a, b) =>
    b.beat > a.beat + EPS &&
    b.beat - a.beat <= 1 + EPS &&
    b.beat - a.endBeat >= -EPS &&
    b.beat - a.endBeat <= 0.125 + EPS;
  for (const groups of grouped) {
    // An earlier long voice can still sound beneath later short notes. Require
    // the whole part to be clear, not just the immediately preceding group.
    let soundingUntil = -Infinity;
    const clearLine = new Set();
    for (const g of groups) {
      if (g.beat >= soundingUntil - EPS) clearLine.add(g);
      soundingUntil = Math.max(soundingUntil, g.endBeat);
    }
    const melodicAttack = (g) => singleAttack(g) && clearLine.has(g) && Number.isFinite(g.notes[0].pitch);
    let line = [],
      direction = 0;
    const finishLine = () => {
      if (line.length >= 4) {
        directionRuns.push({
          part: line[0].part,
          beat: line[0].beat,
          direction,
          length: line.length,
          noteIds: line.map((g) => g.attacks[0].id),
        });
        line.forEach((g, i) =>
          candidates.push(
            cue("direction", g, { direction, progress: i / (line.length - 1) }),
          ),
        );
      }
    };
    for (const g of groups) {
      if (!melodicAttack(g)) {
        finishLine();
        line = [];
        direction = 0;
        continue;
      }
      const prev = line.at(-1),
        interval = prev ? g.notes[0].pitch - prev.notes[0].pitch : 0;
      const sign = Math.sign(interval);
      if (prev && connected(prev, g) && sign && Math.abs(interval) <= 12) {
        if (direction && direction !== sign) {
          finishLine();
          line = [prev];
        }
        direction = sign;
        line.push(g);
      } else {
        finishLine();
        line = [g];
        direction = 0;
      }
    }
    finishLine();

    // Duration alone determines a hold, including consecutive long notes and
    // notes after rests. Keep the single-voice safeguard; ties are one sound.
    let lastHoldEnd = -Infinity;
    for (let i = 0; i < groups.length; i++) {
      const g = groups[i];
      if (!melodicAttack(g)) continue;
      const segments = [g.notes[0]];
      let endBeat = g.endBeat,
        j = i + 1;
      while (j < groups.length) {
        const next = groups[j],
          n = next.notes[0];
        if (
          next.notes.length !== 1 ||
          !n.tie_stop ||
          n.attack ||
          n.pitch !== segments[0].pitch ||
          Math.abs(next.beat - endBeat) > EPS
        )
          break;
        segments.push(n);
        endBeat = next.endBeat;
        j++;
      }
      const duration = endBeat - g.beat;
      if (duration < 2 - EPS || g.beat < lastHoldEnd - EPS)
        continue;
      // Reject a second sounding voice during this held interval.
      if (j < groups.length && groups[j].beat < endBeat - EPS) continue;
      const end = Math.max(...segments.map((n) => n.end));
      sustains.push({
        ...cue("sustain", g),
        end,
        endBeat,
        segments: segments.map((n) => ({
          id: n.id,
          start: n.start,
          end: n.end,
          y: n.y || 0,
        })),
        sourceNoteIds: segments.map((n) => n.id),
      });
      lastHoldEnd = endBeat;
    }
  }

  // Count distinct parts, never chord notes. An arrival must rise above the
  // recent coordination level; a busy repeated tutti does not keep exploding.
  const atBeat = new Map();
  for (const groups of grouped)
    for (const g of groups)
      if (g.attacks.length) {
        const key = beatKey(g.beat);
        if (!atBeat.has(key)) atBeat.set(key, []);
        atBeat.get(key).push(g);
      }
  const beats = [...atBeat.values()].sort((a, b) => a[0].beat - b[0].beat),
    arrivals = [];
  let left = 0,
    sum = 0,
    lastArrival = -Infinity,
    lastBloom = -Infinity;
  const cooldown = Math.max(4, beatsPerBar * 2);
  const bloomCooldown = Math.max(8, beatsPerBar * 4);
  for (let i = 0; i < beats.length; i++) {
    const groups = beats[i],
      beat = groups[0].beat;
    while (left < i && beats[left][0].beat < beat - 4 - EPS)
      sum -= beats[left++].length;
    const average = i > left ? sum / (i - left) : 0,
      count = groups.length;
    if (
      partCount >= 2 &&
      count / partCount >= 0.75 &&
      count - average >= Math.max(1, partCount * 0.25) - EPS &&
      beat - lastArrival >= cooldown - EPS
    ) {
      const id = `ensemble:${beatKey(beat)}`;
      // One envelope across the ensemble, set by its fastest participating part.
      const interval = Math.min(...groups.map((g) => g.attackInterval ?? Infinity));
      const attackInterval = Number.isFinite(interval) ? interval : null;
      // Larger blooms require a stronger rise in coordinated participation,
      // with their own four-bar spacing. This is not a loudness/climax claim.
      const contrast = (count - average) / partCount;
      const bloomStrength = contrast >= 0.4 - EPS && beat - lastBloom >= bloomCooldown - EPS
        ? Math.min(1, 0.7 + (contrast - 0.4) * 0.5) : 0;
      if (bloomStrength) lastBloom = beat;
      const events = groups.map((g) =>
        cue("ensemble", g, { ensembleId: id, strength: count / partCount, attackInterval, bloomStrength }),
      );
      arrivals.push({
        id,
        beat,
        start: Math.min(...events.map((e) => e.start)),
        kind: "ensemble",
        attackInterval,
        bloomStrength,
        parts: groups.map((g) => g.part),
        events,
      });
      candidates.push(...events);
      lastArrival = beat;
    }
    sum += count;
  }
  // One visual accent per part/onset. A larger shared arrival takes precedence.
  const priority = { direction: 0, repeat: 1, entrance: 2, ensemble: 3 },
    chosen = new Map();
  for (const e of candidates) {
    const key = `${e.part}:${beatKey(e.beat)}`;
    if (!chosen.has(key) || priority[e.kind] > priority[chosen.get(key).kind])
      chosen.set(key, e);
  }
  const events = [...chosen.values()].sort(
    (a, b) => a.start - b.start || a.part - b.part,
  );
  arrivals.sort((a, b) => a.start - b.start);
  sustains.sort((a, b) => a.start - b.start || a.part - b.part);
  const sustainsByPart = Array.from({ length: partCount }, () => []);
  for (const e of sustains) sustainsByPart[e.part].push(e);
  const byNote = new Map();
  for (const e of events) for (const id of e.noteIds) byNote.set(id, e);
  const entrance =
    events.find((e) => e.kind === "entrance" && !e.initial) ||
    events.find((e) => e.kind === "entrance");
  const repeat = events.find((e) => e.kind === "repeat" && e.release);
  return {
    events,
    arrivals,
    runs,
    directionRuns,
    sustains,
    sustainsByPart,
    byNote,
    examples: {
      entrance,
      repeat,
      ensemble: arrivals[0],
      direction: events.find((e) => e.kind === "direction"),
      sustain: sustains[0],
    },
    rules: {
      restBeats: 2,
      repeatMinAttacks: 4,
      repeatMaxInterval: 1,
      ensembleFraction: 0.75,
      ensembleCooldownBeats: cooldown,
      bloomContrast: 0.4,
      bloomCooldownBeats: bloomCooldown,
      directionMinAttacks: 4,
      directionMaxInterval: 1,
      directionMaxSemitones: 12,
      sustainMinBeats: 2,
      sustainReleaseSeconds: HOLD_RELEASE,
    },
  };
}

// Held cues never overlap within a part. Query each part's latest cue instead
// of scanning every sustained note in a long piece on every animation frame.
export function sustainsAt(patterns, time, focusedPart = null) {
  const result = [],
    lanes = patterns.sustainsByPart;
  const first = focusedPart === null ? 0 : focusedPart,
    last = focusedPart === null ? lanes.length : first + 1;
  for (let p = first; p < last; p++) {
    const lane = lanes[p];
    if (!lane) continue;
    let lo = 0,
      hi = lane.length;
    while (lo < hi) {
      const mid = (lo + hi) >> 1;
      if (lane[mid].start <= time) lo = mid + 1;
      else hi = mid;
    }
    const e = lane[lo - 1];
    if (e && time < e.end + HOLD_RELEASE) result.push(e);
  }
  return result;
}

export function eventsAt(events, time, life = 0.8) {
  let lo = 0,
    hi = events.length;
  while (lo < hi) {
    const mid = (lo + hi) >> 1;
    if (events[mid].start < time - life) lo = mid + 1;
    else hi = mid;
  }
  const result = [];
  for (let i = lo; i < events.length && events[i].start <= time; i++)
    result.push(events[i]);
  return result;
}
