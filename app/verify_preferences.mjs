import assert from 'node:assert/strict';
import { readPlayerPreferences, savePlayerPreferences } from './player-preferences.mjs';

const key = 'mosso-player-preferences';
const records = new Map();
Object.defineProperty(globalThis, 'localStorage', { configurable: true, value: {
  getItem: name => records.get(name) ?? null,
  setItem: (name, value) => records.set(name, value),
} });

// First visits and damaged/non-object records leave the existing UI defaults intact.
for (const raw of [null, '{broken', 'null', '[]', 'true', '42']) {
  records.set(key, raw);
  assert.deepEqual(readPlayerPreferences(), {});
}
records.set(key, JSON.stringify({volume:2, muted:'false', background:42, imageStrength:100}));
assert.deepEqual(readPlayerPreferences(), {});
records.set(key, JSON.stringify({volume:'0.4', muted:false, imageStrength:14, currentTime:70, focusedPart:2}));
assert.deepEqual(readPlayerPreferences(), {muted:false}, 'bad fields do not discard valid siblings or restore playback/focus');

// Independent controls update only their own fields, including a remembered pre-mute volume.
records.clear();
savePlayerPreferences({volume:0.37, muted:true});
savePlayerPreferences({background:'moonlit-night', imageStrength:47});
savePlayerPreferences({volume:0.37, muted:false});
assert.deepEqual(readPlayerPreferences(), {volume:0.37, muted:false, background:'moonlit-night', imageStrength:47});
assert.deepEqual(JSON.parse(records.get(key)), readPlayerPreferences(), 'values survive JSON storage');
savePlayerPreferences({volume:0, background:'', imageStrength:15});
assert.deepEqual(readPlayerPreferences(), {volume:0, muted:false, background:'', imageStrength:15}, 'zero volume and No background are real preferences');
savePlayerPreferences({volume:1, imageStrength:65});
assert.equal(readPlayerPreferences().volume, 1);
assert.equal(readPlayerPreferences().imageStrength, 65);

// Storage access can be denied by the browser, or writes can hit its quota.
Object.defineProperty(globalThis, 'localStorage', { configurable:true, get() { throw new Error('Storage denied'); } });
assert.deepEqual(readPlayerPreferences(), {});
assert.doesNotThrow(() => savePlayerPreferences({volume:0.2}));
Object.defineProperty(globalThis, 'localStorage', { configurable:true, value: {
  getItem: name => records.get(name),
  setItem() { throw new Error('Quota exceeded'); },
} });
assert.doesNotThrow(() => savePlayerPreferences({imageStrength:30}));
assert.equal(readPlayerPreferences().imageStrength, 65, 'failed writes preserve the previous saved values');

console.log(JSON.stringify({passed:true, malformedDataSafe:true, independentUpdates:true,
  mutedVolumePreserved:true, zeroAndNoBackgroundPreserved:true, storageFailureSafe:true}, null, 2));
