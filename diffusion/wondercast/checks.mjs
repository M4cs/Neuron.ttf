import {id,roles,plan} from './split.mjs'
export const targets={eating:['bowl','chopsticks'],pouring:['cup','pot'],holding:['crystal','crystal'],painting:['palette','brush']}
export const endpoints={
 eating:[['mouth','noodles','mouth'],['lift','noodles','chopsticks'],['rim','noodles','bowl']],
 pouring:[['spout','coffee','pot'],['cupLip','coffee','cup']],
 painting:[['brushTip','brush',['canvas','paint']],['easelFoot','easel'],['easelOuter','easel'],['easelCenter','easel']],
 holding:[['gemTip','crystal'],['gemCenter','crystal']]
}
export function checks(row,img,before){
 const {parts:p,anchors:a,idx,mask}=img,W=192,H=128
 const at=(k,r,fn)=>{
  const [x,y]=a[k],u=2*x,v=2*y
  let n=0
  for(let j=Math.max(0,v-r);j<=Math.min(H-1,v+r+1);j++){
   for(let i=Math.max(0,u-r);i<=Math.min(W-1,u+r+1);i++){
    n+=+fn(j*W+i,i,j)
   }
  }
  return n
 }
 const near=(k,r,name)=>at(k,r,i=>p[i]===id[name])
 const touch=(k,r,name,target)=>{
  const ids=[target].flat().map(t=>id[t])
  return at(k,r,i=>p[i]===id[name]&&(ids.includes(p[i-1])||ids.includes(p[i+1])||ids.includes(p[i-W])||ids.includes(p[i+W])))
 }
 let silhouette=0,prop=0,mixed=0,left=W,top=H,right=-1,bottom=-1
 const tests={},stats={}
 for(let j=0;j<p.length;j++){
  if(p[j]>=plan.parts.length||roles[p[j]]!==mask[j]||idx[j]>16||(idx[j]===16)!==(p[j]===0))throw Error('Bad masks at row '+row.id)
  const x=j%W,y=(j/W)|0
  if(!(x&1)&&!(y&1)&&(idx[j]!==idx[j+1]||idx[j]!==idx[j+W]||idx[j]!==idx[j+W+1]))mixed++
  if(mask[j]===0)continue
  if(mask[j]===1)silhouette++
  if(mask[j]===2)prop++
  if(x<left)left=x
  if(x>right)right=x
  if(y<top)top=y
  if(y>bottom)bottom=y
  if(x===0||x===W-1||y===0||y===H-1)tests['border '+plan.parts[p[j]]]=0
 }
 tests.eye=near('eye',0,'eye')
 for(const [i,side] of ['far','near'].entries()){
  const k=side+'Grip',target=targets[row.action][i],hand=side+'Hand',foot=side+'Foot'
  tests[hand]=near(k,1,hand)
  tests[foot]=near(foot,1,foot)
  tests[side+'Physical']=touch(k,10,hand,target)
  tests[side+'Depth']=at(k,8,(j,x,y)=>p[j]===id[hand]&&before[y*W+(row.facing==='right'?W-1-x:x)]===id[target])
 }
 for(const [k,name,target] of endpoints[row.action]){
  tests[k]=near(k,1,name)
  if(target)tests[k+'Contact']=touch(k,k==='rim'?12:6,name,target)
 }
 stats.actor=silhouette;stats.prop=prop;stats.mixed=mixed
 return {tests,stats,bounds:[left,top,right,bottom]}
}
