// Celebrate the first successful playback, independently of the audio clock.
export function setupPlayCelebration() {
  const audio = document.getElementById('audio');
  const button = document.getElementById('play');
  const transport = button.closest('.transport');

  // Have the two tiny icons ready before the listener presses Play.
  for (const name of ['music-note', 'music-note-beamed']) {
    const icon = new Image();
    icon.src = new URL(`./brand/icons/${name}.svg`, import.meta.url).href;
  }

  audio.addEventListener('playing', () => {
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const bounds = transport.getBoundingClientRect();
    const trigger = button.getBoundingClientRect();
    const x = trigger.left + trigger.width / 2 - bounds.left;
    const y = trigger.top + trigger.height / 2 - bounds.top;
    const burst = document.createElement('span');
    burst.className = 'play-celebration';
    burst.setAttribute('aria-hidden', 'true');
    burst.style.cssText = `--origin-x:${x}px;--origin-y:${y}px`;
    // Fan through the play bar; never cover the moving score or catch input.
    const paths = [[-54,-18,-35],[-43,30,20],[-22,62,-18],[12,74,26],
      [47,57,-30],[73,25,18],[103,-16,-22],[135,10,32],
      [149,52,-25],[110,77,20],[65,79,34],[26,-23,-16]];
    for (const [index, [dx, dy, turn]] of paths.entries()) {
      const note = document.createElement('span');
      const size = 24 + index % 4 * 4;
      const inset = size / 2 + 2;
      const endX = Math.max(inset, Math.min(bounds.width - inset, x + dx));
      const endY = Math.max(inset, Math.min(bounds.height - inset, y + dy));
      note.className = 'play-note';
      note.style.cssText = `--x:${endX - x}px;--y:${endY - y}px;--turn:${turn}deg;--size:${size}px;--delay:${index % 3 * 20}ms`;
      burst.append(note);
    }
    transport.append(burst);
    const cleanup = setTimeout(() => burst.remove(), 700);
    window.addEventListener('pagehide', () => {
      clearTimeout(cleanup);
      burst.remove();
    }, { once: true });
  }, { once: true });
}
