'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const {solve,forward} = require('../web/arm/kinematics.js');
const near=(a,b)=>assert.ok(Math.abs(a-b)<1e-9, a+' vs '+b);
test('known right angle',()=>{
  const pose=solve(.3,.2,.3,.2);
  near(pose.q1,0); near(pose.q2,Math.PI/2); near(pose.det,.06);
});
test('the two elbows are distinct and hit the same target',()=>{
  const a=solve(.32,.22,.36,.22,1), b=solve(.32,.22,.36,.22,-1);
  near(a.q2,-b.q2); near(a.error,0); near(b.error,0);
  assert.ok(Math.abs(a.elbow.y-b.elbow.y)>.1);
});
test('outer edge and inner edge are singular',()=>{
  for(const x of [.54,.1]) {
    const p=solve(.32,.22,x,0);
    assert.equal(p.singular,true); near(p.det,0); near(p.error,0);
  }
});
test('longer second link folds past the origin',()=>{
  const p=solve(.2,.3,0,-.1);
  near(p.elbow.y,.2); near(p.tip.y,-.1); near(p.error,0);
});
test('exact center with equal links selects a canonical solution',()=>{
  const p=solve(.2,.2,0,0);
  assert.equal(p.freeBase,true); near(p.q1,0); near(p.error,0);
});
test('targets outside and inside the annulus are rejected',()=>{
  assert.equal(solve(.32,.22,0,.09).reason,'inside');
  assert.equal(solve(.32,.22,-.55,0).reason,'outside');
});
test('bad lengths, coordinates, signs and angles',()=>{
  for(const args of [[0,1,0,0],[1,-1,0,0],[1,1,Infinity,0],[1,1,0,0,0]])
    assert.throws(()=>solve(...args),RangeError);
  assert.throws(()=>forward(.2,.2,NaN,1),TypeError);
});
test('both inverse branches across a 61 by 61 grid',()=>{
  let peak=0, hits=0, misses=0;
  for (let ix=-30; ix<=30; ix++) for (let iy=-30; iy<=30; iy++) {
    const x=ix/50, y=iy/50;
    for(const sign of [-1,1]) {
      const p=solve(.32,.22,x,y,sign);
      const d2=ix*ix+iy*iy;
      assert.equal(p.reachable,d2>=25 && d2<=729);
      if (p.reachable) { peak=Math.max(peak,p.error); hits++; }
      else misses++;
    }
  }
  console.log({peak,hits,misses});
  assert.ok(peak<1e-10);
});
