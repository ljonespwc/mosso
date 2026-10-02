// Layout and reading controls are independent of the audio clock.
export function setupInformationPanel() {
  const player = document.getElementById('player');
  const panel = document.getElementById('piece-panel');
  const trigger = document.getElementById('about-toggle');
  const close = document.getElementById('about-close');
  const reading = panel.querySelector('.panel-reading');
  const scrollCue = document.getElementById('panel-scroll-cue');
  let focusTimer;
  function updateScrollCue() {
    const hidden = panel.inert || reading.scrollHeight - reading.clientHeight - reading.scrollTop <= 4;
    // Keep keyboard focus in the reading area when the last scroll removes More.
    if (hidden && !panel.inert && document.activeElement === scrollCue) reading.focus({ preventScroll: true });
    scrollCue.hidden = hidden;
  }
  scrollCue.addEventListener('click', () => {
    const visibleTextHeight = reading.clientHeight - panel.querySelector('.panel-top').offsetHeight - scrollCue.offsetHeight;
    reading.scrollBy({
      top: Math.max(120, visibleTextHeight - 24),
      behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth',
    });
  });
  reading.addEventListener('scroll', updateScrollCue, { passive: true });
  // Both the viewport and the content can change: resizing, fonts, and open credits.
  const readingObserver = new ResizeObserver(updateScrollCue);
  readingObserver.observe(reading);
  for (const section of reading.children) readingObserver.observe(section);
  function setOpen(open) {
    clearTimeout(focusTimer);
    if (!open && panel.contains(document.activeElement)) trigger.focus({ preventScroll: true });
    panel.inert = !open;
    panel.setAttribute('aria-hidden', String(!open));
    trigger.setAttribute('aria-expanded', String(open));
    player.classList.toggle('panel-open', open);
    updateScrollCue();
    // A zero-width closing track cannot receive focus until it has expanded.
    // Don't steal focus if the listener has already moved back to the score.
    if (open) focusTimer = setTimeout(() => {
      if (document.activeElement === trigger) close.focus({ preventScroll: true });
    }, matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 270);
  }
  trigger.addEventListener('click', () => setOpen(trigger.getAttribute('aria-expanded') !== 'true'));
  close.addEventListener('click', () => setOpen(false));
  panel.addEventListener('keydown', event => {
    // Leave fullscreen Escape to the browser; outside the panel, the player's
    // existing Escape-to-clear-focus behaviour remains unchanged.
    if (event.code === 'Escape' && !document.fullscreenElement) {
      event.preventDefault();
      event.stopPropagation();
      setOpen(false);
    }
  });
}
