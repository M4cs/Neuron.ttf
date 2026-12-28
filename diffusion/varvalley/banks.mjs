import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P} from './ink.mjs'
function pine(s,x,y,h,z=0){
 const {rect:r,poly:p,color:c,line:l,pick}=s
 const stem=z?K:S,deep=z?c(N,K):c(L,S),tip=z?c(A,V):c(G,R),w=Math.ceil(h*.19)
 r(stem,x-1,y-h+4,2,h)
 for(let t=0;t<4;t++){
   const u=y-h+Math.round(h*t*.17),v=u+Math.round(h*.35),a=Math.max(1,Math.floor(w*(.5+.17*t)))
   p(stem,x,u,x-a-1,v,x-1,v-1,x+a,v+1)
   p(deep,x,u,x-a,v-2,x+1,v-3,x+a-2,v)
   l(tip,1,x,u,x-1,u+Math.round(h*.13),x-a,v-2)
   if(h>24)l(tip,1,x-2,v-4,x+1,v-5)
 }
}
function flowers(s,x,y,n){
 const {pick,rect:r,line:l,dot:d,color:c}=s
 for(let i=0;i<n;i++){
  const u=x+pick(-10,10),v=y+pick(-4,4),t=pick(0,3)
  l(c(L,S),1,u,v,u-1,v+3)
  r(c([F,P,Y,U][t],[O,P,Y,F][t]),u-1,v,3);d(t%2?F:Y,u,v-1)
 }
}
function cherry(s,x,y,q){
 const {ellipse:e,poly:p,rect:r,line:l,pick,color:c}=s
 const h=34
 l(K,6,x,y,x+q*4,y-h*.55,x+q,y-h)
 l(B,2,x-1,y,x+q*3,y-h*.55,x+q,y-h)
 for(const [u,w] of [[19,-24],[13,-34],[-12,-30],[3,-40],[24,-36]]){
  const a=x+u*q,b=y+w
  l(K,3,x+q*3,y-14,x+q*u*.8,y+w*.7,a,b)
  l(B,1,x+q*4,y-14,x+q*u*.8,y+w*.7,a,b)
 }
 for(const [u,w,a] of [[14,-25,9],[-5,-29,15],[26,-33,10],[4,-38,13],[17,-42,11],[-10,-43,11]]){
  const xx=x+u*q,yy=y+w+pick(-3,4)
  e(c(V,B),xx,yy,a+1,a*.65+1);e(c(U,R),xx-1,yy-2,a,a*.55)
  for(let i=0;i<18;i++){
   const d=pick(-a+2,a-2),v=pick(-Math.round(a*.54),1)
   e(v< -2?P:c(U,R),xx+d,yy+v,pick(1,4),pick(1,3))
   if(v<-3)r(c(F,Y),xx+d,yy+v-1,pick(1,3))
  }
 }
 for(let i=0;i<35;i++)r(c(P,Y),x+q*pick(2,46),y-pick(5,37),pick(1,3))
}
function cottage(s,x,y,w){
 const {color:c,rect:r,poly:p,line:l}=s
 const h=Math.floor(w*.65)
 r(S,x-w,y-h,w*2,h);r(c(Y,O),x-w+1,y-h+1,w*2-2,h-1)
 r(B,x+1,y-h,w-1,h);r(K,x-3,y-5,4,5)
 p(K,x-w-3,y-h,x-5,y-h-8,x+w-3,y-h-8,x+w+3,y-h)
 p(R,x-w-2,y-h-1,x-5,y-h-7,x+w-4,y-h-7,x+w+1,y-h-1)
 l(O,1,x-w-1,y-h-1,x-5,y-h-7,x+w-5,y-h-7)
 r(B,x+w-5,y-h-10,3,6)
 for(const u of [-7,4,8]){r(S,x+u,y-5,3,4);r(F,x+u,y-4,2,2)}
}
function mill(s,x,y){
 const {rect:r,poly:p,line:l,ellipse:e,variant:v}=s
 p(S,x-8,y,x-5,y-20,x+5,y-20,x+8,y)
 p(F,x-6,y,x-4,y-19,x+3,y-19,x+4,y)
 p(I,x+4,y,x+3,y-19,x+5,y-15,x+7,y)
 p(B,x-7,y-18,x,y-25,x+7,y-18)
 l(R,1,x-6,y-19,x,y-25,x+5,y-19)
 r(S,x-3,y-5,4,5);r(O,x-2,y-4,2,3);r(S,x-3,y-12,3,3)
 for(let i=0;i<4;i++){
  const k=Math.PI*(i*.5+.09+v*.038),u=Math.cos(k),d=Math.sin(k)
  const a=x+u*14,b=y-18+14*d
  l(K,2,x,y-18,a,b)
  p(Y,x+u*5,y-18+d*5,x+u*5-d*3,y-18+d*5+u*3,a-d*3,b+u*3,a,b)
  l(B,1,x,y-18,a,b)
 }
 e(K,x,y-18,2);e(Y,x,y-18,1)
}
function bridge(s,x,y){
 const {rect:r,ellipse:e,line:l,color:c,pick}=s
 for(let i=0;i<4;i++){
  const xx=x+15*i
  for(let t=-7;t<=7;t++){
   const h=11-Math.round(7*Math.sqrt(Math.max(0,1-(t/7)**2)))
   r(S,xx+t,y,1,h);r(c(U,O),xx+t,y+h-2,1,1)
  }
  r(K,xx-8,y-2,2,15);r(B,xx-8,y-1,1,13)
 }
 r(B,x-9,y-1,63,2);r(Y,x-9,y-2,63)
 for(let i=0;i<5;i++){const u=x-8+15*i;r(K,u,y-6,1,6);e(O,u,y-6,2);e(Y,u,y-7,1)}
}
export function banks(s){
 const {layer,seed,color:c,pick,rect:r,line:l,ellipse:e,horizon:h,poly:p,layout:j}=s
 layer('shore');seed(70)
 const land=c([L,B,L,N][j],[N,S,B,S][j])
 const b=pick(19,32)
 p(land,0,h-6,b-11,h+1,b+13,h+4,b+23,h+9,b+12,h+10,b+34,h+14,0,h+14)
 p(land,192,h-10,175,h-4,159,h-3,136,h+4,146,h+5,118,h+11,192,h+14)
 l(c(G,O),1,0,h-6,b-11,h+1,b+13,h+4,b+23,h+9)
 l(c(G,R),1,189,h-9,175,h-4,159,h-3,136,h+4)
 for(let i=0;i<32;i++)r(i%2?c(G,P):c(A,O),pick(1,49)+(i%4>1?133:0),h+pick(3,13),pick(2,6))
 if(j===0){
  layer('structures');cottage(s,pick(144,157),h+2,10)
 }
 if(j===2){
  layer('structures');mill(s,pick(149,161),h-3);cottage(s,176,h-1,8)
 }
 if(j===3){
  layer('structures');bridge(s,pick(105,125),h-2);cottage(s,164,h-7,10)
 }
 layer('trees')
 if(j===0||j===3){
  for(let i=0;i<11;i++){
   pine(s,pick(3,35),h+pick(0,6),pick(10,24))
   if(i<4)pine(s,pick(166,188),h+pick(-2,4),pick(11,19))
  }
  for(const [x,n,m] of [[5,31,58],[16,23,37],[182,29,43],[190,27,49]])pine(s,x,h+9,pick(n,m),1)
 }
 if(j===1){
  for(const x of [6,14,34,171,185]){
   const u=h+9
   l(N,3,x,u,x+2,u-pick(5,13))
   for(const d of [-1,1]){l(L,2,x+1,u-4,x+4*d,u-6,x+4*d,u-9);r(G,x+4*d,u-9,1,3)}
  }
 }
 if(j===2)cherry(s,pick(5,12),h+11,1)
 layer('shore')
 const bank=c([L,O,G,A][j],[B,R,R,V][j])
 r(land,0,88,192,14)
 for(let i=0;i<44;i++){
  const x=pick(0,192),y=pick(87,92)
  e(i%3===0?land:bank,x,y,pick(4,16),pick(1,4))
 }
 for(let i=0;i<44;i++){
  const x=pick(1,190),y=pick(88,93)
  r(c(G,O),x,y,pick(2,6))
 }
 for(let i=0;i<4;i++)flowers(s,pick(9,178),90,pick(4,9))
 if(j===3){
  layer('structures')
  for(const x of [11,24,165,179]){
   const y=pick(67,78)
   r(K,x-1,y+3,3,20);r(S,x,y+4,1,18)
   e(R,x,y,4,5);e(O,x-1,y,3,4);e(Y,x-1,y-1,2,3)
   r(K,x-3,y-5,7);r(B,x-3,y+5,7);r(Y,x,y+6,1,3)
  }
 }
}
export function road(s){
 const {layer,seed,color:c,pick,rect:r,ellipse:e,poly:p,dot:d,line:l,layout:j}=s
 seed(80);layer('path')
 const [far,road,under,shine]=c([[L,Y,O,F],[B,O,R,Y],[L,Y,O,F],[S,U,V,I]][j],[[B,O,R,Y],[S,R,B,O],[V,O,R,P],[S,V,S,U]][j])
 r(far,0,94,192,34)
 r(under,0,95,192,28);r(road,0,98,192,22)
 for(let i=0;i<22;i++){
  const x=pick(0,191)
  r(shine,x,pick(96,98),pick(3,13));r(under,x,pick(98,100),pick(2,8))
 }
 r(road,0,101,192,7)
 for(let i=0;i<30;i++){
  const t=pick(0,1)?pick(109,113):pick(116,119)
  const x=pick(0,181)
  r(i%3?under:shine,x,t,pick(2,11))
 }
 for(let x=64;x<129;x++)for(let y=102;y<107;y++)if(s.pixels[y*192+x]!==road)throw Error('Invalid support')
 layer('foreground')
 r(c(N,S),0,123,192,5)
 for(let k=0;k<50;k++){
  const x=pick(1,191),y=pick(122,126)
  p(c(L,B),x-7,y+3,x-1,y,x+2,y,x+10,y+4,x+10,128,x-7,128)
  r(c(G,R),x,y,pick(3,11))
 }
 for(const x of [5,9,19,34,153,165,178,185]){
  const y=pick(117,123)
  for(let j=0;j<4;j++){
   const w=pick(-5,6),h=pick(3,8)
   p(c(N,S),x-4,y+5,x+w,y-h,x+2,y+4)
   l(c(G,R),1,x-1,y+1,x+w,y-h)
  }
  flowers(s,x,y,5)
 }
}
