// Brambles use overlapping drupelets, bloom, shadow and a separate cap.
import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P,ice,wine,jam} from './ink.mjs'
const knobs=[
 [[-8,-7,5],[0,-10,5],[8,-7,5],[-11,0,4],[-5,-2,5],[3,-3,5],[11,0,4],[-9,6,5],[-1,5,5],[7,6,5],[-5,12,4],[3,12,5],[0,16,3]],
 [[-8,-6,4],[-2,-9,5],[6,-8,5],[12,-5,4],[-13,0,5],[-6,-1,5],[2,-2,5],[10,0,5],[-11,6,5],[-4,6,5],[4,6,5],[10,7,4],[-5,12,4],[2,13,4]],
 [[-7,-9,4],[0,-10,5],[6,-7,5],[-10,-3,5],[-3,-3,5],[5,0,5],[9,4,4],[-10,4,5],[-3,5,5],[5,9,5],[-6,11,4],[0,13,5]],
 [[-5,-10,5],[2,-9,4],[8,-6,5],[-10,-5,5],[-4,-3,4],[2,-2,5],[10,2,5],[-12,2,5],[-5,4,5],[3,6,5],[-10,9,4],[-3,11,5],[-7,15,4]]]
function bramble(g,red){
 const {e,l,p,d,leaf,tag,pick,j}=g
 const group=knobs[j],dx=pick(0,3,-2,-4)
 e(red?B:K,0,1,pick(12,14,10,11),12)
 for(let i=0;i<group.length;i++){
   let [x,y,r]=group[i]
   if(red){x=-x;y=Math.round(y*.91);r=i%3===1?4:r}
   const lit=x+y*.4<5,edge=red?B:K,deep=red?R:S,mid=red?P:V,shine=red?F:U
   tag('body')
   e(edge,x,y,r,r+.3);e(deep,x,y-.5,r-1,r-1)
   if(lit||red)e(mid,x-1,y-1,r-2.2,r-2.5)
   else l(mid,1,x-2,y-1,x-1,y-2,x,y-2)
   if(lit){tag('spot');d(shine,x-2,y-2);d(shine,x-1,y-2);if(i%3===0)d(red?Y:I,x-2,y-1)}
 }
 tag('stem')
 l(N,2,dx,-10,dx+pick(2,-6,5,4),-18)
 l(L,1,dx,-10,dx+pick(2,-6,5,4),-18)
 const h=pick(-12,-11,-12,-11)
 leaf(dx,h,pick(-13,13,-10,15),pick(-5,-5,-6,-5),4)
 leaf(dx,h,pick(11,-10,13,-11),pick(-4,-5,-5,-3),3.6)
 p(L,dx,h-2,dx+8,h+3,dx+2,h+2,dx-2,h+6,dx-3,h+2,dx-10,h+3,dx-5,h-1)
 if(red){e(B,dx,h+1,4,2);e(S,dx,h,3,1);l(P,1,dx-3,h+2,dx+2,h+2)}
}
export function blackberry(g){bramble(g,false)}
export function raspberry(g){bramble(g,true)}
export function strawberry(g){
 const {p,e,l,d,tag,pick,j,leaf}=g
 const a=pick(16,14,17,13),x=pick(0,-3,3,4),y=pick(16,18,14,17)
 p(B,-a,-4,1,-10,a,-4,a-2,5,x+4,y-2,x,y,x-4,y-2,-a+1,4)
 e(B,-a+7,-5,7,8);e(B,a-7,-5,7,8)
 p(R,-a+1,-5,0,-9,a-2,-5,a-4,4,x+2,y-3,x-1,y-1,-a+2,3)
 e(R,-a+7,-6,6,6);e(R,a-7,-6,6,6)
 p(P,-a+2,-6,-a+5,-10,-a+10,-10,-a+6,-5,-a+5,1,-a+2,-2)
 l(F,2,-a+4,-6,-a+6,-8)
 tag('pip')
 for(let k=0;k<5;k++){
  const cy=k*4-5,cx=k*x/5,r=a-4-k*2.4
  for(let u=-r+(k%2)*2;u<=r;u+=5){d(B,cx+u,cy);d(Y,cx+u,cy+1)}
 }
 tag('stem');l(N,2,-x,-10,3-x,-18)
 leaf(-x,-11,-10,-5,3);leaf(-x,-11,10,-5,3)
 p(L,-x,-13,-x+11,-8,-x+4,-8,-x,-4,-x-3,-9,-x-11,-8)
 p(G,-x-5,-11,-x+5,-11,-x,-7)
}
function blue(g,x,y,r,flip){
 const {tag,p,e,d,l}=g
 tag('body');e(S,x,y,r);e(N,x-1,y-1,r-1);e(A,x-2,y-2,r-2.5)
 e(C,x-r*.41,y-r*.41,r*.37,r*.28);l(I,1,x-r*.66,y-r*.38,x-r*.43,y-r*.58)
 const u=x+flip*r*.3,v=y-r*.34,a=r*.34
 tag('cap')
 p(S,u-a,v,u-a*.5,v-a*.2,u-a*.55,v-a,u,v-a*.55,u+a*.55,v-a,u+a*.65,v-a*.1,u+a,v+.4,u+a*.34,v+a*.3,u,v+a,u-a*.3,v+a*.32)
 e(K,u,v,a*.46,a*.37);d(U,u-1,v+1)
}
export function blueberries(g){
 const {j,leaf}=g
 if(j===0){leaf(0,-8,11,-10,5);blue(g,0,0,16,1)}
 if(j===1){leaf(-2,-8,-15,-6,5);blue(g,6,-6,10,1);blue(g,-6,5,11,-1)}
 if(j===2){leaf(0,-5,15,-10,4);blue(g,-5,-6,11,-1);blue(g,6,5,11,1)}
 if(j===3){leaf(0,-5,-13,-10,5);blue(g,3,-7,9,-1);blue(g,-9,4,9,1);blue(g,7,8,9,1)}
}
