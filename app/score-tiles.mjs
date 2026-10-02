// Keep visible tiles plus one ahead. Only a changed window starts async work.
// Fast scrubbing replaces the wanted window; at most three loads run at once,
// and late results from old seeks cannot repopulate the cache.
export class ScoreTiles {
  constructor(paths, layout, load) {
    this.paths = paths;
    this.layout = layout;
    this.load = load;
    this.images = new Map();
    this.pending = new Set();
    this.wanted = new Set();
    this.key = "";
    this.ticket = null;
    this.closed = false;
  }

  first(time) {
    const L = this.layout;
    return Math.max(
      0,
      Math.floor((L.PAD + L.SPEED * (time - L.LEAD) - (L.NOW - L.LEFT)) / L.TW),
    );
  }

  last(time) {
    const L = this.layout;
    return Math.min(
      this.paths.length - 1,
      Math.floor(
        (L.PAD + L.SPEED * (time - L.LEAD) - (L.NOW - L.LEFT) + L.CW) / L.TW,
      ),
    );
  }

  has(time) {
    const last = this.last(time);
    for (let i = this.first(time); i <= last; i++)
      if (!this.images.has(i)) return false;
    return true;
  }

  prefetch(time) {
    const first = this.first(time),
      last = Math.min(this.paths.length - 1, this.last(time) + 1);
    if (this.closed || this.key === `${first}:${last}`) return null;
    return this.ensure(time);
  }

  ensure(time) {
    if (this.closed) return Promise.resolve(false);
    const first = this.first(time),
      last = Math.min(this.paths.length - 1, this.last(time) + 1);
    const key = `${first}:${last}`;
    if (key === this.key) return this.ticket.promise;
    this.ticket?.resolve(false);
    this.key = key;
    this.wanted.clear();
    for (let i = first; i <= last; i++) this.wanted.add(i);
    for (const i of this.images.keys())
      if (!this.wanted.has(i)) this.images.delete(i);
    let resolve, reject;
    const promise = new Promise((yes, no) => {
      resolve = yes;
      reject = no;
    });
    this.ticket = { promise, resolve, reject };
    this.pump();
    return promise;
  }

  pump() {
    if (this.closed) return;
    for (const i of this.wanted) {
      if (this.pending.size >= 3) break;
      if (this.images.has(i) || this.pending.has(i)) continue;
      this.pending.add(i);
      Promise.resolve()
        .then(() => this.load(this.paths[i]))
        .then(
          (image) => {
            if (!this.closed && this.wanted.has(i)) this.images.set(i, image);
          },
          (error) => {
            if (!this.closed && this.wanted.has(i)) {
              this.ticket.reject(error);
              // Do not retry a failed tile every frame. A new window can retry it.
              this.wanted.delete(i);
            }
          },
        )
        .finally(() => {
          this.pending.delete(i);
          this.pump();
        });
    }
    if ([...this.wanted].every((i) => this.images.has(i)))
      this.ticket.resolve(true);
  }

  dispose() {
    this.closed = true;
    this.ticket?.resolve(false);
    this.wanted.clear();
    this.images.clear();
  }
}
