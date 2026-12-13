const test = require('node:test');
const assert = require('node:assert/strict');
const { drive, pid } = require('../web/models.js');
const end = data => data.points.at(-1);
const near = (a, b, tol = 1e-10) => assert.ok(Math.abs(a - b) < tol, a + ' vs ' + b);
test('straight, reverse and stop', () => {
  for (const v of [-1, 0, 1]) {
    const p = end(drive(v, v, .3, 2));
    near(p.x, v * 2); near(p.y, 0); near(p.yaw, 0);
  }
});
test('rotation around midpoint', () => {
  const p = end(drive(-.2, .2, .4, 2));
  near(p.yaw, 2); near(p.x, 0); near(p.y, 0);
});
test('constant-radius trajectories match independent circle equations', () => {
  for (const left of [-.6, .1, .7]) for (const right of [-.8, 0, .5]) {
    const result = drive(left, right, .35, 5);
    const r = result.v / result.omega;
    for (const p of result.points) {
      near(p.x, r * Math.sin(p.yaw)); near(p.y, r * (1 - Math.cos(p.yaw)));
    }
  }
});
test('quarter turn', () => {
  const p = end(drive(0, 2, 2, Math.PI / 2));
  near(p.x, 1); near(p.y, 1);
  const mirror = end(drive(2, 0, 2, Math.PI / 2));
  near(mirror.x, p.x); near(mirror.y, -p.y); near(mirror.yaw, -p.yaw);
});
test('near-straight case retains lateral motion', () => {
  const p = end(drive(1, 1+1e-11, .5, 1));
  near(p.y, 1e-11, 1e-16);
});
test('invalid speeds and dimensions', () => {
  for (const args of [[0, 1, 0, 2], [NaN, 1, .4, 1], [2, 3, .5, 1], [1, 1, 1, -1]])
    assert.throws(() => drive(...args), RangeError);
});
test('no feedback leaves mass stationary', () => {
  const p = pid(0,0,0);
  near(p.iae, 8); near(p.overshoot, 0); near(p.error, 1);
});
test('first update and actuator saturation', () => {
  const p = pid(40, 12, 0);
  near(p.points[1].x, .0006); assert.ok(p.saturated > 0);
  assert.ok(p.points.slice(1).every(s => Math.abs(s.force) <= 6));
});
test('integral-only step accumulates', () => {
  const p = pid(0, 1, 0);
  near(p.points[1].force,.01); near(p.points[2].force,.01999999);
});
test('damping reduces overshoot at the chosen gains', () => {
  assert.ok(pid(12, 0, 5).overshoot < pid(12, 0, 0).overshoot);
});
test('halving step size for the baseline', () => {
  const a = pid(12, 1, 5), b = pid(12, 1, 5, .005);
  near(a.error, b.error, .002); near(a.iae, b.iae, .02);
  assert.equal(a.points.length, 801);
});
test('bad gains and time step', () => {
  for (const args of [[1, 1, Infinity], [1, -1, 0], [1, 1, 1, 0], [1, 1, 1, .013]])
    assert.throws(() => pid(...args), RangeError);
});
