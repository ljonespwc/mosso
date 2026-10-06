// Optional still artwork. Composite only on selection, intensity, or size changes;
// playback reuses one frame and keeps the score and effects on their existing clock.
import { readPlayerPreferences, savePlayerPreferences, readPieceBackground, savePieceBackground } from './player-preferences.mjs';

export function setupBackground({ canvas, layout: L, originalBackdrop, loadForeground, redraw,
  drawBackdrop = (context, image) => context.drawImage(image, 0, 0, L.W, L.H) }) {
  const $ = id => document.getElementById(id);
  const trigger = $('background-toggle');
  const panel = $('background-options');
  const choices = [...panel.querySelectorAll('[data-background]')];
  const strength = $('background-strength');
  const status = $('background-status');
  const frame = document.createElement('canvas');
  let selected = '', pendingForeground, artwork, foreground, dirty = true, selection = 0;
  const preferences = readPlayerPreferences();
  const piecePath = location.pathname;
  strength.value = preferences.imageStrength ?? 15;

  function updateStrength() {
    $('background-value').textContent = `${strength.value}%`;
    strength.style.setProperty('--progress', `${(Number(strength.value) - 15) * 2}%`);
    dirty = true;
  }
  updateStrength();

  function fit() {
    // Keep the longer picker inside the player's clipped frame and the viewport.
    const playerTop = Math.max(0, trigger.closest('.player').getBoundingClientRect().top);
    panel.style.maxHeight = `${Math.max(120, trigger.closest('.transport').getBoundingClientRect().top - playerTop - 20)}px`;
  }

  function open(show, returnFocus = false) {
    panel.hidden = !show;
    trigger.setAttribute('aria-expanded', String(show));
    if (show) {
      fit();
      const choice = choices.find(button => button.dataset.background === selected);
      choice.focus({ preventScroll: true });
      choice.scrollIntoView({ block: 'nearest' });
    }
    else if (returnFocus) trigger.focus({ preventScroll: true });
  }
  function update() {
    for (const button of choices) button.setAttribute('aria-pressed', String(button.dataset.background === selected));
    trigger.classList.toggle('active', Boolean(selected));
    strength.disabled = !selected;
    dirty = true;
    redraw();
  }
  trigger.addEventListener('click', () => open(panel.hidden));
  window.addEventListener('resize', () => { if (!panel.hidden) fit(); });
  $('background-close').addEventListener('click', () => open(false, true));
  panel.addEventListener('keydown', event => {
    if (event.code === 'Escape') {
      event.preventDefault();
      event.stopPropagation();
      open(false, true);
    }
  });
  document.addEventListener('pointerdown', event => {
    if (!panel.hidden && !panel.contains(event.target) && !trigger.contains(event.target)) open(false);
  });
  document.addEventListener('focusin', event => {
    if (!panel.hidden && !panel.contains(event.target) && event.target !== trigger) open(false);
  });
  async function choose(button, persist = true) {
    const token = ++selection;
    const next = button.dataset.background;
    for (const choice of choices) choice.removeAttribute('aria-busy');
    if (!next || next === selected) {
      selected = next;
      if (!next) artwork = null;
      status.textContent = '';
      if (persist) savePieceBackground(piecePath, next);
      update();
      return;
    }
    status.textContent = `Loading ${button.textContent.toLowerCase()}…`;
    button.setAttribute('aria-busy', 'true');
    try {
      if (!pendingForeground) pendingForeground = loadForeground().catch(error => {
        pendingForeground = null;
        throw error;
      });
      const [nextArtwork, nextForeground] = await Promise.all([
        new Promise((resolve, reject) => {
          const image = new Image();
          image.onload = () => resolve(image);
          image.onerror = () => reject(new Error('Background image unavailable'));
          image.src = new URL(`backgrounds/${next}.webp`, import.meta.url).href;
        }),
        pendingForeground,
      ]);
      if (token !== selection) return;
      // Retain only the current decoded scenery; the browser caches file downloads.
      artwork = nextArtwork;
      foreground = nextForeground;
      selected = next;
      status.textContent = '';
      if (persist) savePieceBackground(piecePath, next);
      update();
    } catch {
      if (token !== selection) return;
      status.textContent = 'The background could not load. Your score is still ready; try again.';
      update();
    } finally {
      if (token === selection) button.removeAttribute('aria-busy');
    }
  }
  for (const button of choices) button.addEventListener('click', () => choose(button));
  strength.addEventListener('input', () => {
    updateStrength();
    savePlayerPreferences({ imageStrength: Number(strength.value) });
    redraw();
  });
  trigger.disabled = false;
  // An explicit choice applies only to this piece. Defaults are never saved.
  // A removed or invalid saved scene falls back to the piece's current default.
  const defaultBackground = $('player').dataset.defaultBackground;
  const initialBackground = readPieceBackground(piecePath) ?? defaultBackground;
  const initialChoice = choices.find(button => button.dataset.background === initialBackground)
    || choices.find(button => button.dataset.background === defaultBackground);
  if (initialChoice?.dataset.background) void choose(initialChoice, false);

  return {
    draw(context) {
      if (!selected) return false;
      const frameHeight = Math.round(canvas.width * L.H / L.W);
      if (dirty || frame.width !== canvas.width || frame.height !== frameHeight) {
        frame.width = canvas.width;
        frame.height = frameHeight;
        const c = frame.getContext('2d', { alpha: false });
        c.setTransform(frame.width / L.W, 0, 0, frame.height / L.H, 0, 0);
        drawBackdrop(c, originalBackdrop);
        // Scenery stays visible beneath the fixed clefs, then fades quickly
        // leftward into the solid instrument-name rail.
        const top = Math.max(0, L.SCORETOP - 11);
        const left = Math.max(0, L.LEFT - 150);
        const width = L.RIGHT - left, height = L.BOTTOM - top;
        const field = document.createElement('canvas');
        field.width = Math.ceil(width * frame.width / L.W);
        field.height = Math.ceil(height * frame.height / L.H);
        const f = field.getContext('2d');
        f.setTransform(field.width / width, 0, 0, field.height / height, 0, 0);
        const cover = Math.max(width / artwork.width, height / artwork.height);
        const sw = width / cover, sh = height / cover;
        f.drawImage(artwork, (artwork.width - sw) / 2, (artwork.height - sh) / 2, sw, sh, 0, 0, width, height);
        f.fillStyle = `rgba(4,6,5,${1 - Number(strength.value) / 100})`;
        f.fillRect(0, 0, width, height);
        f.save();
        f.translate(-left, -top);
        drawBackdrop(f, foreground);
        f.restore();
        f.globalCompositeOperation = 'destination-in';
        const horizontal = f.createLinearGradient(0, 0, width, 0);
        horizontal.addColorStop(0, '#fff0');
        horizontal.addColorStop(Math.min(.2, 42 / width), '#fff');
        horizontal.addColorStop(Math.max(.8, 1 - 60 / width), '#fff');
        horizontal.addColorStop(1, '#fff0');
        f.fillStyle = horizontal;
        f.fillRect(0, 0, width, height);
        const vertical = f.createLinearGradient(0, 0, 0, height);
        vertical.addColorStop(0, '#fff0');
        vertical.addColorStop(Math.min(.2, 28 / height), '#fff');
        vertical.addColorStop(Math.max(.8, 1 - 55 / height), '#fff');
        vertical.addColorStop(1, '#fff0');
        f.fillStyle = vertical;
        f.fillRect(0, 0, width, height);
        c.drawImage(field, left, top, width, height);
        dirty = false;
      }
      context.drawImage(frame, 0, 0, L.W, L.H);
      return true;
    },
  };
}
