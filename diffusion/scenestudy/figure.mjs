import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P} from '../designstudy/ink.mjs'
import {id} from './split.mjs'
import {rear,controls,bodywork} from './gear.mjs'
import {portrait} from './portraits.mjs'
const layer=(s,b,k)=>s.brush(id[k],b.cx,b.cy)
function foot(s,b,near){
 const [dark,base,lit,hi]=b.ink
 const leg=layer(s,b,'leg'),f=layer(s,b,'foot'),x=near?2:-3,[u,v]=b.feet[near]
 const knee=b.bike?(near?[-9,4]:[-15,1]):[u-1,near?3:0]
 const [k,j]=knee
 leg.stroke(near?base:dark,5,x,-2,k,j);leg.stroke(b.actor==='robot'?S:dark,4,k,j,u,v)
 leg.l(lit,1,x-1,-2,k-2,j-1,u-2,v-1)
 if(b.actor==='robot'){leg.oval(N,k,j,2.8);leg.e(I,k,j,1.6);leg.d(K,k,j)}
 else if(b.actor==='toad')leg.oval(base,k,j,3.6,2.7)
 f.oval(dark,u-1,v,b.actor==='fox'?4:3.4,2.2)
 f.l(near?lit:base,1,u-4,v,u-2,v-1,u+1,v-1)
 f.d(b.rim,u-3,v-1)
 if(b.actor==='toad')for(let k=0;k<3;k++)f.e(lit,u-4-k,v+k,1)
 f.mark(near?'nearFoot':'farFoot',u,v)
}
function body(s,b){
 const [dark,base,lit,hi]=b.ink,[under,coat,edge]=b.coat
 const g=layer(s,b,'torso'),f=layer(s,b,'coat'),a=layer(s,b,'scarf'),x=b.lean
 const u=b.actor==='toad'?9:7
 g.stroke(dark,5,b.hx,-15,x,-11,0,0)
 g.fill(base,x-u,-11,x+3,-14,x+u,-9,u,0,u-2,2,-u+1,3,x-u,-2)
 g.e(b.actor==='toad'?hi:F,x-2,-6,u-3,6)
 f.fill(under,x+1,-13,x+u,-12,u+1,-4,u+1,2,-u+2,2,x+2,-3)
 f.p(coat,x+3,-12,x+u-1,-11,u,-4,u-1,0,-2,0,x+3,-4)
 f.l(edge,1,x+4,-12,x+u,-10,u,-3,u,0)
 f.l(b.glint,1,0,1,u-2,1,u,-1)
 if(b.outfit==='hoodie')f.oval(coat,x+7,-12,5,3)
 if(b.outfit==='padded vest')for(let j=0;j<3;j++)f.l(edge,1,x+3,-9+3*j,u-1,-7+3*j)
 if(b.actor==='robot'){g.oval(S,x-2,-7,3);g.e(b.eyeColor,x-2,-7,1.9);g.d(I,x-3,-8)}
 g.mark('hip',0,0);g.mark('neck',x,-12)
 const t=b.bike?24:b.car?21:14
 a.fill(b.scarf,x,-13,8,-14,t-7,-15+b.pitch,t,-14+b.pitch,t-4,-12+b.pitch,t,-10+b.pitch,t-10,-11+b.pitch,8,-10,x,-10)
 a.l(b.rim,1,x,-13,9,-13,t-8,-14+b.pitch)
 a.stroke(b.scarf,3,x-7,-13,x+5,-12);a.l(F,1,x-6,-14,x+3,-13)
}
function arm(s,b,i){
 const g=layer(s,b,'arm'),[dark,base,lit]=b.ink
 const x=b.lean+(i?4:-4),[u,v]=b.hands[i]
 const a=b.bike?(i?x-2:x-7):(i?x-3:x-5),y=b.bike?-8:-5+b.bounce
 g.stroke(b.coat[i?1:0],4,x,-10,a,y)
 g.l(i?b.glint:b.coat[1],1,x-1,-11,a-1,y-1)
 g.stroke(i?base:dark,3,a,y,u,v)
 g.l(i?lit:base,1,a-1,y-1,u,v-1)
 if(b.actor==='robot'){g.oval(S,a,y,2.7);g.e(lit,a-1,y,1.6);g.d(I,a-1,y-1)}
 g.mark(i?'nearElbow':'farElbow',a,y)
}
function hand(s,b,i){
 const h=layer(s,b,'hand'),[x,y]=b.hands[i],[dark,base,lit,hi]=b.ink
 h.oval(base,x,y,2.3,b.fish?1.6:2)
 if(b.actor==='robot'){
  h.l(S,2,x-2,y,x-1,y-2,x+2,y-1,x+2,y+1)
  h.l(I,1,x-2,y,x-1,y-2,x+1,y-2);h.d(O,x,y)
 }else{
  h.e(lit,x-1,y-.5,1.6,1.3);h.d(hi,x-1,y-1);h.d(dark,x+1,y)
  if(b.actor==='toad')for(let n=0;n<3;n++){h.d(K,x-1+n,y+1);h.d(hi,x-1+n,y+2)}
 }
 h.mark(i?'nearGrip':'farGrip',x,y)
}
export function actor(s,b,watch){
 if(b.bike){foot(s,b,0);watch?.('farLeg',s,b)}
 rear(s,b)
 if(b.actor==='fox'){
  const t=layer(s,b,'fur'),[dark,base,lit]=b.ink,u=b.tailLift
  t.fill(dark,3,-4,14,-1,23,-5-u,27,-4-u,24,1-u,19,4,12,5,3,1)
  t.p(base,5,-2,14,0,25,-5-u,21,3-u,13,4)
  t.p(F,16,-2,26,-4-u,24,1-u,21,3-u,20,-u)
  t.l(lit,1,8,1,15,2,19,1-u)
 }
 if(!b.bike)foot(s,b,0)
 arm(s,b,0);body(s,b);controls(s,b);watch?.('gear',s,b)
 if(!b.bike)foot(s,b,1)
 else {watch?.('beforeLeg',s,b);foot(s,b,1)}
 arm(s,b,1)
 portrait(s,b)
 if(!b.fish){
  // The central boss sits forward of the driver's chest. The hands
  // still paint over the wheel rim and grips in the next pass.
  const g=layer(s,b,'controls')
  const [x,y]=b.car?b.hub:[-18+b.reach,-10+b.height+b.bounce]
  if(b.bike){
   const [u,v]=b.hands[1]
   g.stroke(S,1,x,y,u,v,u+2,v+3)
   g.d(I,u+2,v+3)
  }
  g.oval(b.car?O:N,x,y,1.5);g.d(F,x-1,y);g.d(b.rim,x,y-1)
 }
 watch?.('beforeHands',s,b)
 hand(s,b,0);hand(s,b,1)
 if(b.car){watch?.('beforeDoor',s,b);bodywork(s,b)}
}
