import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P} from './surface.mjs'
export function tail(s,b){
 const {h,v,cat,tuck,bend,pitch,fur,dark,mid,shine}=b
 const g=s.part('tail',h,v),t=tuck?5:-4,j=pitch+t,q=bend
 if(cat==='marmalade'){
  const path=[4,1,12,0,18,-3,21,-8,21,-17+j,18,-20+j,15,-20+j]
  g.stroke(mid,5,...path);g.l(fur,3,...path);g.l(shine,1,10,-1,17,-4,20,-10)
  for(const [x,y] of [[13,0],[18,-3],[21,-8],[21,-13+j]])g.e(dark,x,y,2.3,1.4)
  g.oval(F,15,-20+j,2.5);g.e(shine,15,-19+j,2,1)
 }else if(cat==='lynx'){
  g.fill(mid,4,1,12,2,18,-2,20,-7+q,19,-13+j,14,-9+q,13,-7,9,-6,4,-3)
  g.p(fur,8,-3,14,-5,18,-9+q,15,-3,11,0)
  g.p(K,14,-9+q,19,-13+j,20,-7+q,17,-5,17,-7)
  g.l(shine,1,8,-4,13,-6,15,-9+q)
 }else if(cat==='cloudcoat'){
  const path=[[6,0,4],[12,-2,5],[17,-6,6],[20,-13+t/2,6],[20,-19+t,5],[16,-22+t,4],[12,-20+t,3]]
  for(const [x,y,r] of path)g.e(K,x,y,r+1)
  for(const [x,y,r] of path)g.e(mid,x,y,r)
  for(const [x,y,r] of path){g.e(fur,x-1,y-1,r-1);g.e(shine,x-2,y-2,r/2)}
  g.l(F,2,12,-20+t,15,-23+t,18,-22+t)
 }else if(cat==='domino'){
  const path=[5,0,13,3,20,2,23,-1,23,-6+t/2,19,-10+t/2,14,-10+t/2]
  g.stroke(K,4,...path);g.l(S,2,...path);g.stroke(F,3,15,-10+t/2,12,-10+t/2,11,-8+t/2)
 }else if(cat==='sable'){
  const path=[4,1,7,6,16,9,21,8,24,4,24,-3,20,-9,20,-17+t,23,-21+t]
  g.stroke(dark,3,...path);g.l(fur,1,...path);g.oval(dark,23,-21+t,2)
 }else{
  const path=[5,0,17,1,22,-3,23,-10+t/2,20,-16+t/2,14,-17+t/2,10,-14+t/2,10,-10+t/2,13,-8+t/2,16,-10+t/2]
  g.stroke(mid,5,...path);g.l(fur,3,...path);g.l(shine,1,...path)
 }
}
export function legs(s,b){
 const {cat,a,fur,dark,mid,shine}=b
 for(const side of ['far','near']){
  const near=side==='near',[x,y]=a[side+'Foot'],[u,v]=a[side+'Knee']
  const l=s.part(side+'Leg')
  l.stroke(near?mid:dark,5,...a.hip,u,v,x+1,y-1)
  if(near){l.l(fur,3,...a.hip,u,v,x+1,y-1);l.l(shine,1,u-1,v,x,y-2)}
  const g=s.part(side+'Foot');g.oval(near?F:shine,x,y,3,1.7);g.hair(near?O:dark,x-1,y,x-1,y+1)
  if(cat==='domino')g.r(K,x-1,y,x+2,y)
 }
}
export function body(s,b){
 const {cat,h,v,hx,hy,a,fur,dark,mid,shine,tuck,rim}=b
 const coat={domino:K,cloudcoat:V,lynx:N,curl:B,marmalade:mid,sable:A}[cat]
 const g=s.part('torso')
 g.stroke(coat,11,h,v-3,hx+2,hy+9)
 g.oval(coat,h,v-3,6,5)
 g.p(cat==='domino'?S:fur,h-4,v-3,hx-1,hy+7,hx+5,hy+7,h+4,v-7,h+4,v-2,h+1,v)
 g.p(F,hx-4,hy+8,hx+1,hy+8,h-3,v-4,h-6,v-5)
 g.hair(shine,hx+7,hy+10,h+5,v-6,h+5,v-3)
 if(cat==='marmalade')for(let i=0;i<3;i++)g.p(dark,h+2,v-8+i*3,h+5,v-8+i*3,h+4,v-7+i*3)
 if(cat==='domino'||cat==='cloudcoat'||cat==='curl'){
  g.p(coat,hx+1,hy+9,hx+5,hy+10,h+6,v-2,h-2,v)
  g.hair(Y,hx+2,hy+10,h-1,v-5,h+1,v-2)
  g.pin(Y,h,v-4);g.pin(Y,h+2,v-3)
 }
 const d=s.part('neck',hx,hy)
 if(cat==='lynx'||cat==='sable'||cat==='curl'){
  d.stroke(cat==='lynx'?R:V,3,-3,8,3,9,6,8,11,11,15,10)
  d.l(Y,1,3,8,5,8,11,10,13,10)
 }else{
  d.fill(cat==='domino'?R:B,-5,8,-2,9,2,8,2,12,-2,11,-5,12);d.e(Y,-2,10,1.35)
 }
}
export function arms(s,b,side){
 const {cat,a,fur,dark,mid,shine}=b
 const near=side==='near',[x,y]=a[side+'Grip'],[u,v]=a[side+'Elbow'],[i,j]=a[side+'Shoulder']
 const sleeve={marmalade:fur,lynx:fur,cloudcoat:V,domino:S,sable:A,curl:R}[cat],trim=cat==='domino'||cat==='cloudcoat'
 const g=s.part(side+'Arm')
 const q=[i,j,u,v,x+1,y-1]
 g.stroke(near?sleeve:dark,near?4:3,...q)
 g.l(near?(trim?U:shine):mid,1,i,j-2,u,v-2,x+1,y-3)
 if(trim){g.l(F,4,x+3,y-2,x+2,y-2);g.pin(Y,x+3,y-1)}
 if(cat==='marmalade')g.l(dark,2,u,v-2,u+1,v)
}
export function paws(s,b){
 for(const side of ['far','near']){
  const [x,y]=b.a[side+'Grip'],g=s.part(side+'Hand',x,y)
  const d=s.part(side+'Key',x,y)
  d.r(side==='near'?C:Y,0,1,1,4)
  d.hair(side==='near'?I:F,0,2,1,2)
  d.r(side==='near'?A:O,0,4,1,4)
  const c=side==='near'?F:b.shine
  g.oval(c,.5,-.4,3,1.9);g.e(b.fur,1,-1,2,1);g.e(c,0,0,2.6,1.6)
  g.hair(b.dark,-1,.5,-1,1);g.hair(b.dark,1,.5,1,1)
 }
}
