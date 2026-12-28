import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P} from './surface.mjs'
export function bench(s,b){
 const {h,v,fl,a,lit,low,caseTone}=b
 const g=s.part('bench',h,v)
 for(const u of [-5,6]){
  g.stroke(B,2,u,5,u+(u<0?-1:1),fl-v-1);g.r(K,u-1,fl-v-1,u+2,fl-v);g.r(O,u,fl-v-2,u+1,fl-v-2)
 }
 g.r(K,-8,6,9,7);g.r(O,-7,6,8,6)
 const d=s.part('seat',h,v);d.fill(low,-8,3,8,3,9,4,9,5,-9,5,-9,4)
 d.r(caseTone,-8,3,8,4);d.r(lit,-7,3,7,3)
 for(let i=-7;i<=8;i+=3)d.pin(Y,i,5)
 const p=s.part('pedal');p.stroke(S,1,a.rearContact[0],fl,a.nearPeg[0]+2,fl)
 p.r(K,a.nearPeg[0]-4,fl-2,a.nearPeg[0]+3,fl)
 p.r(O,a.nearPeg[0]-3,fl-1,a.nearPeg[0]+2,fl-1);p.r(Y,a.nearPeg[0]-3,fl-1,a.nearPeg[0],fl-1)
}
function upright(s,b,g){
 const {low,lit,caseTone,rim}=b
 g.fill(low,-2,-20,-1,-21,31,-21,32,-19,32,0,-2,0)
 g.r(caseTone,-1,-19,30,-3)
 for(const i of [1,11,21]){
  g.r(low,i,-18,i+8,-5);g.r(K,i,-17,i+7,-6)
  g.p(low,i+1,-15,i+3,-17,i+5,-17,i+7,-15,i+7,-7,i+1,-7)
  g.hair(lit,i,-14,i+2,-17,i+5,-17,i+7,-15)
  g.hair(lit,i+1,-6,i+7,-6)
  g.p(Y,i+4,-14,i+5,-12,i+4,-10,i+3,-12)
 }
 g.r(K,-3,-22,33,-20);g.r(lit,-2,-21,32,-21);g.r(rim,-2,-21,9,-21)
 g.r(K,-2,-4,33,-3);g.r(O,-1,-4,31,-4)
 const l=s.part('lamp',g.dx,g.dy);l.stroke(B,1,5,-23,5,-28);l.r(K,2,-24,8,-23);l.r(Y,3,-24,7,-24)
 l.fill(A,3,-30,7,-30,9,-26,1,-26);l.r(C,3,-29,7,-29);l.r(Y,2,-26,8,-26)
 const t=s.part('score',g.dx,g.dy)
 t.fill(F,10,-13,16,-13,19,-12,22,-13,28,-13,28,-5,22,-5,19,-4,16,-5,10,-5)
 t.r(Y,19,-11,19,-5)
 for(const i of [11,21])for(let j=-11;j<-6;j+=2)t.hair(B,i,j,i+4+(j===-9?1:0),j)
}
function grand(s,b,g){
 const {low,caseTone,lit,rim}=b
 g.fill(B,-1,-15,8,-14,32,-5,37,-1,2,-1)
 for(let i=2;i<=30;i+=2)g.hair(i%4?Y:O,i,-13+i*.34,i+1,-4)
 g.stroke(O,1,12,-4,29,-20)
 g.fill(K,-1,-15,8,-18,17,-19,26,-25,34,-26,36,-25,35,-23,29,-20,2,-12)
 g.l(low,2,0,-15,10,-17,18,-18,28,-24,34,-25);g.hair(rim,0,-16,9,-18,17,-19,27,-25,34,-26)
 g.p(lit,9,-16,16,-18,22,-20,15,-17);g.r(Y,1,-13,3,-12)
 g.fill(K,-2,-11,4,-10,9,-7,26,-6,32,-4,35,-2,35,0,-2,0);g.l(low,2,0,-9,7,-6,25,-5,32,-3)
 g.hair(lit,0,-10,7,-7,25,-6,32,-4);g.hair(Y,-1,-2,29,-2)
}
function synth(s,b,g){
 const {lit,low,caseTone}=b
 const wire=s.part('equipment',g.dx,g.dy)
 wire.stroke(K,1,-1,1,-5,4,-5,11,0,15,4,15,6,13,5,11)
 wire.hair(S,-1,1,-5,4,-5,11,0,15)
 g.fill(low,-2,-9,31,-9,40,-3,40,1,-2,1)
 g.p(caseTone,-1,-8,30,-8,37,-3,-1,-3);g.r(lit,-1,-8,30,-8)
 g.r(K,0,-7,11,-2);g.r(N,1,-6,10,-3);g.hair(C,1,-4,3,-4,4,-6,6,-3,7,-5,8,-4,10,-4)
 const t=s.part('controls',g.dx,g.dy)
 for(let i=14;i<26;i+=2){t.r(K,i,-7,i,-3);t.r(i%4?F:Y,i-.5,-6+i%3,i+.5,-6+i%3)}
 for(let i=28;i<=32;i+=2){t.e(K,i,-4,1);t.pin(i%4?P:C,i,-4)}
 const deck=s.part('equipment',g.dx,g.dy)
 deck.stroke(S,1,6,-10,3,-13,3,-16);deck.fill(K,0,-21,14,-21,15,-14,1,-14)
 deck.r(N,1,-20,13,-15)
 for(let i=2;i<13;i++)deck.hair(i%3?C:Y,i,-16,i,-17-i*i%4)
}
function organ(s,b,g){
 const {low,lit,caseTone,rim}=b
 g.fill(low,-2,-15,31,-15,34,-11,34,-1,-2,-1)
 for(let i=0;i<8;i++){
  const x=4*i,y=[-30,-27,-24,-22,-24,-27,-29,-25][i]
  g.r(K,x-1,y,x+2,-14);g.r(O,x,y+1,x+1,-14);g.r(Y,x,y+1,x,-15)
  g.r(B,x,y+2,x+1,y+3);g.r(rim,x,y+1,x+1,y+1);g.hair(F,x-.25,y+4,x-.25,-16)
 }
 g.r(K,-3,-16,32,-14);g.r(Y,-2,-15,31,-15)
 g.r(caseTone,-1,-13,30,-3)
 for(let i=0;i<30;i+=3){g.e(K,i+1,-11,1.2);g.pin(i%2?F:O,i+1,-11)}
 g.r(K,0,-9,30,-4)
 for(let i=1;i<30;i+=2){g.r(I,i,-8,i+1,-6);g.hair(S,i,-5,i,-8);if(i%7>1)g.d(K,i,-8)}
 g.r(O,-2,-3,31,-3);g.r(lit,-2,-3,3,-3)
}
function toy(s,b,g){
 const {low,caseTone,lit}=b
 g.fill(low,-2,-8,1,-11,7,-11,11,-15,16,-15,20,-11,26,-11,30,-8,30,0,-2,0)
 g.p(caseTone,-1,-8,1,-10,7,-10,11,-14,16,-14,20,-10,26,-10,29,-8,29,-3,-1,-3)
 g.l(lit,1,1,-10,7,-10,11,-14,16,-14,20,-10,26,-10)
 g.oval(O,13,-9,4);g.p(Y,13,-12,14,-10,16,-10,14,-8,15,-6,13,-7,11,-6,12,-8,10,-10,12,-10)
 for(const i of [3,7,20,24])g.sparkle(F,i,-7,1)
 g.r(K,-2,-3,30,-2);g.r(Y,-1,-3,29,-3)
}
function celesta(s,b,g){
 const {caseTone,low,lit,rim}=b
 g.fill(low,-2,-1,-2,-13,1,-17,6,-17,13,-24,18,-24,25,-17,30,-17,33,-13,33,-1)
 g.p(caseTone,0,-3,0,-13,3,-16,7,-16,13,-22,18,-22,24,-16,29,-16,31,-13,31,-3)
 g.l(lit,1,0,-14,3,-16,6,-16,13,-23,18,-23,25,-16,29,-16,32,-14)
 g.e(K,15,-17,5);g.e(Y,15,-17,4);g.e(low,16,-18,3.6);g.sparkle(rim,17,-18)
 g.r(K,1,-12,29,-3)
 for(let x=4;x<28;x+=6){
  const y=-7-(x%5)/2;g.r(O,x,-11,x,y);g.e(O,x,y,1.5,2.1);g.r(Y,x-2,y+1,x+2,y+1)
  g.pin(F,x-1,y);g.pin(lit,x,y+2)
 }
 g.r(Y,0,-3,31,-3)
}
export function piano(s,b){
 const {x,z,k,a,fl,low,caseTone,lit,rim,instrument,fx,nx}=b
 const [l]=a.frontContact,[r]=a.rearContact
 const g=s.part('cabinet',x,k),w=z-x
 if(['upright','organ','celesta'].includes(instrument)){
  g.fill(low,-1,4,w-5,4,w-5,fl-k-2,-1,fl-k-2);g.r(K,3,8,w-8,fl-k-4);g.r(low,4,9,w-9,fl-k-5)
  for(let i=6;i<w-9;i+=5)g.hair(caseTone,i,9,i,fl-k-5)
  g.r(O,2,fl-k-3,w-6,fl-k-3)
 }
 if(instrument==='synth'){
  const stand=s.part('frame')
  stand.stroke(N,2,l,k+5,r,fl-1);stand.stroke(S,2,r,k+5,l,fl-1)
  stand.oval(Y,(l+r)/2,(k+fl+4)/2,1.5)
 }
 for(const [u,key] of [[l,'leftSupport'],[r,'rightSupport']]){
  const d=s.part(key,u,fl)
  if(instrument!=='synth'){
   const y=k-fl+5
   d.fill(K,-2,y,2,y,1,-2,-1,-2)
   d.r(low,-1,y,1,-3);d.hair(lit,-1,y,-.5,-3);d.r(Y,-1,-4,1,-4)
   if(instrument==='toy'){d.r(caseTone,-2,y,2,-3);d.r(lit,-2,y,-2,-3)}
  }
  d.r(K,-2,-2,2,0);d.r(instrument==='synth'?S:O,-1,-1,1,-1);d.pin(Y,-1,-1)
 }
 ;({upright,grand,synth,organ,toy,celesta})[instrument](s,b,g)
 const f=s.part('frame');f.r(K,x-3,k-2,z+2,k+7);f.r(low,x-2,k+5,z+1,k+6);f.r(lit,x-2,k+6,z+1,k+6)
 for(const [u,key] of [[x-2,'leftEnd'],[z+1,'rightEnd']]){
  const d=s.part(key);d.r(caseTone,u-1,k-1,u+1,k+4);d.r(lit,u-1,k-1,u+1,k);d.pin(rim,u-1,k)
 }
 for(let u=x;u<=z-1;u+=2){
  const pressed=u===fx||u===nx
  const d=s.part(pressed?(u===fx?'farKey':'nearKey'):'whiteKey')
  d.r(pressed?(u===fx?Y:C):F,u,k,u+1,k+4);d.r(pressed?(u===fx?O:A):I,u,k+4,u+1,k+4)
  d.hair(S,u-.5,k,u-.5,k+4)
 }
 const d=s.part('blackKey')
 for(let u=x+2;u<z;u+=2)if(![0,3].includes(((u-x)/2)%7)){
  d.r(K,u-.5,k,u+.25,k+2);d.hair(S,u-.5,k+.5,u-.5,k+1)
 }
}
