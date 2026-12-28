import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
import assert from 'node:assert/strict'
import {draw} from './render.mjs'
import {groups,id,digest,poses} from './plan.mjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const defaults={cx:55,cy:41,floor:59,color:'blue',paint:0,light:'sunset',facing:'left',view:'profile'}
function present(parts,anchor,key,r){
 const [x,y]=anchor
 const startX=Math.round(2*x+.5),startY=Math.round(2*y+.5)
 for(let j=-r;j<=r;j++)for(let i=-r;i<=r;i++)if(parts[(startY+j)*192+(startX+i)]===key)return true
 return false
}
function touching(parts,anchor,p1,p2){
 const [x,y]=anchor
 const startX=Math.round(2*x+.5),startY=Math.round(2*y+.5)
 for(let j=-10;j<=10;j++)for(let i=-10;i<=10;i++){
   const at=(startY+j)*192+(startX+i)
   if(parts[at]!==p1)continue
   if(parts[at-1]===p2||parts[at+1]===p2||parts[at-192]===p2||parts[at+192]===p2)return true
 }
 return false
}
const stats={},errors={},example={},sum={}
const started=Date.now()
for(const g of groups){
 const row={n:0,unique:0,masks:0,minArea:25000,maxArea:0,issues:{}},full=new Set(),masks=new Set(),mask=Buffer.alloc(24576)
 stats[g.toad+'/'+g.car]=row
 for(const m of poses){
  const state={...defaults,...g,...m}
  const {idx,parts,anchors,before}=draw(state,true)
  let clip=false,area=0
  for(let i=0;i<idx.length;i++){
    if((idx[i]===16)!==(parts[i]===0)||idx[i]>16)throw Error('Bad palette or mask')
    mask[i]=Number(parts[i]!==0)
    if(mask[i]&&(i<192||i>=24384||i%192===0||i%192===191))clip=true
    area+=mask[i]
  }
  row.n++;row.minArea=Math.min(row.minArea,area);row.maxArea=Math.max(row.maxArea,area)
  masks.add(digest(mask));full.add(digest(idx))
  function check(k,v){
    sum[k]=(sum[k]??0)+Number(v)
    if(v)return
    row.issues[k]=(row.issues[k]??0)+1;errors[k]=(errors[k]??0)+1
    if(!example[k])example[k]={...g,...m}
  }
  check('noBorder',!clip)
  check('eye',present(parts,anchors.eye,id.eye,3))
  check('leftTire',present(parts,anchors.frontContact,id.frontTire,2))
  check('rightTire',present(parts,anchors.rearContact,id.rearTire,2))
  for(const side of ['near','far']){
    const hand=id[side+'Hand'],grip=id[side+'Grip'],pt=anchors[side+'Grip']
    check(side+'Hand',present(parts,pt,hand,1))
    check(side+'Contact',touching(parts,pt,hand,grip))
  }
  check('hub',present(parts,anchors.handlebar,id.controls,2))
  check('hipHidden',present(parts,anchors.hip,id.door,0))
  check('driverHidden',!parts.includes(id.nearFoot)&&!parts.includes(id.farFoot)&&!parts.includes(id.nearLeg)&&!parts.includes(id.farLeg))
  check('screen',present(parts,anchors.windshield,id.windshieldFrame,2))
  let n=0
  for(let i=0;i<parts.length;i++)if(before[i]>0&&before[i]<15&&parts[i]===id.door)n++
  check('overlap',n>50)
  row.minOverlap=Math.min(row.minOverlap??n,n)
 }
 row.unique=full.size;row.masks=masks.size
}
const data={sum,errors,example,stats}
fs.writeFileSync('pilot/audit.json',JSON.stringify(data,null,2)+'\n')
console.log('ms',Date.now()-started,'passing',sum,'fails',errors)
console.log('min unique images and masks',Math.min(...Object.values(stats).map(v=>v.unique)),Math.min(...Object.values(stats).map(v=>v.masks)))
