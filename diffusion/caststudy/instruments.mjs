// The driver is painted between the seats and the doors. The keyboard
// crosses in front of the hips. All wheels, controls and keys are gear 2.
import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P,stream} from '../designstudy/ink.mjs'

export function platform(surface,b) {
  const {r,l,p,d}=surface.brush(3), {int,pick}=stream(b.seed,51)
  const y=b.floor
  if (b.car) {
    r(K,0,y-3,95,63); r(S,0,y-2,95,63)
    r(b.light==='daylight'?N:V,0,y-2,95,y-2)
    for (let k=0;k<10;k++) {
      const x=int(0,90), h=int(y-1,63)
      r(pick([N,K,N,S]),x,h,x+int(2,11),h)
    }
    for (let k=-5;k<96;k+=29) r(F,k,63,k+11,63)
    r(K,b.cx-40,y,b.cx+29,y+1)
  } else {
    r(K,0,y-1,95,63); r(B,0,y,95,y+4)
    for (let x=0;x<96;x+=12) {
      p(B,x-3,y-3,x+12,y-3,x+14,y,x-6,y)
      l(O,1,x-2,y-3,x+8,y-3)
      l(S,1,x+10,y-3,x+12,y)
      d(Y,x,y-2)
      r(S,x+3,y+5,x+7,63)
    }
    r(S,0,y+1,95,y+1)
    r(O,0,y+2,95,y+2)
    r(S,0,y+3,95,y+4)
  }
}
export function back(g,b) {
  const {l,e,p,fill,stroke,oval,r}=g
  if (b.car) {
    fill(S,-32,-3,-16,-7,9,-8,15,-13,21,-12,25,-6,29,-5,32,5,-39,5)
    p(K,-23,-5,9,-6,15,-10,19,1,-17,4)
    fill(B,4,-13,11,-16,14,-14,11,3,3,6)
    l(O,1,7,-13,11,-13,10,-6)
    oval(S,10,-16,4,2.6);l(B,1,8,-17,12,-17)
    g.mark('seat',6,-7)
    stroke(S,2,-30,-3,-24,-17,-21,-17)
    p(N,-29,-4,-24,-15,-25,-4)
    l(I,1,-30,-4,-24,-17,-22,-17)
  } else {
    stroke(S,2,-29,13,1,1); stroke(S,2,-27,1,1,13)
    l(C,1,-28,12,-13,6); l(V,1,-26,2,0,12)
    r(K,-33,12,-25,14); r(K,-3,12,5,14)
    oval(N,-13,7,1.6)
    l(K,1,-33,1,-34,8,-28,14,-17,14,-16,16,-10,17)
  }
}
export function wheel(g,b) {
  const {l,stroke,oval,e,d,mark}=g,[x,y]=b.wheel
  stroke(S,2,x,y,x-6,-3)
  stroke(S,1,x-5,y,x-4,y-4,x,y-5,x+4,y-4,x+5,y,x+3,y+4,x-3,y+4,x-5,y)
  l(I,1,x-5,y-1,x-4,y-4,x+2,y-5)
  l(K,2,x-4,y-1,x,y,x+4,y-1)
  l(K,2,x,y,x,y+4)
  oval(O,x,y,1.35); d(F,x-1,y)
  mark('wheelHub',x,y)
}
function tire(g,x,y,front) {
  const {e,l,r,d,oval,mark}=g
  oval(K,x,y,7.1,6.9)
  e(S,x,y,6.1)
  e(K,x,y+1,5.1)
  e(I,x,y,4.35)
  e(A,x,y+.4,3.45)
  for (const [dx,dy] of [[-3,0],[3,0],[0,-3],[0,3]]) l(C,1,x,y,x+dx,y+dy)
  e(S,x,y,1.7);d(Y,x-1,y-1)
  l(F,1,x-3,y-2,x-1,y-4,x+1,y-4)
  mark(front?'frontAxle':'rearAxle',x,y)
}
export function door(g,b) {
  const {p,l,r,d,fill,oval,mark}=g
  const [dark,base,light,bright]=b.bodyPaint
  const nose=b.hood==='roadster'?-44:-42
  fill(dark,nose+1,9,nose,4,nose+3,0,-30,-4,-18,-4,-11,-3,10,-4,16,-7,28,-7,32,-3,32,7,28,10,14,11,-34,11)
  p(base,nose+1,5,nose+4,0,-29,-3,-12,-2,9,-3,17,-6,28,-6,31,-3,31,5,29,7,-37,8)
  p(light,nose+5,0,-30,-3,-11,-2,11,-3,17,-6,28,-6,30,-4,16,-4,11,-1,-15,0,-30,-1,nose+5,2)
  p(dark,nose+1,6,-35,4,-17,4,10,3,31,1,31,6,7,8,-32,8)
  l(bright,1,-36,-1,-29,-3,-22,-3)
  l(S,2,nose+1,9,29,9);l(I,1,-18,9,10,9)
  l(K,1,-15,-2,-13,5,-10,7,5,7,8,4,11,-3)
  l(light,1,-12,6,4,6,7,4)
  r(K,2,0,7,1);r(I,2,0,5,0);d(F,2,0)
  r(K,nose,4,nose+5,6);r(N,nose,4,nose+3,5)
  oval(Y,nose+4,1,2.4,1.4);r(F,nose+2,0,nose+4,1)
  r(B,28,-4,32,-1);r(R,29,-3,32,-2);d(P,31,-3)
  r(S,nose-1,7,nose+7,8);r(I,nose-1,7,nose+5,7)
  r(S,26,7,34,8);r(I,29,7,34,7)
  if (b.hood==='coupe') { r(K,14,-8,30,-7);r(bright,17,-8,29,-8) }
  else { l(bright,1,-9,2,-7,2,-5,0,-4,2,-1,2);d(F,-1,2) }
  l(K,2,-28,-3,-27,-6)
  oval(base,-28,-5,2.4,1.5); l(F,1,-29,-6,-27,-6)
  tire(g,-28,10,true); tire(g,20,10,false)
  mark('door',0,4)
}
export function keyboard(g,b) {
  const {fill,l,p,d,r,mark}=g
  const [dark,base,light,bright]=b.bodyPaint
  fill(dark,-35,-6,-32,-9,7,-9,10,-6,10,1,8,3,-34,3)
  p(base,-34,-6,-32,-8,7,-8,9,-6,9,0,-34,0)
  r(K,-33,-7,7,-5)
  for(let x=-32;x<-24;x+=2)d(x%4?O:C,x,-6)
  for(let x=-3;x<=6;x+=2)d(x%3?Y:R,x,-6)
  r(N,-22,-7,-13,-6);r(C,-20,-7,-16,-7);d(F,-21,-6)
  r(K,-33,-4,7,1)
  for(let j=0;j<13;j++) {
    const x=-32+j*3
    r(F,x,-4,x+1,0)
    r(I,x,0,x+1,0)
    if ([0,1,3,4,5].includes(j%7)) {r(K,x+1,-4,x+2,-2);d(S,x+1,-4)}
  }
  l(light,1,-33,2,7,2)
  d(bright,-34,-5);d(bright,8,-4)
  mark('lowKey',-32,-2);mark('highKey',4,-2)
}
