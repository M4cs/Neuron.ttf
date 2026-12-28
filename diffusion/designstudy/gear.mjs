import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P,stream} from './ink.mjs'
export function wings(surface,b,near){
 const g=surface.brush(2,b.cx,b.cy)
 const {p,l,d,r,e,fill,oval,mark}=g
 const slope=b.beat
 const [dark,base,light,bright]=b.ink
 const x=near?1:-1,y=near?-9:-12
 const side=1
 const span=near?24+(b.kind%3):14
 const top=Math.max(5-b.cy,y-(near?16:18)+slope*2)
 const tip=x+span*side
 const strong=near?light:base
 const gold=near?bright:light
 const glow=near?F:I
 function pairs(values){return values.map((v,i)=>i%2?v:x+v*side)}
 function stroke(c,w,...coords){l(c,w,...pairs(coords))}
 function block(c,...coords){p(c,...pairs(coords))}
 function area(c,...coords){fill(c,...pairs(coords))}
 if(!near){
   const tipY=Math.max(2-b.cy,top-2)
   area(dark,0,y,3,tipY+7,9,tipY+1,14,tipY,12,tipY+8,7,y-1)
   block(strong,1,y-2,3,tipY+7,9,tipY+2,12,tipY+1,9,tipY+6)
   stroke(gold,1,3,tipY+7,8,tipY+3,12,tipY+1)
   mark('farWingRoot',x,y)
   return
 }
 if(b.wings==='feather'){
   for(let j=2;j>=0;j--){
    const end=span+3-j*2,sy=top+5*j
    area(strong,0,y,end-8,sy+2,end,sy-3,end-2,sy+3,end-6,sy+6,4,y+2)
    stroke(gold,2,2,y,end-6,sy+2,end-2,sy)
    stroke(glow,1,end-8,sy+2,end-3,sy)
   }
   block(base,0,y,7,y-6,9,y-2,4,y+1)
 }else if(b.wings==='bat'){
   area(dark,0,y,6,top+6,13,top,span+4,top+1,span-1,top+5,span+2,y+2,span-3,y,span-7,y+4,9,y+1,5,y+4)
   block(strong,0,y,9,top+4,span+3,top+1,span-3,top+6,span-1,y,span-8,y-2,9,y,5,y+2)
   stroke(K,2,2,y,8,top+6,15,top+1,span+3,top)
   stroke(gold,1,2,y-1,9,top+5,15,top,span+3,top)
   stroke(dark,2,10,top+5,span-8,y+3)
   stroke(dark,1,12,top+4,span-3,y)
 }else if(b.wings==='petal'){
   area(strong,0,y,3,top+10,9,top+2,span-2,top-1,span+3,top+1,span,top+6,15,top+12,5,y)
   block(gold,3,y-4,10,top+4,span-1,top+1,14,top+8)
   area(base,1,y,10,y-5,span,y-3,span-3,y+3,12,y+5,6,y+4)
   stroke(strong,3,4,y,12,y-2,span-5,y-2)
   stroke(glow,1,9,top+3,span-5,top);d(F,tip-4*side,y+2)
 }else{
   area(dark,0,y,7,top+5,span,top,span-3,top+7,12,y-3,6,y+2)
   stroke(strong,4,2,y,9,top+6,span-3,top+3)
   stroke(Y,1,1,y-2,8,top+4,span-1,top)
   for(let j=0;j<3;j++){
    area(b.color==='purple'?U:O,6+j*4,y-3-j*3,12+j*4,y-6-j*3,14+j*4,y-3-j*3,11+j*4,y-j*3,7+j*4,y+1-j*3)
    stroke(Y,1,9+4*j,y-4-j*3,13+4*j,y-4-j*3)
   }
   oval(dark,x+2*side,y,2.5);e(Y,x+2*side,y,1.6)
 }
 mark(near?'wingRoot':'farWingRoot',x,y)
}
function rod(g,b){
 const {l,r,e,d,mark}=g
 const roll=stream(b.seed,16),{int,pick}=roll
 const [a,c]=b.hands[0],[x,y]=b.hands[1]
 const u=a-int(14,25),v=c-int(9,17)
 const sag=pick([-1,0,1])
 const tx=u+int(-2,2),ty=roll.int(53,59)-b.cy
 const line=b.light==='daylight'?S:F
 l(K,2,x+3,y+2,a,c,u+7,v-sag,u,v)
 l(Y,1,x+3,y+2,a,c,u+7,v-sag,u,v)
 l(B,2,x+3,y+2,a+1,c+1)
 l(line,1,u,v,tx,ty)
 e(K,x-4,y+1,2.5);e(b.trim,x-4,y+1,1.5);d(K,x-4,y+1)
 d(F,u,v)
 // A two-tone float terminates the line on the water.
 r(C,tx-5,ty+1,tx+5,ty+1);r(F,tx-3,ty+1,tx+2,ty+1)
 r(I,tx-7,ty+3,tx-2,ty+3);r(F,tx+3,ty+3,tx+6,ty+3)
 r(K,tx-1,ty-2,tx+1,ty+1);r(R,tx-1,ty-2,tx+1,ty-1);r(F,tx-1,ty,tx+1,ty)
 mark('rodTip',u,v);mark('float',tx,ty)
}
function book(g,b){
 const {l,r,d,p,fill,mark}=g
 const [x,y]=b.hands[0],h=b.hands[1][0],m=Math.round((x+h)/2)
 const ink=b.gesture==='raised'?V:R
 fill(ink,x-2,y-10,m,y-7,h+2,y-8,h+3,y+1,m,y+3,x-1,y+1)
 p(Y,x-1,y-10,m,y-7,m,y+1,x,y-1)
 p(F,m+1,y-7,h+2,y-9,h+1,y-1,m+1,y+1)
 l(F,1,x-1,y-10,m,y-7,h+1,y-9)
 l(B,1,m,y-7,m,y+1)
 for(let j=0;j<3;j++){r(B,m+2,y-5+2*j,h-1,y-5+2*j);r(B,x+1,y-6+2*j,m-2,y-6+2*j)}
 l(b.trim,2,m+1,y-1,m+2,y+4)
 d(F,h,y-8);mark('bookSpine',m,y-5)
}
function guitar(g,b){
 const {l,r,e,d,oval,stroke,p,mark}=g
 const [x,y]=b.hands[0],z=b.hands[1][0],t=-3+b.bounce
 const body=b.color==='golden'?R:O
 const u=x-8,v=y-3
 stroke(B,3,u,v,-5,t)
 l(Y,1,u,v-1,-5,t-1)
 for(let j=1;j<=5;j++){
  const a=x+j*2,h=Math.round(y+(t-y)*j/7);l(F,1,a,h-1,a-1,h+1)
 }
 oval(body,u,v,3.8,2.3)
 for(const a of [u-2,u,u+2]){r(I,a,v-3,a,v-2);d(Y,a,v+2)}
 oval(B,-7,t,5.4,5.6);oval(B,0,t+1,6.0,6.2)
 e(body,-7,t,5.1,4.8);e(body,0,t+1,6,5.9)
 p(Y,-3,t-2,1,t-4,5,t,4,t+2,-2,t+5)
 e(K,-5,t,3);r(B,1,t-1,2,t+3)
 l(F,1,x,y,-7,t,1,t+1)
 l(R,1,-2,t+6,3,t+5)
 mark('peg',u,v);mark('soundhole',-5,t)
}
export function held(surface,b){
 const g=surface.brush(2,b.cx,b.cy)
 if(b.fish)rod(g,b)
 if(b.book)book(g,b)
 if(b.music)guitar(g,b)
}
