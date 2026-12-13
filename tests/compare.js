const { execFileSync } = require('node:child_process');
const assert = require('node:assert/strict');
const { drive } = require('../web/models.js');
const output = execFileSync(process.argv[2], { encoding: 'utf8' });
const rows = output.trim().split('\n').slice(1);
const {points} = drive(.3,.6,.4,4);
assert.equal(rows.length, 101);
let peak = 0;
rows.forEach((row,i) => {
  const {t,x,y,yaw} = points[i*2];
  const [tc,xc,yc,ac] = row.split(',').map(Number);
  assert.ok(Math.abs(t-tc) < 1e-10);
  assert.ok(Math.abs(yaw-ac) < 1e-8);
  peak = Math.max(peak, Math.hypot(x-xc, y-yc));
});
assert.ok(peak < 1e-8);
console.log('101 C++ vs JS samples, peak position discrepancy (m)', peak);
