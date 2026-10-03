// Decorative, silent motif. These source-engraved shapes are not a performance.
(() => {
  const canvas = document.querySelector('#note-motion');
  const context = canvas.getContext('2d');
  const toggle = document.querySelector('.motion-toggle');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const palette = ['#ffd477', '#ffad65', '#ff829f', '#e889f2', '#afa0ff', '#77b9ff', '#66eadb', '#b1eb86'];
  const rgb = palette.map(hex => [1, 3, 5].map(i => parseInt(hex.slice(i, i + 2), 16)));
  const SCALE = .073;
  const SPEED = 140;
  let cycle = 1;
  let notes = [], beams = [], width = 0, height = 0, elapsed = 0;
  let ready = false, inView = true, paused = false, frame = 0, last = null;

  function asset(path, box) {
    return new Promise((resolve, reject) => {
      const image = new Image();
      image.onload = () => {
        const surface = document.createElement('canvas');
        // Reusable, sharply rendered source artwork; recolour without new allocations.
        surface.width = Math.ceil(box[2] * SCALE * 2);
        surface.height = Math.ceil(box[3] * SCALE * 2);
        const ctx = surface.getContext('2d');
        resolve({ image, surface, ctx, box: box.map(v => v * SCALE) });
      };
      image.onerror = () => reject(new Error('Could not load note artwork: ' + path));
      image.src = path;
    });
  }

  function paintAsset(art, x, y, fill, opacity, bloom = 0) {
    const { surface, ctx, image, box } = art;
    ctx.globalCompositeOperation = 'source-over';
    ctx.clearRect(0, 0, surface.width, surface.height);
    ctx.drawImage(image, 0, 0, surface.width, surface.height);
    ctx.globalCompositeOperation = 'source-in';
    ctx.fillStyle = fill;
    ctx.fillRect(0, 0, surface.width, surface.height);
    context.globalAlpha = opacity;
    if (bloom > 0) {
      context.shadowColor = fill;
      context.shadowBlur = bloom;
    }
    context.drawImage(surface, x + box[0], y + box[1], box[2], box[3]);
    context.shadowBlur = 0;
    context.globalAlpha = 1;
  }

  const clamp = (v, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, v));
  const fade = x => clamp(x / 65) * clamp((width - x) / 75);

  function render() {
    if (!ready || !width) return;
    context.clearRect(0, 0, width, height);
    const offset = (elapsed * SPEED + 48) % cycle;
    const baseline = height * .54;
    const gate = width * .50;
    const start = -1, end = Math.ceil(width / cycle) + 1;
    // Only the most recent note to cross the exact midpoint can be coloured.
    let active = null;
    for (let repeat = start; repeat <= end; repeat++) {
      const shift = repeat * cycle - offset;
      for (const note of notes) {
        const x = note.x + shift;
        const age = (gate - x - 8) / SPEED;
        if (age >= 0 && age < .26 && (!active || age < active.age)) active = { note, repeat, age };
      }
    }
    if (reduced.matches) active = null;
    for (let repeat = start; repeat <= end; repeat++) {
      const shift = repeat * cycle - offset;
      for (const beam of beams) {
        const x = beam.art.box[0] + shift;
        if (x + beam.art.box[2] < -20 || x > width + 20) continue;
        paintAsset(beam.art, shift, baseline, '#b9c0bb', .70 * fade(x + beam.art.box[2] / 2));
      }
      for (const note of notes) {
        const x = note.x + shift, y = baseline + note.y;
        if (x < -55 || x > width + 55) continue;
        const edge = fade(x + 8);
        const lit = active?.note === note && active.repeat === repeat;
        const c = rgb[note.index % rgb.length];
        const fill = lit ? `rgb(${c})` : '#c0c6c2';
        const age = lit ? active.age : 0;
        const pulse = lit ? Math.exp(-age * 5) : 0;
        if (lit) {
          const halo = context.createRadialGradient(x + 8, y, 1, x + 8, y, 40);
          halo.addColorStop(0, `rgba(${c},${pulse * .50 * edge})`);
          halo.addColorStop(.28, `rgba(${c},${pulse * .20 * edge})`);
          halo.addColorStop(1, `rgba(${c},0)`);
          context.fillStyle = halo;
          context.fillRect(x - 33, y - 41, 82, 82);
          for (let p = 0; p < 5; p++) {
            const t = age + p * .018;
            const alpha = Math.max(0, 1 - t / .32) * .85 * edge;
            context.fillStyle = `rgba(${c},${alpha})`;
            context.beginPath();
            context.arc(x + 12 + t * (70 + p * 20), y + Math.sin(note.index * 2 + p * 2.4) * (4 + t * 60), 1.25 - p * .13, 0, Math.PI * 2);
            context.fill();
          }
        }
        paintAsset(note.art, x, y, fill, edge * (lit ? 1 : .77), pulse * 20);
      }
    }
    canvas.dataset.offset = offset.toFixed(2);
    canvas.dataset.activeNotes = active ? '1' : '0';
  }

  function animate(now) {
    if (last !== null) elapsed += Math.min((now - last) / 1000, .05);
    last = now;
    render();
    frame = requestAnimationFrame(animate);
  }

  function sync() {
    cancelAnimationFrame(frame);
    frame = 0;
    last = null;
    const shouldRun = ready && inView && !document.hidden && !paused && !reduced.matches;
    canvas.dataset.state = shouldRun ? 'playing' : 'paused';
    toggle.textContent = reduced.matches ? 'Motion reduced' : paused ? 'Play animation' : 'Pause animation';
    toggle.setAttribute('aria-label', toggle.textContent);
    toggle.disabled = reduced.matches;
    render();
    if (shouldRun) frame = requestAnimationFrame(animate);
  }

  function resize() {
    const rect = canvas.getBoundingClientRect();
    width = rect.width;
    height = rect.height;
    const dpr = Math.min(devicePixelRatio || 1, 2);
    canvas.width = Math.round(width * dpr);
    canvas.height = Math.round(height * dpr);
    context.setTransform(dpr, 0, 0, dpr, 0, 0);
    render();
  }

  toggle.addEventListener('click', () => { paused = !paused; sync(); });
  reduced.addEventListener('change', sync);
  document.addEventListener('visibilitychange', sync);
  new ResizeObserver(resize).observe(canvas);
  new IntersectionObserver(entries => { inView = entries[0].isIntersecting; sync(); }, { threshold: 0 }).observe(canvas);

  async function init() {
    const response = await fetch('images/home-notes/manifest.json');
    if (!response.ok) throw new Error('Could not load engraved note manifest');
    const manifest = await response.json();
    cycle = manifest.cycle;
    [notes, beams] = await Promise.all([
      Promise.all(manifest.notes.map(async (note, index) => ({ ...note, index, art: await asset(note.src, note.box) }))),
      Promise.all(manifest.beams.map(async beam => ({ art: await asset(beam.src, beam.box) }))),
    ]);
    ready = true;
    resize();
    sync();
  }
  init().catch(error => {
    console.error(error);
    toggle.textContent = 'Animation unavailable';
    toggle.disabled = true;
  });
})();
