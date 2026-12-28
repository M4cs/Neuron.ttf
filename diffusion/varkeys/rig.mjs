import {splitFor} from './plan.mjs'
import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P} from './surface.mjs'
const shapes={upright:[8,34,9,46],synth:[9,32,11,46],grand:[7,34,10,46],organ:[9,35,8,47],toy:[12,36,14,48],celesta:[8,33,9,46]}
export function rig(r){
 if(splitFor(r.cat,r.instrument)!==r.split)throw Error('Invalid split')
 const tx=Math.max(-2,Math.min(2,r.cx-57)),ty=Math.max(-2,Math.min(2,r.cy-40))
 const [x0,k0,ll,rr]=shapes[r.instrument],x=x0+tx,k=k0+ty,z=49+tx,fl=r.floor
 const tuck=r.gesture==='tucked',h=62+tx+Math.round((r.lean+7)/3),v=40+ty
 const hx=h+r.lean+(tuck?-2:1)+r.pitch/2,hy=Math.max(18,19+ty+(tuck?2:0)+r.pitch/2)
 const fx=x+2*(10+r.reach/2),nx=x+2*(15+r.reach/2+r.bend/2)
 const toes=52+tx+r.bend/2
 const a={face:[hx,hy],eye:[hx,hy],nose:[hx-5,hy+3],neck:[hx+1,hy+7],hip:[h,v],
  farEar:[hx-8,hy-10],nearEar:[hx+8,hy-10],seat:[h,v+3],
  nearShoulder:[hx+5,hy+9],farShoulder:[hx-4,hy+8],
  farElbow:[fx+10+r.reach,k-5+r.bend+(tuck?2:-3)],
  nearElbow:[nx+9+r.bend,k-2+r.pitch+(tuck?3:-2)],
  farGrip:[fx,k+1],nearGrip:[nx,k+1],farKey:[fx,k+4],nearKey:[nx,k+4],
  farKnee:[h-9,v],nearKnee:[h-6,v+1],farFoot:[h-5,fl-4],nearFoot:[toes,fl-3],
  nearPeg:[toes,fl-1],farPeg:[h-5,fl-2],frontContact:[ll+tx,fl],rearContact:[rr+tx,fl],
  frontAxle:[x,k+3],rearAxle:[z,k+3],handlebar:[Math.round((x+z)/2),k+2]}
 const [dark,mid,fur,shine]={golden:[B,R,O,Y],blue:[N,A,C,I],purple:[S,V,U,P],silver:[S,A,I,F]}[r.color]
 const [low,caseTone,lit]=[[B,R,O],[N,A,C],[S,V,U],[S,B,P]][r.paint]
 const rim={dawn:Y,daylight:F,sunset:O,moonlight:I}[r.light]
 const anchors=Object.fromEntries(Object.entries(a).map(([q,[x,y]])=>[q,[r.facing==='right'?95-x:x,y]]))
 return {...r,tx,ty,x,z,k,fl,h,v,hx,hy,fx,nx,tuck,a,anchors,dark,mid,fur,shine,low,caseTone,lit,rim}
}
