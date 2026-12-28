import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P} from '../designstudy/ink.mjs'
import {face} from '../designstudy/faces.mjs'
import {legacy} from './motion.mjs'

// Eyes look toward the gear. The eye marks stay on rendered iris pixels.
function eye(g,b,x,y,rad,slit=false) {
  const {e,d,r,l,mark}=g
  e(K,x,y,rad+1,rad+1.3)
  e(b.eye,x-.4,y,rad,rad+.2)
  if (slit) r(K,x-1,y-2,x,y+2)
  else e(K,x-.65,y,Math.max(1.1,rad*.6),rad*.74)
  d(F,x-1,y-1); d(F,x,y-2)
  mark('eye',x-1,y)
}
function rabbit(g,b) {
  const {l,p,r,d,e,fill,oval}=g
  const [dark,base,lit,hi]=b.ink
  const lop=b.design==='lop', hare=b.design==='harespring', cap=b.design==='snowcap'
  const ivory=cap?I:F
  // Back ear, front ear and their roots have distinct contours.
  if (lop) {
    fill(dark,-6,-2,-7,-9,-5,-12,-2,-11,1,-5,-1,0)
    l(P,2,-5,-5,-5,-9,-4,-10)
  } else if (hare) {
    fill(dark,-5,-5,-5,-13,-2,-17,0,-17,0,-11,-1,-6)
    l(P,1,-4,-8,-3,-14,-2,-15)
  } else {
    oval(dark,-3,-10,3.2,6.5); e(P,-3,-11,1.6,4.2)
    if(cap) r(F,-5,-13,-2,-11)
  }
  if (hare) {
    fill(base,0,-5,4,-14,11,-17,12,-15,7,-8,4,-4)
    p(P,2,-6,5,-13,10,-15,6,-9,4,-6)
    l(hi,1,2,-10,6,-14,9,-15)
    l(K,2,9,-16,11,-17,11,-15)
  } else if (!lop) {
    oval(base,4,-10,3.9,7.6)
    e(P,4,-11,2.1,5.2);l(hi,1,1,-12,2,-15,4,-16)
    if (cap) {l(F,2,2,-15,4,-17,6,-15); d(I,5,-16)}
  }
  const wide=lop?10:9
  oval(dark,-1,0,wide,7.9)
  e(base,-2,-1,wide-1,7)
  e(lit,-4,-3,5.4,3.3)
  p(hi,-8,-4,-6,-6,-2,-6,-4,-4)
  if (lop) {
    fill(dark,3,-5,7,-8,11,-6,13,2,12,7,9,9,6,7,7,0)
    p(base,5,-5,8,-6,10,-5,12,4,10,7,8,5,8,-1)
    l(lit,2,6,-5,9,-4,10,1,10,4)
  }
  if (cap) {
    p(ivory,-9,-3,-6,-6,-4,-6,-4,-4,-6,-1,-8,1)
    p(ivory,0,-5,3,-7,2,-4,6,-5,4,-2,1,-1)
    e(ivory,4,3,4.2,3.8)
  }
  // Divided muzzle, whiskers and an exposed incisor.
  fill(ivory,-11,2,-8,0,-3,1,1,4,5,3,2,7,-5,7,-9,5)
  p(Y,-7,5,-3,4,0,6,-5,6)
  r(F,-9,5,-7,7);r(K,-9,8,-7,8);d(B,-8,6)
  r(K,-11,1,-9,2);d(P,-10,1)
  l(B,1,-9,3,-7,4,-5,3)
  l(ivory,1,-7,4,-12,5);l(ivory,1,-7,3,-13,3)
  if (hare) l(dark,1,-5,-4,-1,-5,1,-4)
  eye(g,b,-3,b.book?0:-1,lop?2.6:2.25)
  e(P,1,2,1.9,1.0)
  if (lop) d(hi,10,4)
}
function cat(g,b) {
  const {l,r,p,e,d,fill,oval}=g
  const [dark,base,lit,hi]=b.ink
  const cloud=b.design==='cloud', tux=b.design==='tuxedo', sphinx=b.design==='sphinx'
  const h=sphinx?-14:cloud?-10:-12
  fill(dark,-8,-2,-10,h+1,-3,-7,2,-5,8,h,9,-1,10,3,5,7,0,8,-7,6,-10,2)
  p(P,-8,-4,-9,h+3,-4,-6)
  p(base,-8,-3,-4,-7,3,-6,8,h+2,7,-1,8,4,2,6,-6,5,-9,2)
  p(P,3,-5,7,h+3,7,-3)
  l(lit,1,-7,-4,-4,-6,1,-6)
  if (sphinx) {
    fill(base,-8,-2,-12,-12,-8,-11,-4,-5)
    p(P,-8,-4,-10,-10,-6,-7)
    fill(base,1,-5,9,h,10,h+3,9,-3,6,0)
    p(P,3,-5,8,h+3,8,-5,6,-3)
    l(dark,1,-6,-4,-2,-5,1,-4);l(dark,1,-4,-3,0,-3)
  } else if (cloud) {
    fill(base,4,-5,10,-6,8,-2,12,2,8,3,10,6,4,6,0,9,-5,6)
    p(lit,5,0,10,2,6,3,8,5,2,5)
    p(F,-7,3,-1,1,4,3,7,5,1,8,-5,6)
    e(hi,-3,-5,3,1.8)
  } else if (tux) {
    p(K,-8,-4,-4,-6,3,-5,5,0,2,4,-8,2)
    p(F,-8,0,-6,-5,-5,-2,-3,2,4,4,3,7,-4,7,-9,3)
    l(lit,1,2,-4,5,-2,6,1)
  } else {
    for (const x of [-5,-2,1]) l(dark,2,x,-6,x+1,-4)
    p(dark,4,-2,8,-3,5,0,2,0);p(dark,5,2,9,1,6,4,3,3)
    p(lit,-8,-2,-5,-4,-3,-2,-7,1)
  }
  e(F,-6,3,3.5,2.4); e(tux?F:hi,-2,4,3.5,2.0)
  r(K,-10,1,-8,2);d(P,-9,1)
  l(B,1,-8,3,-6,4,-4,3)
  l(I,1,-5,3,-12,4);l(F,1,-4,4,-10,6)
  l(I,1,0,3,7,2);l(F,1,1,4,8,5)
  eye(g,b,-3,b.book?0:-1,sphinx?2.7:2.25,true)
  if (tux) {l(R,2,-4,7,-1,8,2,6);d(Y,-1,7)}
}
function owl(g,b) {
  const {fill,oval,p,l,e,r,d}=g
  const [dark,base,lit,hi]=b.ink
  const barn=b.design==='barn', horn=b.design==='screech', eagle=b.design==='eagle'
  if (horn || eagle) {
    const top=eagle?-13:-11
    fill(dark,-8,0,-10,top,-4,-8,2,-7,11,top+1,9,1)
    p(base,-7,-4,-8,top+3,-2,-6,6,-6,9,top+4,6,-1)
    l(lit,1,-6,-6,-8,top+2)
  }
  oval(dark,0,0,barn?10:11,barn?10:8.8)
  e(base,-1,-1,9.7,7.8)
  if (barn) {
    fill(F,-11,0,-10,-5,-7,-7,-4,-7,-2,-5,1,-7,6,-6,8,-2,5,4,-2,8,-7,5)
    p(Y,-8,-5,-5,-4,-2,-2,1,-5,6,-4,-2,4)
    e(K,-7,-1,2.2,3.2);d(F,-8,-2)
  } else {
    e(horn?lit:Y,-7,-1,3.6,4.1)
    e(K,-7,-1,2.6,3.4);e(b.eye,-8,-1,1.3,2);d(F,-8,-2)
    if (eagle) p(F,-8,-6,-3,-3,3,-6,8,-5,2,-3,-3,0)
  }
  const ring=barn?F:horn?lit:hi
  oval(ring,1,0,barn?5.2:5.5,barn?6.2:5.6)
  eye(g,b,0,-1,barn?3.0:3.4)
  fill(O,-7,1,-3,1,-4,5,-6,6)
  p(Y,-6,2,-4,2,-5,4)
  if (horn || eagle) {
    l(K,2,-9,-5,-5,-4,-3,-3,3,-6,8,-6)
    l(hi,1,-8,-6,-4,-5,-3,-4,4,-7)
  } else {
    d(hi,-4,-6);d(hi,-2,-7);d(hi,1,-6)
  }
  if (!barn) {
    for (const x of [0,4,7]) l(lit,1,x,5,x+1,6,x+2,5)
    d(hi,7,3)
  }
}
export function portrait(surface,b) {
  if (legacy(b.actor)) return face(surface,b)
  const g=surface.brush(1,b.cx+b.hx,b.cy+b.hy)
  const painter={rabbit,cat,owl}[b.actor]
  painter(g,b)
}
