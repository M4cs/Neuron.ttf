import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P} from '../designstudy/ink.mjs'
import {character} from '../designstudy/figures.mjs'
import {wings,held} from '../designstudy/gear.mjs'
import {legacy} from './motion.mjs'
import {back,door,keyboard,wheel} from './instruments.mjs'
import {portrait} from './portraits.mjs'

function tail(g,b) {
  const {l,p,stroke,oval,e,d,fill}=g
  const [dark,base,lit,hi]=b.ink, h=b.tailLift
  if (b.actor==='rabbit') {
    oval(dark,8,0,5.3,4.6);e(F,8,-1,4,3.7);e(I,9,-3,2.7,1.8); d(hi,11,-1)
    if (b.design==='snowcap') { e(F,11,0,3.4);e(I,9,2,2.3) }
  } else if (b.actor==='cat') {
    const t=b.design==='cloud'?6:b.design==='sphinx'?2:4
    const y=b.fly?5:-8-h
    stroke(dark,t,3,0,12,2,17,-1,19,y,17,y-3,14,y-3)
    l(base,Math.max(1,t-2),4,0,12,2,17,-1,19,y,17,y-3,14,y-3)
    l(b.design==='tuxedo'?F:lit,t,17,y-3,14,y-3)
    if (b.design==='tabby') for (const j of [0,4]) l(K,1,16,-1-j,20,-1-j)
  } else if (b.actor==='owl') {
    fill(dark,1,-9,11,-2,16,6,8,3,7,6,1,1)
    l(lit,1,6,-4,13,4); l(base,2,5,-6,10,1)
  } else if (b.actor==='fox') {
    fill(dark,3,-3,10,0,19,-1-h,23,-5-h,23,3-h,15,8,5,5)
    p(base,5,1,13,0,20,-h,17,4,12,6,7,4);p(F,15,0,23,-3-h,22,2-h,18,5)
    l(lit,1,6,1,10,2,15,1)
  }
}
function legs(g,b) {
  const {l,stroke,oval,d,r,mark}=g, [dark,base,lit,hi]=b.ink
  for (const near of [false,true]) {
    const x=near?3:-3
    const [u,v,j,k]=b.car?(near?[-6,2,-9,8]:[-10,0,-16,7]):
      b.fly?(near?[7,5,12,8]:[-4,4,1,10]):
      b.music?(near?[5,6,8,11]:[-5,5,-7,11]):
      near?[-4,2,-6,10+b.bounce]:[-9,1,-12,9+b.bounce]
    const owl=b.actor==='owl', robot=b.actor==='robot'
    stroke(near?base:dark,owl?3:4,x,-2,u,v)
    stroke(owl?O:robot?S:dark,owl?2:3,u,v,j,k)
    if (owl) {
      l(Y,1,j-3,k+1,j,k-1,j+1,k+1);d(F,j-1,k)
    } else {
      const dir=b.fly?1:-1, long=b.actor==='rabbit'?4.2:3.3
      oval(near?base:dark,j+dir,k,long,2)
      l(near?lit:base,1,j+3*dir,k-1,j,k-1)
      d(hi,j+dir*3,k)
      if(robot) {r(S,j-4,k+1,j+2,k+2);oval(dark,u,v,2.3)}
    }
    mark(near?'nearFoot':'farFoot',j,k)
  }
}
function torso(g,b) {
  const {fill,p,l,r,stroke,oval,e,d,mark}=g
  const [dark,base,lit,hi]=b.ink, [deep,cloth,rim]=b.cloth
  const owl=b.actor==='owl', robot=b.actor==='robot', rabbit=b.actor==='rabbit'
  const x=b.lean, width=owl?9:rabbit?(b.design==='velvet'?7:5):b.actor==='toad'?8:6
  stroke(dark,4,b.hx,-16,x,-11,0,-2)
  if (b.outfit==='shoulder cape') {
    fill(deep,x,-13,9,-12,17,-3,14,-2,15,1,9,0,3,-2)
    l(rim,2,x+2,-12,6,-10,13,-4)
  }
  if (owl) {
    oval(dark,0,-5,width,9)
    e(base,-2,-6,width-2,7.5)
    e(F,-3,-5,5.2,6)
    for(let j=0;j<2;j++) for(let i=0;i<3;i++) {
      const ax=-6+i*3, ay=-8+4*j
      l(Y,1,ax,ay,ax+1,ay+1,ax+2,ay)
    }
    fill(dark,5,-12,10,-9,12,0,9,-1,9,3,4,-1,3,-8)
    l(lit,1,7,-9,10,-3);l(base,2,6,-8,8,-2)
  } else {
    fill(dark,x-width+1,-12,x+width-1,-13,width,-6,width-1,2,-width+1,2,x-width,-6)
    p(base,x-width+1,-10,x+width-2,-11,width-1,-6,width-3,1,1,1,-width+2,0,x-width+1,-6)
    if (!robot) e(b.actor==='toad'?hi:F,x-1,-6,width-2,5.5)
    if (b.outfit==='striped jersey') {
      p(cloth,x-width+1,-11,x+width-1,-11,width-1,0,-width+1,0)
      for(let n=0;n<3;n++)l(rim,1,x-width+2,-9+3*n,x+width-1,-9+3*n)
    } else if (b.outfit==='silk sash') {
      l(deep,4,x+3,-11,-4,-2);l(cloth,2,x+3,-11,-4,-2);d(b.trim,-1,-6)
    } else {
      p(deep,x+2,-12,x+width,-10,width-1,1,0,1)
      l(cloth,2,x+4,-10,1,-1)
      l(rim,1,x+2,-10,0,-4)
      r(b.trim,x-4,-8,x-3,-7)
    }
    if(robot) { oval(S,x,-7,2.8); e(b.eye,x,-7,1.5); d(F,x-1,-8) }
    if(rabbit) { e(hi,3,-6,1.7);d(F,3,-7) }
  }
  const tip=b.fly?21:15+b.posture, k=b.car?-14:-11+b.bounce
  fill(b.scarf,x,-13,7,-13,tip,k-2,tip-2,k,tip,k+2,7,k+1)
  l(b.trim,1,4,-12,tip-4,k)
  l(K,5,x-5,-12,x+5,-12);l(b.scarf,3,x-5,-12,x+4,-12)
  l(b.trim,1,x-4,-13,x+3,-13)
  mark('hip',0,0); mark('neck',x,-12)
}
function arm(g,b,side) {
  const {l,stroke,oval,e,d}=g
  const [shadow,base,lit]=b.ink,[deep,cloth,rim]=b.cloth
  const [x,y]=b.hands[side], a=side?b.lean+4:b.lean-4
  const elbow=b.car?(side?[-5,-6]:[-14,-8]):side?[a+1,-6]:[a-4,-7]
  const [u,v]=elbow
  const tone=side?base:shadow, fabric=side?cloth:deep
  stroke(b.actor==='robot'?S:fabric,4,a,-10,u,v)
  l(side?rim:cloth,1,a-1,-11,u-1,v-1)
  stroke(tone,3,u,v,x,y);l(side?lit:base,1,u,v-1,x+1,y-1)
  if (b.actor==='robot') {oval(S,u,v,2.2);d(lit,u-1,v-1)}
  if (b.actor==='owl') {l(shadow,1,a-1,-8,u-2,v);l(lit,1,a,-8,u,v)}
}
function hand(g,b,side) {
  const {l,r,d,oval,e,mark}=g, [dark,base,lit,hi]=b.ink
  const [x,y]=b.hands[side]
  const bird=b.actor==='owl', robot=b.actor==='robot'
  oval(bird?O:base,x,y,2.15,b.keys?1.45:1.95)
  if (robot) {
    l(S,2,x-1,y,x-1,y-1,x+1,y-1,x+1,y)
    l(lit,1,x-1,y,x-1,y-1,x+1,y-1)
  } else if (bird) {
    l(Y,1,x-2,y,x-1,y-1,x+1,y-1,x+1,y+1)
    d(K,x,y+1)
  } else {
    e(lit,x-1,y-.5,1.6,1.2); d(hi,x-1,y-1); d(dark,x+1,y+1)
  }
  if (b.keys) { d(F,x-1,y+1);d(K,x,y+1);d(lit,x+1,y+1) }
  mark(side?'nearGrip':'farGrip',x,y)
}
export function figure(surface,b,watch) {
  const actor=surface.brush(1,b.cx,b.cy), gear=surface.brush(2,b.cx,b.cy)
  if (!b.car && !b.keys && legacy(b.actor)) {
    character(surface,b)
  } else {
    if (b.fly) wings(surface,b,0)
    if (b.car || b.keys) back(gear,b)
    if (!b.car) tail(actor,b)
    legs(actor,b); if (!b.keys) arm(actor,b,0); torso(actor,b)
    if (b.fly) wings(surface,b,1)
    if (b.car) wheel(gear,b)
    else if (b.keys) keyboard(gear,b)
    else held(surface,b)
    if (b.car || b.keys) watch?.('gear',surface,b)
    if (b.keys) {
      const [x,y]=b.hands[0]
      // The rear wrist comes over the instrument before the near arm.
      actor.stroke(b.cloth[0],3,-6,-11,-13,-10)
      actor.stroke(b.ink[1],3,-13,-10,x+3,-9,x,y)
      actor.l(b.ink[2],1,-14,-11,x+3,-10,x-1,y)
    }
    arm(actor,b,1)
    portrait(surface,b)
    hand(actor,b,0); hand(actor,b,1)
    if (b.car) { watch?.('beforeDoor',surface,b); door(gear,b) }
  }
  if (b.book) gear.mark('pageCorner',b.hands[0][0]+1,b.hands[0][1]-7)
}
