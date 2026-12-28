import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P,ice,jam,wine} from './ink.mjs'
function mug(g,hot){
 const {j,pick,p,l,e,tag}=g
 const w=pick(13,12,14,11),x=-4,h=pick(14,15,12,16)
 const [shade,c,lit]=hot?pick([B,R,P],[N,L,G],[V,U,I],[S,B,R]):pick([A,I,F],[S,V,U],[N,A,C],[B,R,Y])
 tag('handle')
 const r=hot?pick(7,9,8,8):pick(8,10,7,9),u=18-r
 for(let y=-r;y<=r;y++)for(let x=-r;x<=r;x++){
  const t=x*x+y*y
  if(t<=r*r&&t>=(r-4)*(r-4))g.d(y>1?shade:c,x+u,y)
 }
 tag('body')
 p(shade,x-w,-10,x+w,-10,x+w-1,h-4,x+w-5,h,x-w+5,h,x-w+1,h-4)
 p(c,x-w,-10,x+w-3,-10,x+w-4,h-4,x+w-7,h-2,x-w+6,h-2,x-w+2,h-4)
 p(lit,x-w+1,-8,x-5,-7,x-5,h-3,x-w+4,h-6)
 tag('rim');e(shade,x,-9,w,5);e(F,x,-10,w-1,4)
 tag('fluid');e(B,x,-9,w-2,3);e(O,x+2,-9,5,2);e(B,x+3,-9,3,1)
 tag('mark')
 if(!hot){e(j===0?A:lit,x+1,3,5,6);l(c,1,x+2,-2,x,1,x+2,5,x,8)}
 if(hot&&j===2){e(F,x-3,-10,3,2);e(I,x+3,-11,3,2)}
 if(hot||j===3){tag('glow');l(I,1,x-4,-12,x-5,-14,x-3,-17);l(F,1,x+3,-13,x+4,-16,x+2,-18)}
}
export function coffee_mug(g){mug(g,false)}
export function hot_beverage(g){mug(g,true)}
export function takeaway_cup(g){
 const {j,e,l,p,pick,tag}=g
 const w=pick(14,12,15,11),h=pick(16,17,14,18)
 p(A,-w,-12,w,-12,w-4,h,4-w,h)
 p(I,1-w,-12,w-3,-12,w-5,h-1,5-w,h-1)
 p(F,1-w,-10,w-7,-10,w-8,h-1,5-w,h-1)
 tag('rim');p(S,-w-2,-11,2-w,-17,w-2,-17,w+2,-11,w+2,-9,-w-2,-9);l(N,2,1-w,-14,w-1,-14);l(A,1,4-w,-16,w-5,-16)
 tag('strap');p(pick(B,R,L,V),1-w,-4,w-1,-4,w-3,9,3-w,9)
 p(pick(O,P,G,U),1-w,-4,w-5,-4,w-7,9,3-w,9)
 tag('mark');e(F,-1,2,5);e(B,-1,2,3,4);l(O,1,0,-1,-2,2,0,5)
}
export function water_bottle(g){
 const {p,l,e,tag,j,pick}=g
 const w=pick(10,12,9,11),h=pick(17,16,18,15)
 tag('glass');p(A,-5,-14,5,-14,5,-10,w,-5,w,h-2,w-3,h,3-w,h,-w,h-2,-w,-5,-5,-10)
 p(I,-4,-12,4,-12,4,-10,w-2,-5,w-2,h-2,2-w,h-1,1-w,-5,-4,-9)
 tag('fluid');p(C,2-w,-4,w-2,-4,w-2,h-2,2-w,h-2)
 l(F,2,3-w,-5,3-w,h-4);l(A,1,2-w,h-4,w-2,h-4)
 tag('strap');l(pick(N,R,L,V),8,4-w,4,w-4,4);l(pick(A,O,G,U),6,4-w,4,w-7,4)
 tag('mark');p(I,0,0,3,4,2,7,-2,7,-3,4);e(F,-1,4,1)
 tag('rim');l(pick(N,R,L,V),5,-4,-15,4,-15);l(pick(A,O,G,U),2,-4,-16,2,-16)
}
function tall(g,k){
 const {j,e,l,p,tag,pick,spots}=g
 const w=pick(12,13,10,14),h=pick(16,18,14,15),y=k===1?-12:-9
 tag('glass');p(N,-w,y,w,y,w-3,h-1,3-w,h-1)
 e(A,0,h-2,w-3,3);p(I,1-w,y,w-1,y,w-4,h-1,4-w,h-1)
 const c=k===0?pick(R,A,U,O):k===1?F:k===2?pick(Y,P,F,G):pick(U,O,G,P)
 tag('fluid')
 p(c,2-w,y+3,w-2,y+3,w-5,h-3,5-w,h-3)
 e(c,0,h-4,w-5,2)
 if(k===3)for(let i=-1;i<=1;i++){e(S,4*i,h-4,2);e(B,5*i,h-9,2)}
 if(k===2){e(Y,1,y+8,4);e(F,0,y+7,3);e(Y,-3,6,4);e(F,-3,5,3);spots(I,6,0,3,5,-4,-4)}
 tag('glow')
 l(k===1?I:F,2,3-w,y+4,5-w,h-5)
 tag('rim');e(A,0,y,w,3);e(I,0,y-1,w-1,2);e(c,0,y,w-2,2)
 if(k===0){
  tag('strap')
  p(F,1-w,-4,w-1,-4,w-2,7,2-w,7);l(c,3,3-w,-1,w-3,5);l(c,3,-1,-2,w-3,0)
 }
 if(k===2){tag('inset');e(j===3?L:O,w-3,-9,6);e(j===3?G:Y,w-3,-9,5);l(F,1,w-7,-12,w,-6);l(F,1,w-7,-6,w,-12);l(F,1,w-3,-13,w-3,-5)}
 if(k!==1){tag('handle');const x=k===3?4:-4;l(k===3?S:B,3,x,y,x,y-6,x+pick(5,-7,3,-2),-17);l(k===3?V:R,1,x,y,x,y-6,x+pick(5,-7,3,-2),-17)}
}
export function cup_with_straw(g){tall(g,0)}
export function glass_of_milk(g){tall(g,1)}
export function lemonade(g){tall(g,2)}
export function bubble_tea(g){tall(g,3)}
export function teacup_without_handle(g){
 const {j,e,p,l,tag,pick}=g
 const w=pick(14,15,16,13),h=pick(13,12,10,15),c=pick(L,A,O,V)
 p(N,-w,-9,w,-9,w-4,h-4,7,h,-7,h,4-w,h-4)
 p(I,1-w,-9,w-2,-9,w-5,h-5,6,h-2,-6,h-2,5-w,h-5)
 p(F,1-w,-9,2,-9,3,h-2,-6,h-2,5-w,h-5)
 tag('mark');l(c,2,4-w,0,0,2,w-4,0);l(c,1,5-w,6,0,8,w-5,6)
 tag('rim');e(N,0,-9,w,5);e(F,0,-9,w-1,4);l(A,2,-7,h-1,7,h-1)
 tag('fluid');e(j===0?L:B,0,-9,w-3,3);e(j===0?G:O,-2,-8,w-7,2)
 tag('glow');l(I,2,-5,-12,-3,-15,-5,-18);l(F,1,4,-11,5,-14,4,-16)
}
