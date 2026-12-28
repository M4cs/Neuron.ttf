// Measure actual new detail, distinguish it from a whole-cell recolor, and
// check that higher sampling density did not hide the interaction anchors.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {fileURLToPath} from 'node:url'
import {W,H} from './draw.mjs'
import {plan,examples} from '../designstudy/split.mjs'
import {render} from '../designstudy/render.mjs'

process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const check=process.argv.includes('--check')
const meta=JSON.parse(fs.readFileSync('out/manifest.json'))
const lines=fs.readFileSync('out/rows.jsonl','utf8')
assert.equal(createHash('sha256').update(lines).digest('hex'),meta.hashes['rows.jsonl'])
const rows=lines.trimEnd().split('\n').map(line=>JSON.parse(line))
const high=Buffer.alloc(W*H), mask=Buffer.alloc(W*H)
const imageFile=fs.openSync('out/scenes.u8','r'), maskFile=fs.openSync('out/masks.u8','r')
const highHash=createHash('sha256'), maskHash=createHash('sha256')
const lowHash=createHash('sha256'), lowMaskHash=createHash('sha256')
const contacts={}, issues={}, splits={}, actionStats={}, regionStats={}, whole={}
let minMixed=Infinity, minId=-1, maxMixed=0, maxId=-1, hiddenAnchors=0, contactCount=0
function problem(name,id) {
  const p=issues[name]??={n:0,ids:[]}
  p.n++
  if (p.ids.length<12) p.ids.push(id)
}
function summarize(t,v) {
  t.n=(t.n||0)+1
  for (const [k,value] of Object.entries(v)) t[k]=(t[k]||0)+value
}
const fraction=(num,den)=>den?Math.round(1e8*num/den)/1e8:null
function format(t) {
  return {...t,nonuniformCellRate:fraction(t.mixed,t.n*W*H/4),
    nearestColorError:fraction(t.different,t.n*W*H),
    oracleConstantError:fraction(t.irreducible,t.n*W*H),
    nearestLayerError:fraction(t.shifts,t.n*W*H),
    noLocalSourceRate:fraction(t.noLocal,t.n*W*H),
    noLocalAmongErrors:fraction(t.noLocal,t.different)}
}
function present([x,y],tag) {
  const k=Math.floor(y)*W+Math.floor(x)
  return mask[k]===tag && mask[k+1]===tag && mask[k+W]===tag && mask[k+W+1]===tag
}
function checkContact(row,part,limit) {
  const [x,y]=row.anchors[part]
  let dist=Infinity
  for (let j=Math.max(0,Math.ceil(y-limit*2)); j<=Math.min(H-1,y+limit*2); ++j)
    for (let i=Math.max(0,Math.ceil(x-limit*2)); i<=Math.min(W-1,x+limit*2); ++i)
      if (mask[j*W+i]===2) dist=Math.min(dist,Math.max(Math.abs(i-x),Math.abs(j-y))/2)
  const key=row.action+' '+part
  if (dist>limit) problem('No nearby prop for '+key,row.id)
  const item=contacts[key]??={n:0,min:Infinity,max:0,total:0}
  item.n++; item.min=Math.min(item.min,dist); item.max=Math.max(item.max,dist); item.total+=dist
  contactCount++
}
function checkVisibility(row,key,tag) {
  if (!present(row.anchors[key],tag)) {
    problem('Partial visibility at '+key+' in '+row.action,row.id)
    hiddenAnchors++
  }
}
// Number of errors of the best possible decoder constrained to one color
// for each 2 x 2 cell. The winning color is allowed to use ground truth.
function oracle(a,b,c,d) {
  if (a===b && b===c && c===d) return 0
  if ((a===b && (a===c || a===d)) || (c===d && (a===c || b===c))) return 1
  if (a===b || a===c || a===d || b===c || b===d || c===d) return 2
  return 3
}
const lw=W/2, lh=H/2
function neighborhood(low,x,y) {
  let bits=0
  for (let j=Math.max(0,y-1); j<=Math.min(lh-1,y+1); j++)
    for (let i=Math.max(0,x-1); i<=Math.min(lw-1,x+1); i++)
      bits|=1<<low[j*lw+i]
  return bits
}
const stores=plan.masks.map(()=>({cells:0,mixed:0,different:0,irreducible:0,noLocal:0,
  highCount:0,lowCount:0,intersection:0}))
for (const source of examples()) {
  const row=rows[source.id]
  assert.equal(row.id,source.id); assert.equal(row.split,source.split)
  assert.equal(fs.readSync(imageFile,high),W*H)
  assert.equal(fs.readSync(maskFile,mask),W*H)
  highHash.update(high); maskHash.update(mask)
  const {img:low,mask:nativeMask,details}=render(source)
  lowHash.update(low); lowMaskHash.update(nativeMask)
  for (const [key,[x,y]] of Object.entries(details.anchors))
    assert.deepEqual(row.anchors[key],[2*x+.5,2*y+.5])
  for (const key of ['nearGrip','farGrip','eye']) checkVisibility(row,key,1)
  if (row.action==='fishing') {
    for (const key of ['rodTip','float']) checkVisibility(row,key,2)
    if (row.anchors.float[1]<=row.horizon) problem('Float above water',row.id)
  }
  if (row.action==='flying') checkContact(row,'wingRoot',7)
  else for (const key of ['nearGrip','farGrip']) checkContact(row,key,5)
  let mixed=0,different=0,irreducible=0,shifts=0,noLocal=0,edge=0
  for (let y=0; y<lh; y++) for (let x=0; x<lw; x++) {
    const p=y*lw+x, k=2*(y*W+x), base=low[p], tag=nativeMask[p]
    const a=high[k], b=high[k+1], c=high[k+W], d=high[k+W+1]
    const ma=mask[k], mb=mask[k+1], mc=mask[k+W], md=mask[k+W+1]
    const changes=(base!==a)+(base!==b)+(base!==c)+(base!==d)
    const q=stores[tag]
    q.cells++
    if (changes) {
      const best=oracle(a,b,c,d)
      const bits=neighborhood(low,x,y)
      const absent=+!(bits&(1<<a))+!(bits&(1<<b))+!(bits&(1<<c))+!(bits&(1<<d))
      if (best) { mixed++; q.mixed++ }
      irreducible+=best; q.irreducible+=best
      different+=changes; q.different+=changes
      noLocal+=absent; q.noLocal+=absent
    }
    stores[ma].highCount++; stores[mb].highCount++
    stores[mc].highCount++; stores[md].highCount++
    const overlap=(ma===tag)+(mb===tag)+(mc===tag)+(md===tag)
    q.lowCount+=4; q.intersection+=overlap; shifts+=4-overlap
    if (y===0 || y===lh-1 || x===0 || x===lw-1) {
      if (ma===1 || mb===1 || mc===1 || md===1) edge|=1
      if (ma===2 || mb===2 || mc===2 || md===2) edge|=2
    }
  }
  if (edge&1) problem('Actor within first two border pixels',row.id)
  if (edge&2) problem('Prop within first two border pixels',row.id)
  if (mixed<minMixed) { minMixed=mixed; minId=row.id }
  if (mixed>maxMixed) { maxMixed=mixed; maxId=row.id }
  const sample={mixed,different,irreducible,shifts,noLocal}
  summarize(whole,sample)
  const latentSplit=row.split==='train' && row.actor==='fox' && row.color==='purple' && row.action==='flying'
    ?'test_color':row.split
  summarize(splits[latentSplit]??={},sample)
  summarize(actionStats[row.action]??={},sample)
}
fs.closeSync(imageFile); fs.closeSync(maskFile)
assert.equal(highHash.digest('hex'),meta.hashes['scenes.u8'])
assert.equal(maskHash.digest('hex'),meta.hashes['masks.u8'])
assert.equal(lowHash.digest('hex'),meta.reference['scenes.u8'])
assert.equal(lowMaskHash.digest('hex'),meta.reference['masks.u8'])
for (const item of Object.values(contacts)) {
  item.mean=fraction(item.total,item.n); delete item.total
}
stores.forEach((s,i)=>{
  regionStats[plan.masks[i]]={...s,nonuniformCellRate:fraction(s.mixed,s.cells),
    nearestColorError:fraction(s.different,4*s.cells),oracleConstantError:fraction(s.irreducible,4*s.cells),
    nearestMaskIoU:fraction(s.intersection,s.lowCount+s.highCount-s.intersection),
    noLocalSourceRate:fraction(s.noLocal,4*s.cells)}
})
const formatGroup=obj=>Object.fromEntries(Object.entries(obj).map(([key,item])=>[key,format(item)]))
const results={source:meta.hashes['scenes.u8'],reference:meta.reference['scenes.u8'],
  all:format(whole),latentSplit:formatGroup(splits),action:formatGroup(actionStats),
  regionsByNativeMask:regionStats,nonuniformRange:{minMixed,minId,maxMixed,maxId},
  contactCount,hiddenAnchors,contacts,issues}
if (check) assert.deepEqual(JSON.parse(fs.readFileSync('audit.json')),results)
else fs.writeFileSync('audit.json',JSON.stringify(results,null,2)+'\n')
console.log(results.all,results.nonuniformRange)
console.table(results.contacts); console.table(results.regionsByNativeMask)
console.log('Issues',issues)
