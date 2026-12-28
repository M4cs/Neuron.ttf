import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P,head,eyes,brow,nose,grin,ear,lock} from './ink.mjs'
function mane(g,zebra){
 const {j,dark,base,lit,hi,pick,tag,p,l}=g
 const back=zebra?pick(17,20,17,19):pick(18,22,20,19)
 const outer=zebra?K:pick(S,N,K,B),inner=zebra?S:pick(B,I,S,Y)
 tag('mane')
 p(outer,-6,-13,0,-19,6,-21,5,-17,13,-17,back,-12,back-3,-11,back+3,-5,back,-4,
   back+4,6,back+1,5,back+1,15,back-4,12,back-5,17,8,11,3,6)
 p(inner,1,-14,4,-18,5,-15,11,-15,back-1,-8,back-5,-9,back,-1,back-4,-2,back+1,9,12,5,12,10,8,4)
 if(zebra){
  for(let z=0;z<5;z++){
   const x=10+z*2,y=-15+z*4
   p(K,x-3,y+2,x+4,y-6,x+4,y+3,x-2,y+6);l(I,1,x+1,y+1,x+3,y-2)
  }
 }else{
  l(lit,1,10,-14,16,-7,13,-8,17,-1)
  l(hi,1,14,1,17,7,16,6,16,10)
 }
}
function longHead(g,zebra){
 const {j,p,l,d,e,tag,pick,base,dark,lit,hi}=g
 const w=zebra?pick(14,15,13,14):pick(16,15,16,15),x=zebra?pick(-13,-14,-12,-15):pick(-14,-16,-13,-17)
 mane(g,zebra)
 ear(g,-1,8,-13,pick(13,11,17,12),pick(-24,-23,-27,-25),5.5,P)
 ear(g,1,9,-12,pick(14,16,12,17),pick(-25,-26,-27,-24),6,j===2?O:P)
 head(g,w,15,-1,-1)
 tag('muzzle')
 p(dark,-13,-4,-6,-6,7,1,5,11,-5,17,x-3,17,x-8,12,x-6,4)
 p(base,-13,-4,-3,-5,7,3,2,11,-6,15,x-5,15,x-7,8)
 p(lit,-12,-4,-4,-3,3,3,0,10,-8,13,x-4,11,x-5,6)
 tag('coat')
 if(zebra){
  const stripes=j===3?I:K
  p(stripes,-8,-14,-3,-14,-6,-5,x,6,x-2,5,-9,-5)
  p(stripes,2,-14,6,-14,2,-5,-8,9,-8,4,0,-6)
  p(stripes,11,-11,15,-9,13,-5,9,-2,6,-6)
  for(let a=0;a<3;a++)p(stripes,15-a,1+4*a,14-a,4+4*a,7-a,6+3*a,3-a,4+3*a)
  for(let a=0;a<3;a++)l(j===3?F:I,1,12-a,1+a*4,9-a,4+a*4)
  if(j===2)for(let a=0;a<3;a++)l(S,1,-14-a*2,1+a*2,-10-a*2,6+a*2)
 }else if(j!==2){
  const patch=j===0?F:j===1?I:Y
  p(patch,-9,-11,-4,-14,0,-10,-3,-5,-4,0,x+4,7,x-1,7,-8,-3)
 }else{
  p(O,-12,-4,-7,-7,-4,-5,-7,-3);p(B,-5,7,5,5,2,10,x+5,13)
 }
 tag('muzzle')
 const noseShade=zebra?S:pick(B,N,S,O)
 e(K,x,10,10,7);e(noseShade,x,9.5,9,6.5);e(zebra?N:j===3?Y:P,x-2,8,6,4)
 l(zebra?I:F,1,x-5,5,x-2,4,x+2,5)
 tag('nose');g.at('nose',x,9);e(K,x-4,8,2,2);d(zebra?C:R,x-3,8)
 e(K,x+3,9,1.5,2);d(zebra?C:R,x+3,9)
 tag('mouth');l(K,1,x-5,13,x-3,14,x+4,13,x+7,11);l(I,1,x-2,14,x+3,14)
 eyes(g,-12,3.5,j===2?4.2:4.8,5.45,zebra?A:j===0?A:B)
 brow(g,4,-8,zebra?K:dark,j===1?1:-1)
 tag('mane')
 const hair=zebra?K:pick(S,N,K,Y)
 if(j===2)lock(g,-3,-15,zebra?F:B)
 else{
  p(hair,-16,-8,-9,-17,1,-19,9,-14,1,-11,-4,-8,-4,-11,-11,-7,-9,-11)
  l(zebra?I:j===0?R:F,1,-10,-13,-5,-16,2,-16,-2,-14)
 }
}
export function horse(g){longHead(g,false)}
export function zebra(g){longHead(g,true)}
export function giraffe(g){
 const {j,p,l,d,e,tag,pick,dark,base,lit,hi}=g
 for(const s of [-1,1]){
   const x=pick(10,8,11,9)*s,h=pick(-24,-21,-25,-23)
   tag('horn')
   l(dark,5,x*.6,-12,x,h);l(lit,3,x*.6,-12,x,h)
   e(B,x,h,3.5,3.5);e(R,x-1,h-1,2,1.5);d(Y,x-2,h-2)
   tag('ear')
   const y=pick(-18,-14,-17,-20)
   p(dark,s*11,-10,s*17,y+2,s*24,y,s*20,-8,s*16,-6,s*12,-7)
   p(lit,s*12,-10,s*17,y+3,s*22,y+2,s*19,-9,s*15,-7)
   p(j===1?Y:P,s*15,-10,s*21,y+4,s*18,-9)
 }
 head(g,j===2?14.5:16,16,-1)
 tag('mane');p(B,12,-10,18,-8,15,-7,18,-3,16,-3,19,2,16,1,19,8,11,11)
 tag('coat')
 const spots=j===1?S:B
 for(const [x,y,r] of [[-11,-9,3],[2,-12,4],[12,-5,3],[12,4,3],[7,10,4],[2,16,2]]){
  const w=r+(j===2?-1:0)
  p(spots,x-w,y-1,x-1,y-w,x+w,y-w*.5,x+w-1,y+w,x-w,y+w*.5)
 }
 lock(g,-4,-15,j===2?Y:B,j===0?1:-1)
 tag('muzzle')
 const x=pick(-8,-10,-7,-9)
 p(lit,-10,-4,-5,-3,2,7,1,12,x-6,11,x-6,4)
 e(dark,x,11,12,7);e(F,x,10,11,6);e(Y,x-1,9,9,4)
 tag('nose');g.at('nose',x,9)
 for(const t of [-5,3]){e(B,x+t,9,1.7,2);l(B,1,x+t-1,7,x+t+1,8)}
 grin(g,x,13,j===2?1:0)
 eyes(g,-10.5,4,j===1?4.2:4.7,5.5,j===2?B:A)
 brow(g,4,-8,dark,1)
 if(g.row.sleeping)return
 tag('eye');l(K,1,7,-4,10,-5,11,-7);l(K,1,8,-3,11,-4,12,-5)
}
function antlers(g,s){
 const {tag,l,p,j,pick}=g
 tag('horn')
 const x=pick(19,14,20,17),y=pick(-27,-20,-28,-22)
 const col=j===2?N:B,glint=j===2?I:Y
 l(col,4,9*s,-12,12*s,-19,x*s,-21,(x+1)*s,y)
 l(glint,1,8*s,-15,12*s,-20,(x-1)*s,-22,x*s,y)
 if(j===0||j===2){
  l(col,3,13*s,-20,9*s,-23,9*s,y+2)
  l(glint,1,12*s,-20,9*s,-23,9*s,y+2)
  l(col,3,x*s,y+4,(x+5)*s,y+3,(x+7)*s,y)
  l(glint,1,x*s,y+4,(x+5)*s,y+2)
 }
 if(j===2){l(N,3,(x-2)*s,-20,(x-5)*s,-25,(x-5)*s,-27);l(I,1,(x-3)*s,-21,(x-5)*s,-26)}
}
export function deer(g){
 const {j,e,p,l,d,tag,pick,dark,base,lit,hi}=g
 for(const s of [-1,1]){
  if(j===0||j===2)antlers(g,s)
  const u=pick(24,21,25,24),v=pick(-13,-19,-15,-18)
  tag('ear')
  p(dark,10*s,-11,(u-3)*s,v,u*s,v-1,(u-2)*s,-7,(u-7)*s,-4,12*s,-5)
  p(lit,11*s,-10,(u-1)*s,v+1,(u-4)*s,-7,(u-8)*s,-5)
  p(P,14*s,-9,(u-3)*s,v+3,(u-6)*s,-7)
 }
 head(g,pick(16,17,17,15),16,-1)
 tag('coat')
 for(const s of [-1,1]){
   p(F,s*14,3,s*11,4,s*4,6,s*2,12,s*10,10,s*15,6)
   for(const [u,v,r] of [[13,-6,1],[10,-10,1],[8,-7,.5],[13,-2,.8]])e(F,u*s,v,r)
 }
 p(j===2?N:base,-7,-12,-4,-15,0,-11,-4,-7)
 if(j===3||j===1)lock(g,-2,-14,j===1?Y:O,-1)
 tag('muzzle');e(F,-5,10,10,6);e(j===2?I:Y,-7,7,7,4)
 nose(g,-8,7,4,3);l(K,1,-8,10,-8,12);grin(g,-7,12,j===1?1:2)
 eyes(g,-11,4,j===1?5:4.7,5.7,pick(B,A,N,B))
 brow(g,5,-9,dark,j===2?1:0)
 if(g.row.sleeping)return
 tag('eye');l(K,1,7,-4,10,-5,12,-7)
}
