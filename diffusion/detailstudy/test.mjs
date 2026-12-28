import assert from 'node:assert/strict'
import test from 'node:test'
import {plane,W,H,center,mode} from './draw.mjs'

function check(surface,covered,shade=5,tag=1) {
  for (let j=0; j<H; j++) for (let i=0; i<W; i++) {
    const inside=covered((i-.5)/2,(j-.5)/2)
    assert.equal(surface.pixels[j*W+i],inside?shade:0)
    assert.equal(surface.seg[j*W+i],inside?tag:0)
  }
}

test('Quarter-offset point and clipped inclusive rectangle',()=>{
  const s=plane(), g=s.brush(1,4,7)
  g.d(5,3.5,4.5); g.r(5,-6,-8,-3,-6)
  check(s,(x,y)=>(x>=7 && x<8 && y>=11 && y<12) || (x<1.5 && y<1.5))
})

test('Ellipse encodes the analytic curve at every high sample',()=>{
  const s=plane()
  s.brush(1).e(5,41.5,20,8.25,3.5)
  check(s,(x,y)=>((x-41.5)/8.25)**2 + ((y-20)/3.5)**2 <= 1)
})

test('Odd and even strokes preserve the original square nib offset',()=>{
  const s=plane(), g=s.brush(1)
  g.l(5,1,2,3,20,3)
  g.l(5,2,4,7,4,19)
  check(s,(x,y)=>(x>=1.5 && x<20.5 && y>=2.5 && y<3.5) ||
    (x>=3.5 && x<5.5 && y>=6.5 && y<20.5))
})

test('Diagonal strokes and polygon winding agree after reversal',()=>{
  const a=plane(), b=plane()
  const g=a.brush(1), h=b.brush(1)
  g.stroke(6,2,4,5,12,16,23,20)
  h.stroke(6,2,23,20,12,16,4,5)
  g.fill(5,25,12,39,19,30,26,28,18)
  h.fill(5,28,18,30,26,39,19,25,12)
  assert.deepEqual(a.pixels,b.pixels)
  assert.deepEqual(a.seg,b.seg)
  assert.equal(a.pixels[35*W+64],5)
})

test('Water sampling takes the local mode from the high sky',()=>{
  const s=plane(), g=s.brush(0)
  g.d(6,2,4); g.d(3,2.5,4.5)
  assert.equal(s.img[4*96+2],6)
  for (let key=0; key<256; key++) {
    const values=[key&3,(key>>2)&3,(key>>4)&3,(key>>6)&3]
    const counts=values.map(v=>values.filter(x=>x===v).length)
    assert.equal(mode(...values),values[counts.indexOf(Math.max(...counts))])
  }
})

test('Reflection keeps canonical anchors centered between high samples',()=>{
  const s=plane(), g=s.brush(2,5,7)
  g.d(6,1,4); g.mark('tip',1,4)
  const copy=Buffer.from(s.pixels)
  s.reflect()
  assert.deepEqual(s.anchors.tip.map(center),[W-1-center(6),center(11)])
  check(s,(x,y)=>Math.abs(x-89)<.5 && Math.abs(y-11)<.5,6,2)
  s.reflect()
  assert.deepEqual(s.pixels,copy)
  assert.deepEqual(s.anchors.tip,[6,11])
})
