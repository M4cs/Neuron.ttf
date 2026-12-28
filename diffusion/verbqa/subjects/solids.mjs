// Geometry studies in enamel, glass, brushed metal and stone. Each material
// has one seven-value ramp and a small number of bold reflection clusters.
import {sprite} from './pixels.mjs'
const amber='201326 572336 994030 d36c28 f0a237 fbd36a fff0c4'
const cobalt='151329 262457 284b92 2e84ce 4bc6ed 9ae9f2 fff5cf'
const jade='181529 19334e 195961 218779 4ac7a0 a1e6a8 fff4c3'
const lilac='1d152d 392751 594273 7c5eac b079e3 f7b7e3 fff2d1'
const ruby='241327 5a1833 931e3e c9313b e95a4d ff9c69 ffe4ac'
const brick='22182b 593444 9f5347 c3775d e8a372 f7cf91 fff4c5'
const brass='1b1229 543145 925135 d88a32 f0b44d f9da81 fff5c7'
const cast=(v,thresholds)=>2+thresholds.filter(k=>v>k).length

sprite('cube|solid cube|block cube|cubic block|geometric cube|3d cube',amber,'artstudio',g=>{
 const {p,l,r}=g
 p(1,2,21,38,1,44,1,81,20,81,62,45,82,39,82,2,63)
 p(3,43,42,79,23,79,61,44,80)
 p(4,45,43,77,26,77,29,45,46)
 p(2,45,74,76,58,78,28,79,61,45,79)
 p(2,74,36,76,35,76,56,74,57)
 p(4,4,23,41,43,41,79,4,62)
 p(5,5,25,39,43,39,65,33,65,9,54,5,50)
 p(6,5,24,39,42,39,45,8,30,8,42,5,40)
 p(6,5,21,40,3,43,3,78,21,42,40)
 p(5,49,37,74,22,44,6,44,4,78,21,78,22)
 p(7,6,21,39,4,44,4,49,7,41,7,15,20,28,28,20,28)
 l(7,2,26,32,42,40,51,35)
 r(6,41,43,42,74);r(7,41,42,42,51)
 r(3,5,58,6,61);l(5,1,9,62,34,75)
})
sprite('sphere|solid sphere|glass sphere|smooth sphere|spherical shape|glossy sphere|3d sphere',cobalt,'labbench',g=>{
 const {d,p,e,edge}=g
 for(let y=0;y<84;y++)for(let x=0;x<84;x++){
   const u=(x-41.5)/39.8,v=(y-41.5)/39.8,w=1-u*u-v*v
   if(w<0)continue
   const z=Math.sqrt(w),a=-.54*u-.64*v+.54*z
   let k=cast(a,[-.24,.055,.47,.83,.995])
   if(v>.41&&w<.29)k=3
   if(v>.62&&w<.19)k=4
   if(u>.70&&v>-.4&&v<.33&&w<.12)k=5
   if(u<-.55&&v<.16&&w<.08)k=6
   if(w<.026)k=2
   d(k,x,y)
 }
 p(7,15,30,16,24,23,16,30,13,34,13,33,18,27,20,21,26,18,32)
 e(7,34,25,4,3);e(6,12,39,1.8,4.2)
 p(5,55,72,63,67,69,60,70,61,66,68,61,72)
 edge()
})
sprite('cone|cone|cones|solid cone|geometric cone|conical shape|3d cone',jade,'museum',g=>{
 const {d,p,edge,l}=g
 for(let y=2;y<=81;y++){
   const t=(y-2)/68
   for(let x=2;x<=81;x++){
     const u=(x-41.5)/39.6
     if((y<=70?Math.abs(u)>t:u*u+((y-70)/11.5)**2>1)||!t)continue
     const v=u/Math.min(t,1),z=Math.sqrt(Math.max(0,1-v*v))
     let k=cast(-.84*v+.45*z-.09*t,[-.44,.04,.48,.746,.936])
     if(v>.86&&v<.96)k=3
     if(v<-.91&&t<.77)k=7
     if(y>70&&u*u+((y-70)/11.5)**2>.73)k=Math.max(2,k-1)
     d(k,x,y)
   }
 }
 p(7,40,4,42,3,40,12,18,62,16,63)
 l(6,1,9,71,12,75,22,78)
 edge(1,2)
})
sprite('cylinder|cylinder|cylinders|solid cylinder|geometric cylinder|cylindrical shape|3d cylinder',lilac,'workshop',g=>{
 const {d,e,l,p,edge}=g
 for(let x=11;x<=72;x++){
  const u=(x-41.5)/31
  const bottom=Math.round(70+11*Math.sqrt(1-u*u))
  for(let y=13;y<=bottom;y++){
   let k=u<-.93?3:u<-.73?5:u<-.58?6:u<-.17?5:u<.28?4:u<.57?3:u<.88?2:4
   if(y>bottom-4)k=Math.max(2,k-1)
   if(y<36&&u<-.62&&u>-.69)k=7
   if(y>64&&u>.88)k=3
   d(k,x,y)
  }
 }
 e(7,41.5,13,31,11.6);e(5,41.5,12,30.5,9.3)
 p(6,13,12,16,9,23,6,38,4,53,5,31,12,24,18,18,16)
 l(7,2,15,10,24,6,33,5);l(6,1,54,19,63,16,67,13)
 l(5,1,17,76,28,79,34,79)
 edge(1,2)
})
sprite('square-pyramid|square pyramid|pyramid shape|solid pyramid|pyramid block|geometric pyramid|3d pyramid|polyhedral pyramid',brick,'ruins',g=>{
 const {l,p,edge}=g
 p(3,41,3,81,65,52,80,2,65)
 p(5,41,3,51,78,2,65)
 p(6,41,3,43,28,30,59,24,65,8,62)
 p(4,41,4,79,64,72,59,44,21)
 p(4,3,64,50,75,50,79,3,66)
 p(2,52,74,80,62,81,66,52,80)
 l(6,2,41,6,51,75)
 p(7,29,23,41,4,43,15,39,12,33,23)
 p(5,42,5,53,21,44,17)
 l(7,1,5,62,28,25);l(6,1,11,63,30,68)
 edge(1,2)
})
sprite('solid-heart|solid heart|carved heart|heart cutout|heart token|ruby heart|heart gem|beveled heart|3d heart',ruby,'treasurevault',g=>{
 const {p,e,l,edge}=g
 e(3,23,30,21.5,21.7);e(3,60,30,21.5,21.7)
 p(3,5,42,78,42,42,76)
 e(5,23,28,20.5,19);e(5,60,28,20.5,19)
 p(4,4,32,18,16,31,16,42,26,53,16,67,16,78,32,42,70)
 p(5,6,33,16,16,29,16,42,26,57,14,69,15,57,37,41,63)
 p(6,4,34,5,23,14,12,24,10,32,13,20,15,11,26,10,37)
 p(6,43,25,49,15,59,10,67,12,53,18,46,28)
 p(2,19,55,42,71,65,54,43,77,40,77)
 p(4,12,38,26,43,42,68,21,52)
 p(7,10,22,16,15,23,13,21,17,16,19,12,27)
 l(7,2,53,15,59,13,65,13);l(6,1,74,30,76,36,70,43)
 edge(1,2)
})
sprite('torus|torus|toroid|toroidal ring|solid torus|gold torus|metal torus|donut shape',brass,'treasurevault',g=>{
 const {d,edge}=g
 const turn=-.43,c=Math.cos(turn),s=Math.sin(turn)
 for(let y=0;y<84;y++)for(let x=0;x<84;x++){
  const a=x-41.5,b=y-41.5
  const q=a*c+b*s,r=(-a*s+b*c)/.69
  const radius=Math.hypot(q,r),t=(radius-27.2)/13.05
  if(Math.abs(t)>1)continue
  const z=Math.sqrt(1-t*t),u=t*q/radius,v=t*r/radius
  const sun=-.44*u-.78*v+.43*z
  let k=cast(sun,[-.35,-.07,.25,.62,.89])
  if(r<-4&&t<-.56)k=Math.min(k,3)
  if(r>5&&t>.89)k=4
  if(Math.abs(t)<.14&&q>14)k=5
  if(Math.abs(t+.28)<.13&&q>14)k=7
  if(z<.28&&r<0&&q<0)k=7
  d(k,x,y)
 }
 edge(1,2)
})
