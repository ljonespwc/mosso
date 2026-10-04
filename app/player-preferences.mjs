// Audio and image strength are shared on this origin; backgrounds are per piece.
// Storage is optional for playback.
const key = 'mosso-player-preferences';

export function readPlayerPreferences() {
  try {
    const saved = JSON.parse(localStorage.getItem(key));
    if (!saved || typeof saved !== 'object' || Array.isArray(saved)) return {};
    const preferences = {};
    if (typeof saved.volume === 'number' && saved.volume >= 0 && saved.volume <= 1)
      preferences.volume = saved.volume;
    if (typeof saved.muted === 'boolean') preferences.muted = saved.muted;
    // The old shared background has no piece identity, so it no longer applies.
    if (Number.isInteger(saved.imageStrength) && saved.imageStrength >= 15 && saved.imageStrength <= 65)
      preferences.imageStrength = saved.imageStrength;
    return preferences;
  } catch {
    return {};
  }
}

export function savePlayerPreferences(changes) {
  try {
    // Merge only changed settings so audio and background controls stay independent.
    localStorage.setItem(key, JSON.stringify({ ...readPlayerPreferences(), ...changes }));
  } catch { /* Disabled or full storage must not interrupt the player. */ }
}

function backgroundKey(pathname) {
  // Directory and index.html URLs identify the same piece; callers use pathname
  // so query parameters and fragments never create separate preferences.
  const path = pathname.replace(/\/index\.html$/, '/').replace(/\/?$/, '/');
  return `mosso-piece-background:${path}`;
}

export function readPieceBackground(pathname) {
  try {
    // Missing means use the piece default; an empty string means No background.
    return localStorage.getItem(backgroundKey(pathname)) ?? undefined;
  } catch {
    return undefined;
  }
}

export function savePieceBackground(pathname, background) {
  if (typeof background !== 'string') return;
  try {
    localStorage.setItem(backgroundKey(pathname), background);
  } catch { /* Disabled or full storage must not interrupt the player. */ }
}
