import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P} from './ink.mjs'
export function distant(s){
 const {layer,seed,color:c,pick,poly:p,line:l,rect:r}=s
 layer('distant');seed(6)
 const horizon=[73,75,74,72][s.layout]+pick(-3,4)
 s.horizon=horizon
 for(let i=0;i<10;i++){
  const x=i*26+pick(-18,8),y=horizon-pick(15,25),w=pick(21,42)
  const a=c(i%2?U:C,i%2?V:R),z=c(i%2?V:A,i%2?B:V)
  p(a,x-w,horizon,x-9,y+5,x,y,x+7,y+4,x+w,horizon)
  p(z,x-6,y+9,x,y,x+7,y+4,x+w,horizon,x+8,horizon,x+13,y+15)
  l(c(I,P),1,x-9,y+5,x,y,x+4,y+3)
 }
 for(let i=0;i<5;i++){
  const x=i*43+pick(-12,16),y=horizon-pick(4,12)
  p(c(A,V),x-32,horizon,x-10,y,x+8,y+1,x+34,horizon)
  r(c(I,O),x,y+1,pick(4,9))
 }
}
function summit(s,x,y,w,h){
 const {color:c,poly:p,line:l,rect:r,pick}=s
 const slope=Math.round(w*.55),ice=c(F,Y),snow=c(I,P),rock=c(N,S),sun=c(A,V)
 p(rock,x-w,h,x-slope,y+13,x-12,y+10,x-8,y+4,x,y,x+8,y+6,x+16,y+9,x+slope,y+17,x+w,h)
 p(sun,x-w,h,x-slope,y+13,x-10,y+9,x,y,x-2,y+17,x-13,y+29,x-16,y+27,x-23,h)
 p(c(C,U),x-15,h,x-5,y+20,x+3,y+15,x+6,y+21,x+17,h,x+3,h)
 p(snow,x-slope,y+13,x-12,y+10,x-8,y+4,x,y,x+12,y+7,x+16,y+9,x+slope,y+17,x+16,y+14,x+8,y+22,x+6,y+15,x+1,y+24,x-4,y+14,x-15,y+21,x-12,y+14)
 p(ice,x-13,y+10,x,y,x+5,y+4,x-1,y+4,x-9,y+14,x-15,y+17)
 p(ice,x+3,y+8,x+12,y+7,x+17,y+12,x+10,y+10,x+12,y+15)
 l(snow,2,x-w+4,h-3,x-19,y+18,x-12,y+14)
 for(let n=0;n<12;n++){
  const k=pick(-14,18),d=pick(18,31)
  l(k>0?rock:sun,1,x+k,y+d,x+k+pick(-5,5),y+d+pick(2,5))
 }
}
function alpine(s){
 const {color:c,layer,seed,pick,poly:p,line:l}=s
 layer('cliffs');seed(51)
 const h=s.horizon
 const left=pick(11,31),right=pick(154,180)
 summit(s,left+36,pick(43,52),43,h)
 summit(s,right-29,pick(43,50),48,h)
 summit(s,left,pick(23,36),59,h)
 summit(s,right,pick(28,39),54,h)
 p(c(N,S),-1,52,17,54,23,60,42,62,63,h-4,80,h,-1,h)
 p(c(L,B),0,62,21,60,40,h-7,56,h-6,73,h,0,h)
 l(c(G,O),1,6,61,21,60,40,h-7,56,h-6)
 p(c(L,S),192,50,175,53,167,57,156,57,131,h-3,105,h,192,h)
 l(c(G,P),2,179,53,167,57,156,57,131,h-3)
}
function mesa(s,x,y,w,h){
 const {color:c,pick,rect:r,poly:p,line:l}=s
 p(B,x-w-19,h,x-w-6,y+20,x-w-2,y+17,x-w,y+3,x-w+4,y,x+w-3,y,x+w,y+4,x+w+1,y+20,x+w+12,h)
 p(c(R,V),x-w-14,h,x-w-4,y+18,x-w,y+3,x-w+4,y,x+3,y,x+7,y+14,x+3,y+22,x+4,h)
 p(c(O,R),x-w+3,y,x+w-3,y,x+w,y+4,x+w-8,y+5,x+w-8,y+12,x+w-16,y+13,x+w-14,y+6,x-w,y+4)
 for(let t=0;t<15;t++){
  const dx=pick(-w+1,w-2),dy=pick(5,Math.max(6,h-y-2))
  r(dx>0?c(B,S):c(O,R),x+dx,y+dy,pick(1,4),Math.min(h-y-dy,pick(3,10)))
 }
 r(c(Y,O),x-w+3,y,2*w-4,2);r(c(L,B),x-w+4,y-2,2*w-8,2)
 l(c(Y,O),1,x-w,y+14,x-3,y+15,x+1,y+14,x+w-2,y+16)
}
function canyon(s){
 const {layer,seed,color:c,pick,rect:r,poly:p,line:l}=s
 layer('cliffs');seed(50)
 const h=s.horizon
 mesa(s,pick(30,47),pick(42,54),15,h)
 mesa(s,pick(138,152),pick(45,54),17,h)
 mesa(s,pick(7,24),pick(24,37),23,h)
 mesa(s,pick(174,192),pick(23,41),24,h)
 p(S,0,h-17,38,h-16,74,h,0,h)
 p(c(N,S),192,h-18,163,h-17,138,h-8,111,h,192,h)
 for(const [x,w] of [[9,24],[36,10],[145,13],[169,26]]){
  const y=h-pick(10,19)
  r(c(L,B),x,y,w,5);r(c(G,O),x-1,y,w+2,2)
 }
}
function rolling(s){
 const {layer,seed,color:c,pick,ellipse:e,rect:r,poly:p,line:l}=s
 layer('cliffs');seed(52)
 const h=s.horizon
 for(const [i,x] of [18,176,44,135,-11,201].entries()){
  const col=c([V,V,A,A,L,L][i],[V,B,R,B,V,V][i])
  const y=h-pick(12,29)+Math.floor(i/2)*4
  e(col,x,h+5,61,h+5-y)
  for(let j=0;j<17;j++){
   const a=pick(-48,48),b=Math.floor((h+5-y)*Math.sqrt(1-(a/61)**2))
   r(c(i<4?C:G,i<4?P:O),x+a,h+6-b+pick(0,5),pick(3,9))
  }
 }
 p(c(G,O),108,h,142,h-10,176,h-15,192,h-16,192,h)
 p(c(L,B),192,h-11,163,h-11,139,h-5,130,h,192,h)
}
function fjord(s){
 const {layer,seed,color:c,rect:r,pick,poly:p,line:l}=s
 layer('cliffs');seed(53)
 const h=s.horizon
 for(const [i,x] of [44,140,24,174,7,193].entries()){
  const y=pick(42,54)-Math.floor(i/2)*8,w=pick(11,19)
  const wall=c(i<2?A:N,i<2?V:S)
  p(wall,x-w,h,x-w+3,y+14,x-7,y+2,x+1,y-2,x+9,y+2,x+w-2,y+15,x+w+6,h)
  p(c(L,V),x-w,h,x-7,y+3,x,y,x-6,y+21,x+5,y+16,x,h)
  p(c(G,R),x-7,y+5,x-4,y+1,x+1,y-2,x+9,y+2,x+11,y+10,x+5,y+4,x+1,y+6,x-1,y+1)
  l(c(C,P),1,x-w+3,h-2,x-9,y+16,x-5,y+9)
  for(let k=0;k<10;k++)r(i%2?S:wall,x+pick(-8,8),y+pick(8,13),1,pick(2,11))
 }
}
export function mountains(s){[alpine,canyon,rolling,fjord][s.layout](s)}
function waterfall(s,x,y,w){
 const {horizon:h,rect:r,color:c,pick,ellipse:e,line:l}=s
 r(c(N,S),x-3,y+1,w+6,h-y+1)
 for(let j=0;j<w;j++){
  r([A,C,I,F][Math.floor(j*4/w)],x+j,y,1,h-y+4)
  r(I,x+j,y+pick(1,7),1,pick(4,9))
  r(C,x+j,y+pick(7,16),1,pick(2,6))
 }
 r(F,x-1,y,w+2,2)
 for(let j=0;j<8;j++)e(j%2?I:F,x+pick(-4,w+3),h+2+pick(-2,2),pick(2,5),pick(1,3))
 r(F,x-6,h+6,w+12)
}
export function water(s){
 const {layer,seed,color:c,pick,rect:r,line:l,horizon:h,pixels}=s
 layer('water');seed(68)
 const lake=c([C,A,N],[U,V,S])
 const saved=Buffer.from(pixels)
 r(lake[0],0,h,192,40)
 r(lake[1],0,h+6,192,30)
 r(lake[2],0,h+14,192,20)
 for(let j=h;j<h+17;j++){
  for(let i=0;i<192;){
   const x=pick(-3,4),w=pick(1,10)
   if(pick(0,8)>2+(j-h)*.18){
     const q=saved[(h-1-Math.floor((j-h)*1.4))*192+Math.max(0,Math.min(191,i+x))]
     r(q,i,j,w)
   }
   i+=w
  }
 }
 for(let n=0;n<76;n++){
  const y=pick(0,18),x=pick(2,181)
  r(c(n%3?C:I,n%3?U:P),x,h+y,pick(2,10))
 }
 const sun=s.sun[0]
 for(let n=0;n<13;n++){
  const k=pick(-n-2,n+2)
  r(n%3?Y:F,sun+k-4,h+n,pick(2,9))
 }
 l(c(I,Y),1,7,h,130,h,183,h)
 if(s.layout===1){
   waterfall(s,pick(15,25),pick(37,43),pick(7,12));waterfall(s,pick(156,168),pick(49,56),5)
 }else if(s.layout===3)waterfall(s,pick(22,32),pick(42,53),3)
}
