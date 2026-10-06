import assert from 'node:assert/strict';
import fs from 'node:fs';
import { heightScoreView } from './score-view.mjs';
import { preparePartBounds } from './score-layout.mjs';
import { ScoreTiles } from './score-tiles.mjs';

const players = fs.readdirSync(new URL('./pieces/', import.meta.url)).filter(name =>
  fs.readFileSync(new URL(`./pieces/${name}/index.html`, import.meta.url), 'utf8').includes('data-score-fit="height"'));
assert.ok(players.length > 0, 'at least one height-driven player is checked');
for (const player of players) {
  const data = JSON.parse(fs.readFileSync(new URL(`./pieces/${player}/assets/score.json`, import.meta.url)));
  const source = data.layout, original = JSON.stringify(data);
  const bounds = preparePartBounds(source, data.piece.parts.length);
  for (const [width, height] of [[1414, 622], [1894, 802], [2534, 1162], [3814, 1882], [994, 802], [690, 1400]]) {
    const view = heightScoreView(source, width, height);
    const layout = { ...source, W: view.width, RIGHT: view.right, NOW: view.now, CW: view.right - source.LEFT };
    assert.ok(Math.abs(width / view.width - height / view.height) < 1e-10, 'equal scaling on both axes');
    assert.ok((bounds[0][0] - view.top) * view.scale >= 0, 'first instrument remains visible');
    assert.ok((bounds.at(-1)[1] - view.top) * view.scale <= height, 'last instrument remains visible');
    assert.ok(layout.NOW > layout.LEFT && layout.NOW < layout.RIGHT, 'playhead stays inside the score');
    // Distant and backwards seeks still request the tile containing every visible
    // score coordinate, including the exact attack point at the playhead.
    const tiles = new ScoreTiles(data.tiles, layout, () => {});
    for (const time of [0, 83.3, 180, 332, 42]) {
      const scroll = layout.PAD + layout.SPEED * (time - layout.LEAD) - (layout.NOW - layout.LEFT);
      for (const x of [0, layout.NOW - layout.LEFT, layout.CW - 1]) {
        const tile = Math.floor((scroll + x) / layout.TW);
        if (tile >= 0 && tile < data.tiles.length)
          assert.ok(tile >= tiles.first(time) && tile <= tiles.last(time), 'visible notation has a requested tile');
      }
    }
  }
  assert.equal(JSON.stringify(data), original, 'source layout and musical data are unchanged');
  console.log(`${player}: proportional scaling, all rows, playhead, and seek coverage passed.`);
}
