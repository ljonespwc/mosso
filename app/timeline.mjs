// A static interval index: seeking and long sustained notes do not require
// rescanning the whole passage covered by the longest note in the piece.
export class NoteTimeline {
  constructor(notes) {
    this.notes = notes;
    this.size = 1;
    while (this.size < notes.length) this.size *= 2;
    this.ends = new Float64Array(this.size * 2).fill(-Infinity);
    for (let i = 0; i < notes.length; i++) {
      const n = notes[i];
      this.ends[this.size + i] = Math.max(n.end + 0.18, n.start + 0.27);
    }
    for (let i = this.size - 1; i; i--)
      this.ends[i] = Math.max(this.ends[i * 2], this.ends[i * 2 + 1]);
  }

  at(time, result) {
    result.length = 0;
    this.visit(1, 0, this.size, time, result);
    return result;
  }

  visit(node, lo, hi, time, result) {
    if (
      lo >= this.notes.length ||
      this.notes[lo].start > time ||
      this.ends[node] <= time
    )
      return;
    if (hi - lo === 1) {
      result.push(this.notes[lo]);
      return;
    }
    const mid = (lo + hi) >> 1;
    this.visit(node * 2, lo, mid, time, result);
    this.visit(node * 2 + 1, mid, hi, time, result);
  }
}

// One merged activity lane per instrument, independent of focus and attacks.
// Brief gaps stay connected; ties, chords and overlaps remain one active span.
export class InstrumentActivity {
  constructor(notes, partCount) {
    this.lanes = Array.from({ length: partCount }, () => []);
    for (const n of notes) {
      const lane = this.lanes[n.part], last = lane.at(-1);
      if (last && n.start - last.end <= 0.1 + 1e-9)
        last.end = Math.max(last.end, n.end);
      else lane.push({ start: n.start, end: n.end });
    }
  }

  at(time, result) {
    for (let p = 0; p < this.lanes.length; p++) {
      const lane = this.lanes[p];
      let lo = 0, hi = lane.length;
      while (lo < hi) {
        const mid = (lo + hi) >> 1;
        if (lane[mid].start <= time) lo = mid + 1;
        else hi = mid;
      }
      const span = lane[lo - 1];
      let level = 0;
      if (span && time < span.end + 0.16) {
        level = Math.max(0, Math.min(1,
          (time - span.start) / 0.045,
          (span.end + 0.16 - time) / 0.16));
      }
      // Smooth colour transitions without maintaining animation history.
      result[p] = level * level * (3 - 2 * level);
    }
    return result;
  }
}

// Locate performed measures, including an explicitly extended cadenza.
export function measureAtBeat(piece, beat) {
  if (!piece.bar_beats)
    return Math.max(1, Math.min(piece.bars, Math.floor(beat / piece.beats_per_bar) + 1));
  let lo = 0, hi = piece.bar_beats.length - 1;
  while (lo < hi) {
    const mid = (lo + hi + 1) >> 1;
    if (piece.bar_beats[mid] <= beat) lo = mid;
    else hi = mid - 1;
  }
  return Math.min(lo + 1, piece.bars);
}

// Check the contract once at load time, before a malformed asset can fail in
// the animation loop. The score remains the source of musical truth.
export function validateScore(data) {
  const fail = (detail) => {
    throw new Error(`Invalid score: ${detail}`);
  };
  const parts = data.piece?.parts,
    L = data.layout;
  if (!parts?.length || !data.notes?.length || !L)
    fail("missing parts, notes, or layout");
  for (const k of [
    "W",
    "H",
    "TOP",
    "BOTTOM",
    "LEFT",
    "RIGHT",
    "NOW",
    "SPEED",
    "PAD",
    "LEAD",
    "FINISH",
    "DURATION",
    "TW",
    "SCORETOP",
    "CW",
    "CH",
  ]) {
    if (!Number.isFinite(L[k])) fail(`layout ${k}`);
  }
  if (
    L.W <= 0 ||
    L.H <= 0 ||
    L.TW <= 0 ||
    L.SPEED <= 0 ||
    L.CW <= 0 ||
    L.CH <= 0 ||
    L.BOTTOM <= L.TOP ||
    L.DURATION <= 0
  )
    fail("layout dimensions");
  if (
    !(data.assetScale > 0) ||
    !data.tiles?.length ||
    !data.atlases?.length ||
    !data.sprites?.length
  )
    fail("missing artwork");
  if (!(data.piece.beats_per_bar > 0) || !(data.piece.bars > 0))
    fail("meter or bar count");
  const boundaries = data.piece.bar_beats, sourceMeasures = data.piece.source_measures;
  if (boundaries && (boundaries.length !== data.piece.bars + 1 || boundaries[0] !== 0 ||
      boundaries.some((b,i) => !Number.isFinite(b) || (i > 0 && b <= boundaries[i-1]))))
    fail("measure boundaries");
  if (sourceMeasures && (!Number.isInteger(data.piece.written_bars) || data.piece.written_bars < 1 ||
      sourceMeasures.length !== data.piece.bars ||
      sourceMeasures.some(m => !Number.isInteger(m) || m < 1 || m > data.piece.written_bars)))
    fail("written measure map");
  if (L.CY?.length !== parts.length || data.portraits?.length !== parts.length)
    fail("part layout mismatch");
  const spriteOK = (id) =>
    Number.isInteger(id) && id >= 0 && id < data.sprites.length;
  for (let p = 0; p < parts.length; p++) {
    if (!/^#[0-9a-f]{6}$/i.test(parts[p].color) || !Number.isFinite(L.CY[p]))
      fail(`part ${p}`);
    if (!data.portraits[p]?.length || !data.portraits[p].every(spriteOK))
      fail(`portrait ${p}`);
  }
  for (const s of data.sprites) {
    if (
      s.length !== 7 ||
      !s.every(Number.isFinite) ||
      !Number.isInteger(s[0]) ||
      !data.atlases[s[0]] ||
      s[1] < 0 ||
      s[2] < 0 ||
      s[3] <= 0 ||
      s[4] <= 0
    )
      fail("sprite rectangle");
  }
  let previous = -Infinity;
  const ids = new Set();
  for (const n of data.notes) {
    if (!n.id || ids.has(n.id)) fail("duplicate or missing note id");
    ids.add(n.id);
    if (!Number.isInteger(n.part) || !parts[n.part]) fail(`part for ${n.id}`);
    if (
      !["start", "end", "beat", "duration", "y"].every((k) =>
        Number.isFinite(n[k]),
      ) ||
      n.start < previous ||
      n.end < n.start ||
      n.duration <= 0
    )
      fail(`timing for ${n.id}`);
    if (n.unpitched === true ? n.pitch !== null : !Number.isFinite(n.pitch))
      fail(`pitch for ${n.id}`);
    if (
      !spriteOK(n.glyph) ||
      !spriteOK(n.pulse) ||
      !Array.isArray(n.particles) ||
      !n.particles.every((p) => p.length === 4 && p.every(Number.isFinite))
    )
      fail(`artwork for ${n.id}`);
    if (
      typeof n.attack !== "boolean" ||
      typeof n.tie_stop !== "boolean" ||
      (n.attack && n.tie_stop)
    )
      fail(`attack for ${n.id}`);
    previous = n.start;
  }
  previous = -Infinity;
  let beat = -Infinity;
  if (!data.anchors?.length) fail("missing alignment");
  for (const a of data.anchors) {
    if (
      !Number.isFinite(a.time) ||
      !Number.isFinite(a.beat) ||
      a.time <= previous ||
      a.beat <= beat
    )
      fail("alignment order");
    previous = a.time;
    beat = a.beat;
  }
}
