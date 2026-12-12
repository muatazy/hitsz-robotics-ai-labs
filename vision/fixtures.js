// Generate paired crops with disjoint seed ranges. Stdout is consumed by train.py.
'use strict';
const { random, scene, features } = require('../web/vision/camera.js');

function conditions(seed, shifted) {
  const r = random(seed ^ 0xa78b5c32);
  const light = shifted ? .24 + r() * 1.57 : .50 + r() * .95;
  const offset = (r() * 2 - 1) * (shifted ? 14 : 6);
  const glare = r() * (shifted ? .95 : .28);
  return [light, offset, glare];
}

function group(start, count, shifted = false) {
  const rows = [];
  for (let seed = start; seed < start + count; ++seed) {
    const args = conditions(seed, shifted);
    for (const solid of [false, true]) {
      const x = features(scene(seed, solid, ...args));
      rows.push({seed, solid, args, x});
    }
  }
  return rows;
}

if (require.main === module) {
  console.log(JSON.stringify({
    train: group(110000, 400), validation: group(120000, 100),
    test: group(130000, 200), stress: group(140000, 200, true)
  }));
}
module.exports = {group, conditions};
