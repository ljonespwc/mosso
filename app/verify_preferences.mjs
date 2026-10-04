import assert from 'node:assert/strict';
import { readPlayerPreferences, savePlayerPreferences, readPieceBackground, savePieceBackground } from './player-preferences.mjs';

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

// Old global backgrounds do not override piece defaults. Other settings survive.
records.set(key, JSON.stringify({volume:0.5, muted:false, background:'', imageStrength:44}));
assert.deepEqual(readPlayerPreferences(), {volume:0.5, muted:false, imageStrength:44});
assert.equal(readPieceBackground('/pieces/beethoven-symphony-5/'), undefined);
records.set(key, JSON.stringify({volume:0.5, background:'moonlit-night', imageStrength:44}));
assert.equal(readPlayerPreferences().background, undefined);
assert.equal(readPieceBackground('/pieces/vivaldi-summer/'), undefined);

// Independent controls update only their own fields, including a remembered pre-mute volume.
records.clear();
savePlayerPreferences({volume:0.37, muted:true});
savePlayerPreferences({imageStrength:47});
savePlayerPreferences({volume:0.37, muted:false});
assert.deepEqual(readPlayerPreferences(), {volume:0.37, muted:false, imageStrength:47});
assert.deepEqual(JSON.parse(records.get(key)), readPlayerPreferences(), 'values survive JSON storage');
savePlayerPreferences({volume:0, imageStrength:15});
assert.deepEqual(readPlayerPreferences(), {volume:0, muted:false, imageStrength:15}, 'zero volume is a real preference');
savePlayerPreferences({volume:1, imageStrength:65});
assert.equal(readPlayerPreferences().volume, 1);
assert.equal(readPlayerPreferences().imageStrength, 65);

// Choices, including No background, persist independently for any piece URL.
const beethoven = '/pieces/beethoven-symphony-5/';
const vivaldi = '/pieces/vivaldi-summer/';
savePieceBackground(beethoven, 'moonlit-night');
savePieceBackground(vivaldi, 'gathering-storm');
assert.equal(readPieceBackground(beethoven), 'moonlit-night');
assert.equal(readPieceBackground(vivaldi), 'gathering-storm');
assert.equal(readPieceBackground('/pieces/new-work/'), undefined, 'untouched pieces keep their defaults');
savePieceBackground(beethoven, '');
assert.equal(readPieceBackground(beethoven), '', 'No background is distinct from an unsaved choice');
assert.equal(readPieceBackground(vivaldi), 'gathering-storm', 'one piece cannot change another');
savePlayerPreferences({volume:0.25, muted:true});
assert.equal(readPieceBackground(beethoven), '', 'audio updates preserve piece choices');
assert.equal(readPieceBackground(vivaldi), 'gathering-storm');
assert.equal(readPieceBackground('/pieces/vivaldi-summer/index.html'), 'gathering-storm');
assert.equal(readPieceBackground('/pieces/vivaldi-summer'), 'gathering-storm');
savePieceBackground('/pieces/vivaldi-summer/index.html', 'blue-hour-lake');
assert.equal(readPieceBackground(vivaldi), 'blue-hour-lake', 'URL aliases update the same choice');
assert.equal(readPlayerPreferences().imageStrength, 65, 'background changes preserve image strength');
savePieceBackground(vivaldi, null);
assert.equal(readPieceBackground(vivaldi), 'blue-hour-lake', 'invalid writes preserve the previous choice');

// Storage access can be denied by the browser, or writes can hit its quota.
Object.defineProperty(globalThis, 'localStorage', { configurable:true, get() { throw new Error('Storage denied'); } });
assert.deepEqual(readPlayerPreferences(), {});
assert.equal(readPieceBackground(beethoven), undefined);
assert.doesNotThrow(() => savePlayerPreferences({volume:0.2}));
assert.doesNotThrow(() => savePieceBackground(beethoven, 'overcast'));
Object.defineProperty(globalThis, 'localStorage', { configurable:true, value: {
  getItem: name => records.get(name),
  setItem() { throw new Error('Quota exceeded'); },
} });
assert.doesNotThrow(() => savePlayerPreferences({imageStrength:30}));
assert.doesNotThrow(() => savePieceBackground(vivaldi, 'overcast'));
assert.equal(readPlayerPreferences().imageStrength, 65, 'failed writes preserve the previous saved values');
assert.equal(readPieceBackground(vivaldi), 'blue-hour-lake');

console.log(JSON.stringify({passed:true, malformedDataSafe:true, independentUpdates:true,
  mutedVolumePreserved:true, zeroAndNoBackgroundPreserved:true, storageFailureSafe:true,
  backgroundsIsolatedByPiece:true, legacyBackgroundIgnored:true, routeAliasesSharePreference:true}, null, 2));
