import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P} from '../designstudy/ink.mjs'
import {id} from './split.mjs'
import {paint} from './canvas.mjs'
function steam(s,x,y,z){
 const g=s.brush(id.steam,x,y)
 g.l(I,1,-2,0,-3,-2,-3,-4,-1,-6,-2,-8)
 g.l(F,1,-3,-4,-1,-6)
 if(z)g.l(F,1,1,-1,2,-2,2,-4,1,-5)
}
function bowl(s,b){
 const [x,y]=b.bowl
 const g=s.brush(id.bowl,x,y),n=s.brush(id.noodles,x,y)
 steam(s,x-9,y-4,true)
 g.oval(N,0,8,5,1.7)
 g.fill(A,-12,0,-10,5,-5,8,4,8,9,6,12,1,9,-1,-10,-1)
 g.p(I,-11,1,-8,5,-4,7,1,7,4,4,5,1)
 g.p(C,1,7,4,7,8,5,10,1,5,1)
 g.l(F,1,-10,2,-7,5,-4,6)
 g.oval(F,0,0,12.3,3.6);g.e(B,0,0,10.8,2.8)
 g.e(O,-1,.3,9.4,2.4)
 g.l(N,1,-7,4,-2,5,5,5,9,4)
 for(const u of [-6,-1,4])g.d(N,u,6)
 n.l(Y,1,-9,0,-7,-1,-4,1,0,-1,4,0,8,-1)
 n.l(F,1,-7,1,-4,0,-1,1,3,1)
 n.fill(L,-9,0,-11,-4,-8,-5,-6,-2,-2,-2,-3,0)
 n.l(G,1,-9,-3,-7,-1,-4,-1)
 n.oval(F,6,-1,3.5,2.5);n.e(Y,6,-1,1.9,1.6);n.d(O,7,-1)
 n.d(R,2,0);n.d(G,-2,1);n.d(L,-4,0)
 g.mark('bowl',0,0);g.mark('rim',0,-1)
}
function sticks(s,b){
 const [x,y]=b.tip,[a,d]=b.hands[1],[u,v]=b.mouth
 const g=s.brush(id.chopsticks),n=s.brush(id.noodles)
 const ex=a+7,ey=d+Math.round((d-y)*.6)
 g.l(K,2,x,y-1,ex,ey-2);g.l(K,2,x,y+1,ex,ey+2)
 g.l(Y,1,x,y-1,ex,ey-2);g.l(O,1,x,y+1,ex,ey+2)
 g.l(R,1,ex-3,ey-3,ex,ey-2);g.l(R,1,ex-3,ey+1,ex,ey+2)
 const [mx,my]=b.bowl
 const middle=Math.round((my+y)/2)
 for(const shift of [-2,0,2]){
   const z=x+shift
   const path=[z,y-1,z-1,y+2,z+1,middle-2,z,middle+1,z-1,my-3,mx+shift,my-1]
   n.l(B,2,...path);n.l(shift===0?F:Y,1,...path)
 }
 n.l(F,1,x-1,y-1,x,y-2,x+2,y-1,x+2,y+1)
 const m=s.brush(id.mouth)
 m.e(K,u,v,2,1.5);m.d(P,u,v+1)
 n.l(Y,1,x,y,x+1,y-2,x+3,y-1,u-2,v+1,u,v)
 n.mark('mouth',u,v);n.mark('lift',x,y)
}
function serving(s,b){
 const [x,y]=b.pot,[u,v]=b.cup,[tx,ty]=b.spout
 const g=s.brush(id.pot,x,y),t=s.brush(id.cup,u,v),q=s.brush(id.coffee)
 // Mug handle behind the tapered porcelain body.
 t.stroke(N,3,5,0,9,0,11,2,10,5,6,6)
 t.l(I,1,6,0,9,0,10,2)
 t.oval(N,0,8,4.5,1.8)
 t.fill(C,-6,0,6,0,5,6,3,8,-3,8,-5,6)
 t.p(F,-5,1,1,1,0,7,-3,7,-5,4)
 t.l(I,1,2,2,2,6);t.oval(F,0,0,6.5,2.5);t.e(B,0,0,5.3,1.6)
 t.l(O,1,-4,0,-1,1,3,1);t.sparkle(R,-2,5,1)
 steam(s,u-5,v-4,false)
 g.stroke(S,3,5,-4,10,-7,13,-5,14,-2,11,2,7,2)
 g.l(I,1,6,-4,10,-6,13,-5,13,-2)
 g.fill(N,-6,-5,1,-8,6,-6,8,1,7,5,-2,9,-8,6,-9,0)
 g.p(A,-8,-2,-2,-6,2,-6,6,-3,7,1,5,5,-2,7,-7,5)
 g.p(C,-7,-1,-4,-4,-2,-4,1,5,-3,7,-6,4)
 g.l(I,1,-6,-2,-4,-3,-2,0,-1,4)
 g.l(N,1,-5,6,0,5,5,3);g.l(Y,1,-5,7,-1,6,5,4)
 g.stroke(S,2,-7,-4,-2,-6,4,-8);g.l(F,1,-7,-4,-1,-7,4,-8)
 g.oval(B,-2,-9,2.3,1.7);g.d(Y,-3,-10)
 g.fill(N,-6,-1,-10,ty-y-2,-13,ty-y-2,-12,ty-y,-8,ty-y+4,-6,5)
 g.l(I,1,-12,ty-y-2,-10,ty-y-2,-7,0)
 const path=[tx,ty,tx-2,ty+3,u-1,v-6,u,v]
 q.l(K,3,...path);q.l(B,2,...path);q.l(O,1,...path)
 q.d(Y,tx-2,ty+3);q.l(Y,1,u-1,v-2,u,v,u+2,v-1)
 q.d(F,u-3,v-2)
 q.mark('spout',tx,ty);q.mark('pour',u,v);q.mark('cupLip',u,v);q.mark('kettle',x,y)
}
export function light(s,b){
 if(!b.holding)return
 const [x,y]=b.stone
 const g=s.brush(id.aura,x,y)
 for(const [a,d] of [[-17,-8],[-11,-11],[-9,-15],[3,-17],[13,-9],[15,3],[-13,6]]){
   g.l(A,1,a,d,Math.round(a*.78),Math.round(d*.78))
   g.d(C,a,d)
 }
 g.sparkle(F,-12,-4,2);g.sparkle(C,7,-13,2);g.sparkle(I,-16,1)
 g.d(I,4,-19);g.d(F,-9,0)
}
function stone(s,b){
 const [x,y]=b.stone
 const g=s.brush(id.crystal,x,y)
 g.fill(N,-9,-3,-2,-13,2,-12,9,-3,8,4,1,11,-3,10,-8,5)
 g.p(A,-9,-3,-2,-12,1,-11,7,-4,8,3,1,10,-3,8,-8,4)
 g.p(C,-9,-3,-2,-12,-3,-4,0,8,-3,7)
 g.p(I,-3,-4,-2,-12,2,-10,4,-3)
 g.p(F,-4,-4,3,-4,1,2,0,8)
 g.p(U,3,-3,8,-3,7,2,1,9)
 g.l(I,1,-7,4,-1,9,7,3);g.l(F,1,-8,-4,-2,-12,1,-11)
 g.l(C,1,2,8,6,-2,3,-8)
 g.sparkle(F,6,-4,2);g.sparkle(F,-4,0,1)
 g.mark('gemCenter',0,0);g.mark('gemTip',-2,-12)
}
function easel(s,b){
 const [x,y]=b.board,g=s.brush(id.easel,x,y),canvas=s.brush(id.canvas,x,y)
 const base=57-y
 for(const [u,v] of [[3,-1],[26,34],[15,21]]){
  g.stroke(B,3,u,17,v,base);g.l(O,1,u,17,v,base-1)
  g.r(K,v-1,base-1,v+1,base)
 }
 g.stroke(B,2,14,-4,15,40);g.r(Y,14,-4,15,-3)
 g.r(K,-1,-1,32,33);g.r(B,0,0,31,32);g.r(O,0,0,30,30)
 g.r(Y,1,1,30,30);canvas.r(F,2,2,29,29)
 g.r(K,-3,31,34,34);g.r(B,-2,32,33,33);g.r(Y,-2,32,33,32)
 g.r(B,11,-2,18,2);g.r(O,11,-2,18,0);g.d(F,14,-1)
 paint(s,b)
 const p=s.brush(id.paint,x,y)
 p.l(C,1,2,2,2,10);p.l(I,1,3,2,14,2);p.l(Y,1,4,29,28,29)
 p.l(A,1,28,27,29,24);p.d(O,3,28)
 canvas.mark('paintCenter',16,16);canvas.mark('paintTL',2,2);canvas.mark('paintBR',29,29)
 g.mark('easelFoot',34,base);g.mark('easelOuter',-1,base);g.mark('easelCenter',21,base)
}
function brush(s,b){
 const [x,y]=b.tip,[a,d]=b.hands[1],g=s.brush(id.brush)
 g.stroke(B,1,x+2,y+1,a+6,d+3)
 g.l(Y,1,x+3,y+1,a+6,d+3)
 g.l(K,4,x,y,x+3,y+1)
 g.l(O,2,x,y,x+3,y+1)
 g.l(R,1,x-1,y,x,y-1,x+2,y+1)
 g.l(I,2,x+4,y+1,x+6,y+2);g.d(F,x+4,y+1)
 g.mark('brushTip',x,y)
 const [u,v]=b.tray,t=s.brush(id.palette,u,v)
 t.oval(B,0,0,9,4.8);t.e(O,-1,-1,8.1,3.7);t.e(Y,-1,-1,7.5,3.3)
 for(const [k,z,h] of [[-6,-1,R],[-3,-2,L],[1,-2,V],[4,-1,A],[0,1,F]])t.e(h,k,z,1.55,1.25)
 t.e(B,4,1,1.7,1.2);t.mark('palette',0,0)
}
export function prop(s,b){
 if(b.eating){bowl(s,b);sticks(s,b)}
 else if(b.pouring)serving(s,b)
 else if(b.holding)stone(s,b)
 else {easel(s,b);brush(s,b)}
}
export function grip(s,b){
 const [x,y]=b.hands[1]
 if(b.painting||b.eating){
  const g=s.brush(b.painting?id.brush:id.chopsticks)
  g.l(B,1,x-3,y-1,x+3,y+1);g.l(Y,1,x-2,y-1,x+3,y+1)
  if(b.eating)g.l(O,1,x-2,y+1,x+3,y+2)
  s.brush(id.nearHand).l(b.actor==='robot'?I:b.ink[2],1,x-1,y+1,x+1,y-1)
 }
 if(b.holding){
   const g=s.brush(id.aura)
   for(const [u,v] of b.hands)g.l(I,1,u-2,v-2,u,v-3,u+1,v-3)
 }
}
