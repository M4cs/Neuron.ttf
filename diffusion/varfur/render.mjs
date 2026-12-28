import {animal,equipment} from './geometry.mjs'
import * as art from './coat.mjs'
import {draw as skeleton,surface} from '../varskeleton/index.mjs'
import {backdrop} from '../varmotion/equipment.mjs'
import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P} from '../designstudy/ink.mjs'
export function draw(row){
 const z=animal(row)
 if(z.four||z.sleep){
  const low=surface(),high=surface()
  if(z.sleep)backdrop(low,z)
  else if(row.action==='running'){
    const x=Math.min(72,Math.max(z.a.farFoot[0],z.a.nearFoot[0])+4)
    const dust=low.part('dust')
    for(const [u,y,r] of [[x,56,1.55],[x+3,54,1.9],[x+8,55,1.3],[x+11,52,.7]]){
      dust.e(O,u,y,r);dust.e(Y,u-.45,y-.4,r*.78)
    }
    const g=low.part('streak')
    for(const [u,v,w] of [[69,14,8],[71,18,15],[75,42,9]]){
     g.hair(I,u,v+z.j%3,u+w,v+z.j%3)
     g.d(z.f.hi??F,u+w+2,v+z.j%3)
    }
  }else{
    const g=low.part('shadow')
    g.e(S,47,57,19-z.j%3,1.3);g.e(K,47,57,12-z.j%3,.95)
    g.hair(Y,28,57,33,57);g.hair(I,66,57,69,57)
  }
  art.tail(low,z);art.leg(low,z,'far');art.shoe(low,z,'far')
  art.limb(low,z,'far');art.hand(low,z,'far')
  if(z.sleep){
   art.leg(low,z,'near');art.shoe(low,z,'near')
  }
  art.body(low,z)
  if(!z.sleep){art.leg(low,z,'near');art.shoe(low,z,'near')}
  art.collar(high,z);art.limb(high,z,'near');art.hand(high,z,'near')
  return {back:low.idx,front:high.idx,backParts:low.parts,frontParts:high.parts,anchors:z.a}
 }
 const callbacks={}
 for(const [k,fn] of Object.entries(art))callbacks[k]=(s,b,side)=>fn(s,z,side)
 const result=skeleton(equipment(row),callbacks)
 result.anchors=z.a
 return result
}
