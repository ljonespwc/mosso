// Shared across pieces on this origin; storage is optional for playback.
const key = 'mosso-player-preferences';

export function readPlayerPreferences() {
  try {
    const saved = JSON.parse(localStorage.getItem(key));
    if (!saved || typeof saved !== 'object' || Array.isArray(saved)) return {};
    const preferences = {};
    if (typeof saved.volume === 'number' && saved.volume >= 0 && saved.volume <= 1)
      preferences.volume = saved.volume;
    if (typeof saved.muted === 'boolean') preferences.muted = saved.muted;
    if (typeof saved.background === 'string') preferences.background = saved.background;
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
