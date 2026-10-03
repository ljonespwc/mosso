// Decorative, silent source-score motif; independent of the performance player.
(() => {
  const canvas = document.querySelector('#note-motion');
  const context = canvas.getContext('2d');
  const toggle = document.querySelector('.motion-toggle');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const palette = ['#ffd477', '#ffad65', '#ff829f', '#e889f2', '#afa0ff', '#77b9ff', '#66eadb', '#b1eb86'];
  const rgb = palette.map(hex => [1, 3, 5].map(i => parseInt(hex.slice(i, i + 2), 16)));
  const SPEED = 180;
  const flash = document.createElement('canvas');
  const flashContext = flash.getContext('2d');
  let score, notation, sprites, clef, edgeMask, staffInk;
  let width = 0, height = 0, elapsed = 0;
  let ready = false, inView = true, paused = false, frame = 0, last = null;

  function asset(name) {
    return new Promise((resolve, reject) => {
      const image = new Image();
      image.onload = () => resolve(image);
      image.onerror = () => reject(new Error('Could not load score artwork: ' + name));
      image.src = 'images/home-notes/score/' + name;
    });
  }

  function paintFlash(note, x, y, fill, bloom) {
    const box = score.noteBox;
    flashContext.globalCompositeOperation = 'source-over';
    flashContext.clearRect(0, 0, flash.width, flash.height);
    flashContext.drawImage(sprites, ...note.sprite, 0, 0, flash.width, flash.height);
    flashContext.globalCompositeOperation = 'source-in';
    flashContext.fillStyle = fill;
    flashContext.fillRect(0, 0, flash.width, flash.height);
    context.shadowColor = fill;
    context.shadowBlur = bloom;
    context.drawImage(flash, x + box[0], y + box[1], box[2], box[3]);
    context.shadowBlur = 0;
  }

  function render() {
    if (!ready || !width) return;
    context.clearRect(0, 0, width, height);
    const offset = (elapsed * SPEED + 48) % score.cycle;
    const baseline = height * .48;
    const gate = width * .50;
    const start = -1, end = Math.ceil(width / score.cycle) + 1;
    let active = null;
    for (let repeat = start; repeat <= end; repeat++) {
      const shift = repeat * score.cycle - offset;
      // Reuse the complete engraving, retaining rests, beams, accidentals and
      // ledger lines. Only individual noteheads/stems receive the colour flash.
      if (shift < width && shift + score.cycle > 0) {
        context.globalAlpha = .77;
        context.drawImage(notation, shift, baseline - score.height / 2, score.cycle, score.height);
        context.globalAlpha = 1;
      }
      for (const note of score.notes) {
        const age = (gate - note.x - shift - score.headCenter) / SPEED;
        if (age >= 0 && age < .26 && (!active || age < active.age)) active = { note, shift, age };
      }
    }
    if (reduced.matches) active = null;
    if (active) {
      const { note, shift, age } = active;
      const x = note.x + shift, y = baseline + note.y;
      const c = rgb[note.index % rgb.length];
      const fill = `rgb(${c})`;
      const pulse = Math.exp(-age * 5);
      const halo = context.createRadialGradient(x + score.headCenter, y, 1, x + score.headCenter, y, 40);
      halo.addColorStop(0, `rgba(${c},${pulse * .50})`);
      halo.addColorStop(.28, `rgba(${c},${pulse * .20})`);
      halo.addColorStop(1, `rgba(${c},0)`);
      context.fillStyle = halo;
      context.fillRect(x - 33, y - 41, 82, 82);
      for (let p = 0; p < 5; p++) {
        const t = age + p * .018;
        const alpha = Math.max(0, 1 - t / .32) * .85;
        context.fillStyle = `rgba(${c},${alpha})`;
        context.beginPath();
        context.arc(x + 12 + t * (70 + p * 20), y + Math.sin(note.index * 2 + p * 2.4) * (4 + t * 60), 1.25 - p * .13, 0, Math.PI * 2);
        context.fill();
      }
      paintFlash(note, x, y, fill, pulse * 20);
    }

    // Fade the moving engraving before it reaches the fixed clef/key signature.
    // Mask only the score; the faint staff is drawn underneath afterwards.
    context.globalCompositeOperation = 'destination-in';
    context.fillStyle = edgeMask;
    context.fillRect(0, 0, width, height);
    context.globalCompositeOperation = 'destination-over';
    context.strokeStyle = staffInk;
    context.lineWidth = .8;
    context.beginPath();
    for (const y of score.staffLines) {
      context.moveTo(0, baseline + y);
      context.lineTo(width, baseline + y);
    }
    context.stroke();
    context.globalCompositeOperation = 'source-over';
    context.globalAlpha = .58;
    context.drawImage(clef, 6, baseline - score.height / 2, 80, score.height);
    context.globalAlpha = 1;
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
    if (!width) return;
    edgeMask = context.createLinearGradient(0, 0, width, 0);
    edgeMask.addColorStop(0, '#0000');
    edgeMask.addColorStop(Math.min(90 / width, .3), '#0000');
    edgeMask.addColorStop(Math.min(124 / width, .45), '#000');
    edgeMask.addColorStop(Math.max((width - 65) / width, .55), '#000');
    edgeMask.addColorStop(1, '#0000');
    staffInk = context.createLinearGradient(0, 0, width, 0);
    staffInk.addColorStop(0, '#b9c0bb00');
    staffInk.addColorStop(.04, '#b9c0bb38');
    staffInk.addColorStop(.88, '#b9c0bb38');
    staffInk.addColorStop(1, '#b9c0bb00');
    render();
  }

  toggle.addEventListener('click', () => { paused = !paused; sync(); });
  reduced.addEventListener('change', sync);
  document.addEventListener('visibilitychange', sync);
  new ResizeObserver(resize).observe(canvas);
  new IntersectionObserver(entries => { inView = entries[0].isIntersecting; sync(); }, { threshold: 0 }).observe(canvas);

  async function init() {
    const response = await fetch('images/home-notes/score/manifest.json');
    if (!response.ok) throw new Error('Could not load engraved score manifest');
    score = await response.json();
    score.notes.forEach((note, index) => { note.index = index; });
    [notation, sprites, clef] = await Promise.all([
      asset('notation.svg'), asset('notes.svg'), asset('clef.svg'),
    ]);
    flash.width = Math.ceil(score.noteBox[2] * 2);
    flash.height = Math.ceil(score.noteBox[3] * 2);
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
