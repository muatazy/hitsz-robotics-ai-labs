'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const { scene, features, predict } = require('../web/vision/camera.js');
const { model, results, examples } = require('../web/vision/model.js');
const { group } = require('../vision/fixtures.js');

test('valid grayscale buffer and deterministic replay', () => {
  const x = scene(9, false);
  assert.equal(x.length, 96*96);
  assert.deepEqual(x,scene(9,false));
  assert.notDeepEqual(x,scene(10,false));
});
test('bad frames and invalid controls rejected', () => {
  assert.throws(()=>features(new Uint8Array(2)),TypeError);
  for (const args of [[-1,true],[2,1],[2,false,NaN],[3,false,1,40],[1,false,1,0,1.1]])
    assert.throws(()=>scene(...args),RangeError);
});
test('sampling a constant image returns its value twice', () => {
  assert.deepEqual(features(new Uint8Array(96*96).fill(72)),[72,72]);
});
test('changing only the bore leaves the sampled rim unchanged', () => {
  const [x,a] = features(scene(2026,false));
  const [y,b] = features(scene(2026,true));
  assert.equal(a,b); assert.ok(x<y);
});
test('known dim blank exposes the fixed threshold', () => {
  const p = predict(scene(2026,true,.32),model);
  assert.equal(p.fixed,false); assert.equal(p.learned,true);
});
test('recorded failure is an actual wrong classification', () => {
  assert.ok(examples.length);
  for (const row of examples)
    assert.notEqual(predict(scene(row.seed,row.solid,...row.args),model).learned,row.solid);
  const first = examples[0];
  assert.equal(first.seed, 140001);
  const [light, , glare] = first.args;
  assert.equal(predict(scene(first.seed,first.solid,light,0,glare),model).learned, first.solid);
});
for (const [name,base] of [['test',130000],['stress',140000]]) {
  test('browser matches the Python confusion counts on '+name, () => {
    const counts = Object.fromEntries(['fixed','ratio','learned'].map(k=>[k,{tp:0,tn:0,fp:0,fn:0}]));
    for (const row of group(base,200,name==='stress')) {
      const p = predict(scene(row.seed,row.solid,...row.args),model);
      for (const key of Object.keys(counts)) {
        const bucket = row.solid ? (p[key] ? 'tp':'fn') : (p[key] ? 'fp':'tn');
        counts[key][bucket]++;
      }
    }
    for (const [key,m] of Object.entries(counts)) {
      for (const stat of Object.keys(m)) assert.equal(m[stat],results[name][key][stat]);
    }
  });
}
