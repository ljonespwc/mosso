import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { createHash } from "node:crypto";
import { energyAt, validEnergy } from "./dynamics.mjs";

const asset = name => process.argv[2] ? path.join(process.argv[2], name) : new URL(`./assets/${name}`, import.meta.url);
const energy = JSON.parse(fs.readFileSync(asset("energy.json")));
assert(validEnergy(energy));
assert.equal(energy.audioSha256, createHash("sha256")
  .update(fs.readFileSync(asset("performance.m4a"))).digest("hex"));
for (const invalid of [null, {}, { step: 0, values: [0, 1] },
  { step: Infinity, values: [0, 1] }, { step: 1, values: [0, NaN] },
  { step: 1, values: [0, 2] }, { step: 1, values: "01" }])
  assert(!validEnergy(invalid));
assert.equal(energyAt(null, 12), 0);
for (const time of [-1, Infinity, NaN, energy.step * energy.values.length])
  assert.equal(energyAt(energy, time), 0);
assert.equal(energyAt(energy, 0), 0);
assert.equal(energyAt({ step: .1, values: [0, .6, 1] }, .05), .3);
const first = energyAt(energy, 20);
for (const time of [0, 45.6, 7, 38, 3]) energyAt(energy, time);
assert.equal(energyAt(energy, 20), first, "seeking has no historical state");
console.log(JSON.stringify({ passed: true, recordingHashMatches: true,
  invalidDataRejected: true, missingDataSilent: true, boundsSafe: true,
  interpolationCorrect: true, seekingDeterministic: true }, null, 2));
