// Original mammal silhouettes share the equipment's hard points. The
// quadrupeds have an independent spine, paired wrists and hocks.
import {rig} from '../varskeleton/index.mjs'
import {equipmentColor} from './plan.mjs'
const K=0,S=1,V=2,U=3,B=4,R=5,O=6,Y=7,F=8,N=9,A=10,C=11,I=12,L=13,G=14,P=15
// Deep shadow, field, crown, edge and inner fur.
const palettes={
 white:[9,12,8,8,8],black:[0,1,9,12,8],brown:[1,4,5,6,7],golden:[4,6,7,8,8],red:[4,5,6,7,8],
 blue:[9,10,11,12,8],green:[9,13,14,7,8],purple:[1,2,3,15,8],pink:[4,15,7,8,8],silver:[1,10,12,8,8]
}
// Shoulder spread, haunch, wrist, hind limb, forepaw, toes, hock, lower belly.
const form={
 fox:[6.3,5.6,2.05,2.65,2.35,3.25,1.65,4.8],
 raccoon:[7.1,7.45,2.65,3.25,2.75,3.5,2.15,6.2],
 bear:[8.95,8.2,3.7,4.05,3.6,4.25,2.95,7.3],
 cat:[5.25,5.15,1.9,2.35,2.45,3,1.65,4.2],
 hare:[5.6,7,1.75,3.6,2.4,4.7,2.05,5],
 dog:[7.4,6,2.45,2.9,2.8,3.7,2.05,5.2],
 skunk:[6.6,7.2,2.55,3.1,2.7,3.7,1.9,5.8]
}
const floor={
 // Face, hip, forepaw pair and hind paw pair. Left-facing at 96 by 64.
 running:[
  [26,26,59,32,22,47,12,36,68,50,79,40],
  [32,26,57,31,46,48,26,54,55,54,44,46],
  [26,24,57,33,34,51,18,54,73,47,65,54],
  [30,26,58,30,40,54,46,43,49,46,69,52],
  [24,26,58,34,13,42,27,50,74,54,78,41],
  [28,26,60,32,18,54,41,50,71,44,58,52],
  [32,26,55,33,35,47,47,49,43,55,71,49]],
 jumping:[
  [26,18,58,24,16,24,11,30,71,36,80,28],
  [30,22,56,27,22,34,24,41,56,41,46,39],
  [24,20,54,24,12,32,20,38,74,37,66,44],
  [26,26,56,27,31,48,16,50,76,30,64,34],
  [30,18,59,32,21,35,14,22,72,45,66,51],
  [28,18,56,31,19,24,29,37,54,52,69,54],
  [26,26,57,25,17,49,27,54,63,39,74,39]]
}
const even=x=>2*Math.round(x*.5)
const mix=(x,y,k=.5)=>x+(y-x)*k
export const mid=(a,b,t=.5)=>[mix(a[0],b[0],t),mix(a[1],b[1],t)]
export function equipment(row){
 return {action:row.action,gesture:row.gesture,design:'ridge',color:equipmentColor(row.color),facing:'left'}
}
export function animal(row){
 const z=rig(equipment(row)),{a,action,j}=z
 z.kind=row.design
 const [dark,base,lit,edge,bib]=palettes[row.color]
 const [chest,haunch,wrist,thigh,paw,toes,hock,belly]=form[z.kind]
 z.f={dark,base,lit,edge,bib,chest,haunch,wrist,thigh,paw,toes,hock,belly}
 z.four=!!floor[action]
 let fx=Math.max(24,even(z.fx)),fy=Math.max(16,even(z.fy))
 let h=z.h,v=z.v
 if(z.four){
  let i,t,w,d,p,q,e,r
  ;[fx,fy,h,v,i,t,w,d,p,q,e,r]=floor[action][j]
  Object.assign(a,{farGrip:[i,t],nearGrip:[w,d],farFoot:[p,q],nearFoot:[e,r]})
  for(const side of ['far','near']){
   const near=side==='near'
   const [x,y]=a[side+'Grip'],[u,l]=a[side+'Foot']
   const [sx,sy]=[fx+(near?10:7),fy+9+(near?1:-1)]
   const advance=u<h-3
   a[side+'Shoulder']=[sx,sy]
   a[side+'Elbow']=[Math.round((x+sx)*.5+(x<sx?1:5)),Math.round((y+sy)*.5+(y-sy>9?-1:2))]
   a[side+'Knee']=[h+(advance?-9:-3)+(near?2:0),v+Math.round((l-v)*.32)+3]
   a[side+'Hock']=[Math.min(82,Math.max(h+1,Math.round((u+h)*.5)+5)),Math.round((l+v)*.5)+1]
  }
 }else if(z.sleep){
  h=fx+[24,20,27,23,28,21,21][j];v=fy+3
  a.farGrip=[fx-5,fy+10];a.nearGrip=[fx+1,fy+11]
  a.farShoulder=[fx+9,fy+4];a.nearShoulder=[fx+10,fy+7]
  a.farElbow=[fx-1,fy+8];a.nearElbow=[fx+8,fy+12]
  a.farKnee=[h-10,v+5];a.nearKnee=[h-5,v+4]
  a.farFoot=[h-14,v+8];a.nearFoot=[h-9,v+9]
 }else{
  const m=fx+Math.round((h-fx)*.2)
  a.nearShoulder=[m+Math.round(chest*.58),fy+10]
  a.farShoulder=[m-Math.round(chest*.58),fy+11]
  // Shorter forearms without losing foot, pedal or handle contacts.
  if(z.ride||action==='dancing'){
   for(const side of ['far','near']){
    const s=a[side+'Shoulder'],start=a[side+'Grip']
    const fraction=({bear:.78,hare:.76,cat:.87,fox:.92,raccoon:.83,dog:.9,skunk:.84})[z.kind]
    a[side+'Grip']=mid(s,start,fraction).map(Math.round)
    a[side+'Elbow']=mid(s,a[side+'Elbow'],fraction).map(Math.round)
   }
  }
 }
 if(action==='snowboarding'&&j===6){a.nearGrip[0]+=3;a.nearGrip[1]-=3}
 a.hip=[h,v];a.face=[fx,fy];a.neck=[fx,fy+9]
 const n=fy+9,m=z.four?fx+8:z.sleep?fx+10:fx+Math.round((h-fx)*.2)
 Object.assign(z,{fx,fy,h,v,m,n,anchors:a})
 return z
}
