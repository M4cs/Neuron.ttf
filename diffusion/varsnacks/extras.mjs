import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P,ice,jam,wine} from './ink.mjs'
export function bone(g){
 const {tag,e,l,p,pick,j}=g
 const x=pick(11,10,11,10),y=pick(6,10,0,-10),w=pick(9,8,10,9),r=pick(5,5,6,5)
 const a=pick(2,3,0,-3),b=pick(4,3,5,3),h=j===3?O:Y
 l(O,w+1,-x,y,x,-y)
 l(h,w,-x,y,x,-y)
 l(F,w-3,-x,y-1,x,-y-1)
 for(let i of [-1,1]){
  const u=x*i,v=-y*i
  for(let q of [-1,1]){
   const dx=u+q*a,dy=v+q*b
   e(O,dx,dy,r);e(h,dx,dy-.5,r-.6);e(F,dx-.5,dy-1,r-1)
  }
  e(F,u-i,v-1,3)
  tag('mark');l(Y,1,u-3,v-b-1,u-1,v-b-3)
  tag('body')
 }
}
export function sword(g){
 const {p,e,l,pick,j,tag}=g
 const x=pick(17,16,15,17),y=pick(17,15,18,16),w=pick(4,6,3,5)
 tag('handle');l(S,5,-15,15,-6,6);l(B,3,-14,14,-6,6);l(R,1,-14,13,-7,6)
 tag('trim');e(O,-15,15,3);e(Y,-16,14,2);l(Y,1,-13,10,-11,12)
 tag('metal')
 p(N,-8-w,8-w,x-7,y*-1+1,x,-y,x-1,8-y,-8+w,8+w)
 p(j===3?V:A,-7-w,7-w,x-7,2-y,x,-y,x-1,7-y,-7+w,7+w)
 p(I,-8-w,8-w,x-7,2-y,x,-y,-8,8)
 l(F,1,1,-3,x-2,2-y)
 l(j===3?U:C,1,-2,3,9,-8,x-2,4-y)
 tag('trim');l(B,4,-14,1,-1,14)
 l(O,3,-14,0,0,14);l(Y,2,-14,0,0,14)
 if(j!==2){l(Y,3,-14,1,-13,-3);l(Y,3,0,14,4,13)}
 e(B,-7,7,4);e(Y,-7,6,3);e(j%2?V:R,-7,6,2);g.d(F,-8,5)
}
export function microphone(g){
 const {j,p,l,e,tag,pick,d}=g
 const a=pick(7,5,3,0),b=pick(-8,-7,-8,-8),r=pick(10,11,10,9)
 tag('handle')
 p(S,-a-4,15,a-7,b,a+6,b,-a+2,18)
 l(N,4,-a,15,a,-4);l(A,1,-a-2,13,a-4,-2)
 l(j%2?Y:R,2,-a-3,13,-a+2,15)
 tag('metal');e(S,a,b,r);e(N,a-1,b-1,r-1);e(A,a-2,b-2,r-3)
 tag('mark')
 for(let i=-r+2;i<r;i+=3)for(let u=-r+2;u<r;u+=3)
  if(i*i+u*u<(r-1)**2)d(i+u<0?C:S,a+i,b+u)
 l(S,2,a-r,b-a*.5,a+r-2,b+a*.5)
 l(I,1,a-r+1,b-a*.5-1,a+r-2,b+a*.5-1)
 if(j===2){l(Y,2,-9,-7,-8,0,-4,3,6,5,14,1,16,-5)}
 if(j===3){l(U,2,-12,-8,-12,0,-7,5,7,5,11,0,11,-8);l(S,3,-8,17,8,17)}
}
export function magic_staff(g){
 const {j,l,e,p,pick,ball,tag}=g
 const x=pick(9,5,0,11),y=pick(-9,-10,-10,-9),u=pick(-15,-8,-4,-7)
 tag('handle')
 l(S,5,u,16,x-4,-1,x,y);l(B,4,u,16,x-4,-1,x,y);l(O,1,u-1,16,x-6,-2,x-2,y)
 l(Y,2,u-2,13,u+3,15)
 tag('trim')
 l(B,3,x-7,y-2,x-8,y+4,x-3,y+10,x+5,y+7,x+7,y+2)
 l(O,2,x-7,y-3,x-7,y+4,x-3,y+9,x+5,y+6,x+6,y+1)
 l(Y,1,x-7,y-3,x-7,y+4,x-3,y+8,x+5,y+5,x+6,y+1)
 tag('glow')
 if(j===2)ball([S,V,U,I],x,y,7)
 else{
 const c=pick([N,A,C,I],[N,L,G,Y],[S,V,U,F],[B,R,O,Y])
 p(c[0],x-5,y-1,x,y-8,x+6,y-2,x+4,y+4,x-1,y+6)
 p(c[1],x-4,y-1,x,y-7,x+5,y-1,x-1,y+5)
 p(c[2],x-4,y-1,x,y-7,x-1,y+3)
 l(c[3],2,x-2,y-2,x,y-5)
 }
}
