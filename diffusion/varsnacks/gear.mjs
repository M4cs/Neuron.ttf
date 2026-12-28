import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P,ice,jam,wine} from './ink.mjs'
export function rose(g){
 const {j,tag,e,l,p,pick,leaf}=g
 const x=pick(-1,3,-4,1),a=pick(11,13,10,14),c=pick(R,P,O,V),shade=j===3?S:B
 tag('stem');l(N,3,-1,17,x,-3);l(L,2,-1,17,x,-3)
 leaf(0,12,-14,-8,5);leaf(1,8,13,-6,4)
 tag('petal')
 e(shade,x,-7,a,10);e(c,x-1,-8,a-2,9)
 p(shade,x-a,-10,x-5,-12,x+5,-2,x+1,2,x-5,1)
 p(c,x-a,-9,x-5,-10,x+3,0,x-4,0)
 p(shade,x+a,-11,x+7,-7,x-1,-2,x-5,1,x+7,-1)
 l(shade,2,x-3,-9,x-4,-13,x+3,-13,x+5,-11,x+3,-8,x,-8,x,-10)
 l(j===3?U:P,2,x+2,-4,x+5,-7,x+9,-8)
 l(j===0?O:F,1,x-8,-7,x-5,-8,x-2,-5)
}
export function sunflower(g){
 const {j,e,p,tag,l,leaf,pick}=g
 const y=pick(-4,-3,-5,-4),x=pick(0,3,-5,3),n=pick(14,12,16,10)
 tag('stem');l(L,3,0,16,x,-3)
 leaf(1,15,-14,-8,4);if(j!==1)leaf(1,12,13,-6,3)
 tag('petal')
 for(let i=0;i<n;i++){
  const t=i*2*Math.PI/n,u=Math.cos(t),v=Math.sin(t)
  e(O,x+10*u,y+10*v,4,4);e(j===3?F:Y,x+11*u,y+11*v,3,3)
 }
 tag('body')
 e(B,x,y,9);e(S,x,y,7);e(B,x-1,y-1,6)
 for(let i=-2;i<=2;i++)for(let k=-2;k<=2;k++)if(i*i+k*k<5)g.d(O,x+i*3+k%2,y+k*3)
}
function stringed(g,bow){
 const {j,e,p,l,tag,pick}=g
 const w=pick(10,8,9,10),x=pick(-8,-7,-9,-7),a=pick(15,13,15,14),c=pick(O,Y,R,P)
 for(const [u,v,h] of [[-2,2,bow?6:w-2],[x,8,bow?8:w]]){
  tag('body');e(S,u,v,h);e(B,u,v-1,h-1);e(c,u-1,v-2,h-2);l(Y,1,u+2-h,v-3,u-2,v+1-h)
 }
 if(bow){tag('mark');l(B,2,-7,-1,-7,4,-10,4);l(B,2,2,6,-2,7,-3,10);e(S,x-2,12,4,2)}
 else{tag('inset');e(Y,-3,3,6);e(B,-3,3,5);e(S,-3,3,4);l(S,2,x-4,6,x+2,12)}
 tag('handle');l(S,5,1,-1,a,-15);l(B,3,1,-1,a,-15)
 tag('metal');l(j===1?F:Y,1,x,8,a,-15)
 if(!bow)l(I,1,x-1,7,a-1,-16)
 tag('trim');e(B,a-1,-14,4,4);l(O,2,a-3,-12,a,-16)
 e(I,a-5,-15,1);e(I,a-3,-18,1);e(I,a,-10,1)
 if(bow){
  tag('handle');l(B,1,-15,-3,4,-18);l(Y,1,-14,-2,5,-17);e(S,-15,-3,2)
 }
}
export function guitar(g){stringed(g,false)}
export function violin(g){stringed(g,true)}
export function compass(g){
 const {j,l,e,p,pick,tag}=g
 const w=pick(15,16,14,16),x=pick(7,-6,2,10),y=pick(-10,-10,-11,-8)
 tag('metal');e(B,0,2-w,j===3?6:5);e(Y,0,2-w,j===3?5:4);e(S,0,2-w,j===3?3:2)
 e(B,0,1,w);e(j===2?A:O,0,0,w-1);e(Y,0,0,w-2);e(S,0,0,w-3)
 tag('glass');e(j%2?I:F,0,0,w-4)
 tag('mark')
 for(let k=0;k<8;k++){
  const a=Math.cos(k*Math.PI/4),b=Math.sin(k*Math.PI/4)
  l(N,1,(w-5)*a,(w-5)*b,(w-8)*a,(w-8)*b)
 }
 p(N,-x,-y,-4,-2,4,2);p(R,-4,-2,x,y,4,2)
 e(S,0,0,3);e(O,0,0,2);g.d(F,0,-1)
}
export function telescope(g){
 const {j,l,p,e,tag,pick}=g
 const y=pick(-8,-5,-10,-6),x=pick(11,10,10,12)
 tag('metal')
 if(j!==3){l(B,3,-10,15,1,1,9,16);l(O,1,-11,14,1,0,9,15)}
 l(S,7,-15,7,0,0);l(A,4,-15,6,0,-1)
 l(O,4,-16,5,-13,9)
 p(S,-10,-1,x-3,y-7,x+5,y+6,-5,9)
 p(j===1?O:j===2?A:j===3?R:N,-9,0,x-3,y-6,x+5,y+4,-4,8)
 l(j===1?Y:C,2,-8,1,x-3,y-4);l(O,3,-5,-2,0,6)
 tag('lens');e(B,x,y,7,9);e(Y,x,y,6,8);e(N,x+1,y,5,7);e(A,x+2,y-1,4,5);e(I,x+3,y-3,2)
}
export function paintbrush(g){
 const {j,e,p,l,tag,pick}=g
 const x=pick(11,12,9,10),y=pick(-11,-11,-13,-10),c=pick(R,A,V,G),w=pick(7,6,5,8)
 tag('handle');l(B,5,-15,15,1,-1);l(O,3,-16,15,1,-1);l(Y,1,-15,13,1,-2)
 tag('metal');p(N,-5,-2,2,-9,9,-2,2,5);l(A,6,0,0,5,-5);l(I,2,-1,-2,3,-6)
 tag('body');e(B,x,y,w,w);p(B,1,-9,x,y-w,x+w,y,8,0)
 p(O,1,-9,x,y-w,x+w,y,8,-1)
 tag('fluid');e(c,x+1,y-1,w-1);p(c,4,-9,x+5,y-w,x+w,y,7,-4)
 l(j%2?I:P,2,x-2,y-2,x+1,y-5)
 if(j===3){e(c,14,-4,2);l(c,1,14,-7,14,-4)}
}
export function torch(g){
 const {j,p,l,e,tag,pick}=g
 const x=pick(0,4,-5,-2),w=pick(9,8,10,11),y=pick(17,15,16,17)
 tag('handle');p(B,x-5,-3,x+5,-3,2,y,-3,y);l(O,3,-1,y-1,x-1,-4)
 tag('glow')
 p(B,x-w,-4,x-w+1,-13,x-5,-9,x+2,-18,x+5,-7,x+w,-13,x+w,0,x+5,4,x-5,4)
 p(j===2?A:R,x-w,-7,x-6,-4,x+2,-17,x+4,-5,x+w,-10,x+w-3,0,x+1,5,x-5,1)
 p(j===2?C:O,x-5,-7,x-3,-4,x,-12,x+6,-4,x+2,4,x-2,3)
 p(F,x,-6,x+4,-1,x,3,x-3,1)
 tag('metal');p(S,x-w,0,x+w,0,x+5,7,x-6,7)
 l(Y,2,x-w,1,x+w-1,1);l(O,1,x-5,6,x+5,6)
}
export function shield(g){
 const {pick,j,p,e,l,tag}=g
 const a=pick(15,17,14,12),h=pick(16,16,15,18)
 for(let i=0;i<4;i++){
  tag(i<2?'metal':'body')
  const w=a-i*1.5,y=h-i*1.6,c=[S,Y,B,pick(A,L,V,R)][i]
  if(j===1)e(c,0,0,w)
  else p(c,-w,-y+4,0,-y,w,4-y,w-2,5,0,y,2-w,5)
 }
 tag('mark')
 if(j===0){l(I,3,0,-10,0,9);l(I,3,-8,-4,8,-4)}
 if(j===1){e(O,0,0,7);e(Y,0,0,5);e(B,0,0,3);for(let k=0;k<6;k++)e(F,10*Math.sin(k*Math.PI/3),10*Math.cos(k*Math.PI/3),1)}
 if(j===2){p(Y,-7,-6,-3,-2,0,-8,3,-2,7,-6,4,3,-4,3);e(R,0,0,2)}
 if(j===3){l(Y,2,-5,-7,0,-2,5,-7);l(Y,2,-5,0,0,5,5,0)}
}
export function magic_wand(g){
 const {pick,j,tag,p,l,e,ball}=g
 const x=pick(8,9,7,9),y=pick(-8,-10,-8,-9),h=pick(16,14,17,16)
 tag('handle');l(S,4,-16,h,x,y);l(j%2?A:V,2,-16,h,x,y);l(O,3,-16,h-2,-14,h);l(Y,2,-1,0,1,2)
 tag('glow')
 if(j===1)ball(ice,x,y,8)
 else if(j===2){p(U,x,-18,17,y,x,1,-2,y);p(I,x,-17,x,y+6,-1,y)}
 else{
  const pts=[]
  for(let i=0;i<10;i++){const r=i%2?5:10;pts.push(x+r*Math.sin(i*Math.PI/5),y-r*Math.cos(i*Math.PI/5))}
  p(j===3?P:O,...pts);p(j===3?U:Y,x,y-9,x+3,y-1,x+8,y-2,x,y+4,x-7,y-2,x-2,y-3)
 }
 e(F,x-1,y-2,2)
}
export function camera(g){
 const {tag,e,l,p,pick,j}=g
 const w=pick(17,15,18,17),h=pick(12,14,11,13),x=pick(2,-2,5,0)
 p(S,-w,-9,-7,-9,-5,-14,5,-14,8,-9,w,-9,w,h,-w,h)
 p(pick(N,I,A,V),1-w,-8,w-1,-8,w-1,h-2,1-w,h-2)
 tag('metal');l(I,3,2-w,-7,w-2,-7);l(A,1,-4,-12,4,-12);l(R,2,3-w,-10,7-w,-10)
 tag('lens');e(S,x,2,10);e(I,x,2,8);e(N,x,2,7);e(K,x,2,5);e(A,x-1,1,4);e(C,x-2,0,2);e(F,x-3,-1,1)
 tag('mark');e(F,w-4,-5,2);l(S,3,3-w,1,3-w,h-3)
}
export function old_key(g){
 const {j,e,p,l,tag,pick}=g
 const x=pick(9,10,8,8),y=pick(-10,-9,-8,-9),w=pick(8,7,10,9)
 tag('metal');l(B,5,-15,15,x,y);l(O,3,-15,15,x,y);l(Y,1,-15,14,x,y-1)
 for(let u of [-14,-9]){l(B,4,u,-u,u-4,-u-5);l(Y,2,u,-u,u-4,-u-5)}
 tag('handle')
 for(let a=-w;a<=w;a++)for(let b=-w;b<=w;b++){
  const r=a*a+b*b
  if(r>(w-5)**2&&r<=w*w)g.d(r>(w-1)**2?B:r>(w-3)**2?O:Y,x+a,y+b)
 }
 if(j===2){e(A,x,y,6);e(I,x-2,y-2,2)}
 if(j===3){l(Y,2,x-5,y,x+5,y);l(Y,2,x,y-6,x,y+6)}
}
