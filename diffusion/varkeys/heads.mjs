import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P} from './surface.mjs'
function ears(s,b){
 const {cat,hx,hy,dark,mid,fur,shine,rim,tuck}=b
 const g=s.part('ear',hx,hy)
 for(const q of [-1,1]){
  const t=q<0?1:-1
  const x=q*(cat==='curl'?12:cat==='sable'?11:9)
  const y={marmalade:-12,lynx:-13,cloudcoat:-11,domino:-12,sable:-14,curl:-7}[cat]+(q<0?1:0)
  if(cat==='curl'){
   g.fill(fur,q*4,-7,q*10,-9,x,-6,x,-2,q*7,-4)
   g.l(P,2,q*6,-7,q*9,-7,q*10,-5)
   g.hair(shine,q*6,-8,q*9,-8,q*11,-6)
  }else{
   g.fill(cat==='domino'||cat==='sable'?dark:mid,q*2,-5,x,y,q*10,-1)
   g.p(B,q*5,-5,x+t,y+3,q*9,-2);g.p(P,q*6,-5,x+t,y+4,q*8,-3)
   g.hair(rim,q*4,-7,x,y+.5,q*10,-2)
   if(cat==='lynx'){g.l(K,1,x,y,x+q,-15);g.hair(K,x,y+1,x+2*q,-14)}
   if(cat==='cloudcoat'){g.e(F,q*8,-5,1.4);g.e(shine,q*9,-4,1.2)}
  }
 }
}
function expression(s,b){
 const {cat,hx,hy,gesture,pitch,tuck,dark,fur,mid,shine}=b
 const g=s.part('head',hx,hy)
 g.e(F,-6,4,3.4,2.2);g.e(F,-3,4,3.5,2.5)
 if(pitch===-2&&!tuck){
  g.e(K,-4,5,1.65,1.85);g.e(P,-4,5.75,1.1,.6)
 }else g.hair(K,-7,4,-6,4.7,-5,4,-4,4.7,-2,4)
 g.p(K,-6,2,-4,2,-5,3);g.hair(P,-6,2,-4.5,2)
 for(const q of [-1,1])for(let j=0;j<3;j++){
  const x=q<0?-8:.5,y=3.2+j*.85
  g.hair(q<0?K:F,x,y,x+q*(j===1?5:4),y+(j-1)*1.4)
 }
 const e=s.part('eye',hx,hy)
 for(const x of [-7,0]){
  const far=x<0,u=far?1.6:2.4
  if(tuck&&pitch<=0){
   e.l(K,1,x-u,0,x,-1,x+u,0)
   e.hair(K,x-u,.5,x,.5,x+u,-.5)
   e.hair(dark,x-1,-2.5,x+1,-2.5)
  }else{
   e.e(K,x,0,u+.45,3);e.e(F,x,0,u,2.3)
   e.e(cat==='lynx'||cat==='cloudcoat'?O:A,x-.4,.25,u-.15,2)
   e.e(K,x-.5,pitch*.2,u-.5,1.65);e.pin(F,x-1,-1);if(!far)e.pin(I,x+.8,1)
   if(pitch===2)e.l(K,1,x-u,-1,x+u,-2)
   else e.hair(dark,x-1,-3.5,x+1,-3.5,x+1.5,-3)
  }
 }
}
export function head(s,b){
 const {cat,hx,hy,dark,mid,fur,shine,rim}=b
 ears(s,b)
 const g=s.part('head',hx,hy)
 const rx=cat==='sable'?9:cat==='cloudcoat'?11:10
 if(cat==='lynx'){
  g.fill(mid,-10,-3,-6,-6,3,-7,10,-4,11,0,13,1,10,3,12,4,6,7,5,9,-4,8,-10,5,-12,1,-10,0)
  g.p(F,-8,3,-3,5,7,1,11,1,8,3,10,4,5,6,4,8,-2,7)
  g.p(fur,-9,-3,-5,-5,2,-6,9,-3,10,0,6,2,-8,3)
  for(const [x,y] of [[4,-3],[7,-2],[5,-1],[8,0],[6,1]])g.e(dark,x,y,.8)
  g.p(K,2,-6,0,-3,-2,-6)
 }else if(cat==='cloudcoat'){
  const lobes=[[-8,-1,3],[-5,-4,3],[0,-5,3],[5,-4,3],[9,-1,3],[10,3,3],[7,6,3],[3,7,3],[-1,7,3],[-6,5,3],[-9,3,3]]
  for(const [x,y,r] of lobes)g.e(K,x,y,r+1)
  g.e(mid,0,1,9,8)
  for(const [x,y,r] of lobes){g.e(shine,x,y,r);g.e(F,x-1,y-1,r*.6)}
  g.e(fur,-1,0,8.7,6.3);g.e(shine,-3,-2,2,3);g.e(mid,5,2,3,2)
  g.e(shine,7,-4,2);g.e(F,6,-4,1.15);g.pin(Y,8,-3)
 }else{
  g.oval(mid,0,0,rx,cat==='curl'?8.5:7.5)
  g.e(fur,-1,-1,rx-1,6.5);g.e(shine,-3,0,6.5,5.7)
  g.e(fur,-3,0,6.3,4.7)
  g.e(F,-4,5,5,2.5)
  if(cat==='marmalade'){
   for(let i=-5;i<=3;i+=4)g.p(dark,i-1,-6,i+1,-6,i,-4+(i===-1?1:0))
   g.p(dark,9,-2,5,-1,9,0);g.p(dark,9,2,5,2,8,4);g.p(shine,-4,-3,-2,2,-5,3)
  }else if(cat==='domino'){
   g.e(F,-4,1,6,6);g.p(K,-4,-6,3,-6,8,-3,9,0,5,3,-1,4,-3,0)
   g.e(S,2,-1,4,3);g.e(K,1,0,3,3)
   g.fill(K,0,-8,2,-11,6,-12,8,-8,10,-8,10,-7,0,-6)
   g.l(R,1,1,-9,7,-10);g.pin(Y,7,-9)
  }else if(cat==='sable'){
   g.p(dark,-9,-2,-5,-4,-3,-2,2,-4,5,-2,1,3,-3,6,-7,5,-9,2)
   g.hair(shine,2,-5,6,-3,8,0)
  }else{
   g.e(P,4,3,2,1.3);g.e(P,-9,3,1.4,1)
   g.l(mid,1,1,-6,4,-5,5,-4);g.l(mid,1,5,-5,7,-3)
  }
 }
 expression(s,b)
}
