// A small, independent invitation; copying never changes playback or focus.
const SHARING_PHRASES = [
  ['Be the friend with great taste.', 'Pass it on.'],
  ['Your group chat needs this.', 'Trust your ears.'],
  ['Gatekeeping this would be rude.', 'Pass it on.'],
  ['Know someone who thinks classical is boring?'],
  ['Give someone goosebumps.', 'From a safe distance.'],
  ['A much better use of “you have to hear this.”'],
  ['Send a little drama.', 'The orchestral kind.'],
];

export function setupPlayerSharing() {
  const timeline = document.querySelector('.transport .timeline');
  const canonical = document.querySelector('link[rel="canonical"]')?.href;
  // Review players can exercise the same UI without inventing a public URL.
  const localPreview = !canonical && document.body.hasAttribute('data-local-preview')
    && ['localhost', '127.0.0.1', '[::1]'].includes(location.hostname);
  const shareURL = canonical || (localPreview ? location.href : null);
  if (!timeline || !shareURL) return;

  const invitation = document.createElement('div');
  invitation.className = 'player-sharing';
  invitation.innerHTML = `
    <p class="share-invitation"></p>
    <div class="share-action">
      <button class="share-copy" type="button">
        <span class="share-copy-icon" aria-hidden="true"></span>${localPreview ? 'Copy local link' : 'Copy link'}
      </button>
      <span class="share-status" role="status" aria-live="polite" aria-atomic="true"></span>
      <span class="share-notes" aria-hidden="true"></span>
    </div>
    <label class="share-manual" hidden>Copy this link:
      <input type="url" readonly aria-label="Link to this piece">
    </label>`;
  // Pick once per page load, so playback and copying never change the message.
  const [message, tagline] = SHARING_PHRASES[Math.floor(Math.random() * SHARING_PHRASES.length)];
  const copy = invitation.querySelector('.share-invitation');
  copy.textContent = message;
  if (tagline) {
    const ending = document.createElement('span');
    ending.textContent = tagline;
    copy.append(' ', ending);
  }
  timeline.append(invitation);

  const button = invitation.querySelector('.share-copy');
  const status = invitation.querySelector('.share-status');
  const notes = invitation.querySelector('.share-notes');
  const manual = invitation.querySelector('.share-manual');
  const link = manual.querySelector('input');
  link.value = shareURL;
  if (localPreview) button.title = 'This preview link works only on this computer.';
  let pending = false;
  let statusTimer, notesTimer;

  function celebrate() {
    clearTimeout(notesTimer);
    notes.replaceChildren();
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    // Fixed, bounded paths keep the flourish close to the button.
    const paths = [[-74,-23,-28],[-57,-48,15],[-30,-62,-18],[23,-64,24],
      [52,-47,-14],[74,-20,32],[-62,12,-20],[61,14,18]];
    for (const [index, [x, y, turn]] of paths.entries()) {
      const note = document.createElement('span');
      note.className = 'share-note';
      note.style.cssText = `--x:${x}px;--y:${y}px;--turn:${turn}deg;--delay:${index % 3 * 35}ms`;
      notes.append(note);
    }
    notesTimer = setTimeout(() => notes.replaceChildren(), 1100);
  }

  function copyWithSelection() {
    // Older browsers and embedded webviews may not expose Clipboard.writeText.
    const selection = document.createElement('textarea');
    selection.value = shareURL;
    selection.className = 'share-clipboard-buffer';
    selection.setAttribute('readonly', '');
    const focused = document.activeElement;
    invitation.append(selection);
    let copied = false;
    try {
      selection.focus({ preventScroll: true });
      selection.select();
      copied = document.execCommand('copy');
    } finally {
      selection.remove();
      focused?.focus({ preventScroll: true });
    }
    if (!copied) throw new Error('Clipboard unavailable');
  }

  button.addEventListener('click', async () => {
    if (pending) return;
    pending = true;
    clearTimeout(statusTimer);
    status.textContent = '';
    try {
      try {
        await navigator.clipboard.writeText(shareURL);
      } catch {
        copyWithSelection();
      }
      manual.hidden = true;
      status.textContent = localPreview ? 'Local link copied.' : 'Copied. Take a bow.';
      celebrate();
      statusTimer = setTimeout(() => { status.textContent = ''; }, 3000);
    } catch {
      // Only show a manual option when both clipboard methods actually fail.
      manual.hidden = false;
      link.focus({ preventScroll: true });
      link.select();
    } finally {
      pending = false;
    }
  });
}
