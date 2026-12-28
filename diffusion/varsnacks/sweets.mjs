import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P,wine,ice,jam,sun,ripe,toast} from './ink.mjs'
export function croissant(g){
 const {tag,p,e,l,pick,j,spots}=g
 const y=pick(13,10,15,12),w=pick(17,18,16,16)
 tag('crust')
 for(const i of [-1,1]){
  p(B,4*i,0,(w-4)*i,-5,w*i,4,(w-1)*i,y-3,(w-5)*i,y,(w-8)*i,3)
  p(O,6*i,0,(w-4)*i,-4,(w-1)*i,4,(w-2)*i,y-3,(w-5)*i,y-1,(w-7)*i,3)
  l(Y,2,(w-2)*i,3,(w-4)*i,y-4)
  p(B,3*i,-10,12*i,-9,(w-1)*i,-1,(w-2)*i,4,7*i,5,4*i,3)
  p(j===3?R:O,4*i,-9,11*i,-8,(w-2)*i,-1,(w-2)*i,3,7*i,2)
  l(Y,2,11*i,-7,13*i,-2)
 }
 p(B,-8,-11,-4,-14,5,-14,9,-9,5,4,-5,4)
 p(O,-7,-11,-4,-13,5,-13,8,-9,4,2,-4,3)
 p(Y,-7,-10,-4,-12,5,-12,6,-9,-4,-4)
 l(F,2,-5,-10,-3,-11,1,-11)
 if(j===1){l(R,1,-4,0,-6,-8);l(R,1,4,0,6,-8)}
 if(j===3){tag('topping');l(B,2,-11,-1,6,-10,-5,1,12,-4)}
}
export function chocolate_bar(g){
 const {j,tag,p,l,e,pick}=g
 const w=pick(10,14,12,9),h=pick(17,15,16,18),cols=pick(2,3,3,2)
 const t=j===1?0:1
 p(S,-w,-h,w,-h,w+1,h,-w,h)
 for(let i=0;i<cols;i++)for(let k=0;k<4;k++){
  const x=-w+Math.round(i*w*2/cols),y=-h+k*8,a=Math.floor(2*w/cols)-1
  p(B,x,y,x+a,y,x+a,y+6,x,y+6)
  l(R,1,x+1,y+5,x+1,y+1,x+a-1,y+1)
  l(O,1,x+2,y+1,x+4,y+1)
 }
 tag('peel')
 p(I,-w-1,7,-w+2,3,4,7,w-1,0,w+1,6,w+1,h,-w,h)
 p(pick(R,A,V,L),-w,8,w+1,5,w,h,-w,h)
 p(pick(B,N,S,N),w-4,6,w+1,5,w,h,w-4,h)
 l(Y,2,1-w,h-3,w-1,h-5);e(Y,-1,10,3);e(F,-1,10,2)
}
export function cookie(g){
 const {j,e,l,p,tag,pick,spots,ball}=g
 const w=pick(16,17,15,16),h=pick(16,14,17,15)
 const c=pick(O,Y,B,O)
 e(j===2?S:B,0,0,w,h);e(c,-1,-1,w-1,h-1);e(j===2?B:Y,-2,-2,w-3,h-3)
 tag('topping')
 if(j===3){e(O,0,0,10,9);ball(wine,0,0,8);l(F,2,-4,-4,-1,-6)}
 else for(const [i,[x,y]] of [[-5,-10],[6,-9],[2,-3],[-10,0],[-5,8],[5,9],[10,1]].entries()){
  const k=j===1?[V,L,R,A][i%4]:j===2?Y:B
  e(j===2?R:O,x,y+1,i%2?3:2);e(k,x,y,i%2?3:2);g.d(j===2?F:R,x-1,y-1)
 }
 tag('crumb');spots(j===2?S:O,1,-9,4,-6,8,-1,1,7,-8,6,-6,3,-9,-5,-10,-4,9,7)
}
export function doughnut(g){
 const {j,tag,pick,d,l}=g
 const a=pick(17,16,18,15),b=pick(15,16,13,17),core=pick(5,4,6,5)
 const c=pick(P,B,Y,U),shade=pick(R,S,O,V),light=pick(F,R,F,P)
 for(let x=-a;x<=a;x++)for(let y=-b;y<=b;y++){
  const t=(x/a)**2+(y/b)**2,r=(x/core)**2+(y/(core*b/a))**2
  if(t>1||r<1)continue
  tag('body')
  d(y>3?B:O,x,y)
  if((x/a)**2+((y+2)/(b-1))**2<1)d(Y,x,y)
  if((x/a)**2+((y+3)/(b-2))**2<1+.08*Math.sin(x)&&r>1){
   tag('icing');d(r<1.75||y>5?shade:c,x,y)
  }
 }
 tag('topping')
 l(light,2,-11,-6,-8,-9,-5,-10)
 for(const [i,[x,y]] of [[-10,3],[9,-5],[-4,7],[4,6],[11,1],[2,-10],[-9,-3],[6,-7]].entries())l([F,C,Y,R][(i+j)%4],1,x,y,x+1,y+i%2)
}
export function ice_pop(g){
 const {j,tag,e,p,l,pick}=g
 const w=pick(11,12,10,13),y=pick(7,8,6,7),a=pick(17,18,18,17)
 tag('stick');l(O,5,0,6,0,16);l(Y,3,-1,5,-1,16)
 tag('body')
 const c=pick(R,P,O,C),shade=pick(B,V,R,A)
 e(shade,0,-8,w,9);p(shade,-w,-8,w,-8,w,y,-w,y)
 e(c,-1,-9,w-1,8);p(c,-w,-9,w-2,-9,w-2,y-2,-w,y-2)
 if(j===0){l(F,5,2-w,-2,w-3,-2);l(A,4,2-w,3,w-3,3)}
 if(j===1){l(Y,3,1-w,-4,3,-9,w-3,-11);l(U,3,1-w,4,w-3,-3)}
 if(j===2){l(Y,3,4,-9,4,4);l(R,2,-2,-9,-2,4)}
 if(j===3){l(P,5,2-w,-4,w-3,-4);l(Y,5,2-w,2,w-3,2)}
 tag('spot');l(F,2,3-w,-6,3-w,-10,6-w,-14)
}
export function ice_cream(g){
 const {j,tag,e,p,l,pick,ball,spots}=g
 const w=pick(11,12,10,15),y=pick(17,18,18,15)
 tag('crust')
 if(j!==3){
  p(B,-w,-3,w,-3,1,y,0,y);p(O,2-w,-2,w-2,-2,0,y-2);p(Y,2-w,-2,1,-2,-2,y-7)
  l(R,1,-6,2,2,10);l(R,1,5,3,-3,10);l(Y,1,2,9,6,5)
 }else{p(A,-w,2,w,2,5,12,7,y,-7,y,-5,12);p(I,1-w,3,w-3,3,1,11,-5,11)}
 tag('icing')
 if(j===3){ball(jam,-8,-6,9);ball(wine,7,-6,9)}
 else ball(j===0?[B,R,P,F]:j===1?[O,Y,F,I]:[S,B,R,P],0,-6,w+1,j===2?8:11)
 for(let i=-1;i<=1;i++)e(j===0?P:j===1?F:j===2?B:U,i*(w-3),-1,4,3)
 if(j===2)ball(ice,2,-11,9,7)
 tag('topping');spots(R,4,-10,-4,-8,2,-4,-6,-3);spots(F,6,-5,-3,-11,1,-7)
 if(j===3)ball(wine,0,-14,4)
}
export function birthday_cake(g){
 const {j,tag,e,l,p,pick,spots}=g
 const w=pick(16,17,15,18),y=pick(14,16,13,15),c=pick(P,F,R,C)
 tag('crumb');e(B,0,y-3,w,5);p(B,-w,-3,w,-3,w,y-3,-w,y-3)
 p(O,-w,0,w-1,0,w-1,y-4,3,y,2-w,y-3)
 p(F,-w,4,0,7,w-1,4,w-1,7,0,10,-w,7)
 tag('icing');e(c,0,-3,w,6);p(c,-w,-3,w,-3,w,1,0,5,-w,1)
 e(F,-1,-4,w-2,4)
 for(let i=-1;i<=1;i++)e(c,i*9,2,2,3)
 tag('topping')
 const n=pick(3,1,2,4)
 for(let i=0;i<n;i++){
  const x=Math.round((i-(n-1)/2)*8)
  l(B,3,x,-4,x,-12);l(i%2?R:A,2,x,-5,x,-12);l(I,1,x,-8,x+1,-9)
  e(O,x,-15,2,3);e(Y,x,-14,1,2);g.d(F,x,-14)
 }
 if(j===2){e(R,-10,-3,3);e(R,10,-3,3)}
}
