// Replay the original character, prop, and world programs at the planned
// semantic controls. This is a scoring control only. No source images,
// model outputs, or source test-row IDs are consulted here.
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
import assert from 'node:assert/strict'
import {plane,stream,B,R,O,Y,F,N,A,C,I,S,V,U,P} from '../designstudy/ink.mjs'
import {plane as high} from '../detailstudy/draw.mjs'
import {motion,describe} from '../caststudy/motion.mjs'
import {setting} from '../designstudy/shores.mjs'
import {platform} from '../caststudy/instruments.mjs'
import {figure} from '../caststudy/figures.mjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const records=JSON.parse(fs.readFileSync('mapping.json'))
const paint=[[B,R,O,Y],[N,A,C,I],[S,V,U,P],[B,O,Y,F]]
const outputs=['replay-1.u8','replay-2.u8','roles-1.u8','roles-2.u8','replay.jsonl'].map(n=>fs.openSync(n,'w'))
const pickSeed=(start,i)=>(start+Math.imul(0x9e3779b9,i))>>>0
const skySeeds=new Map()
function sky(t) {
  const signature=[t.setting,t.light,t.horizon,t.sunX,t.sunY].join('/')
  if (skySeeds.has(signature)) return skySeeds.get(signature)
  for(let i=0;i<1000000;i++) {
    const seed=pickSeed(810104,i)
    const {int}=stream(seed,1)
    if (int(34,40)!==t.horizon)continue
    const x=t.setting==='cherry pond'?int(21,34):int(13,38)
    const y=t.light==='daylight'?int(7,15):t.light==='moonlight'?int(7,17):int(14,21)
    if (x===t.sunX && y===t.sunY) {skySeeds.set(signature,seed);return seed}
  }
  throw Error('Unable to produce '+signature)
}
const motions=new Map()
function plan(r) {
  const t=r.tags,signature=r.case*16+r.tape%16
  if (motions.has(signature))return motions.get(signature)
  const {actor,action,design,color,light,setting}=t
  for(let i=0;i<100000;i++) {
    const seed=pickSeed(0xcd0097+signature*1000,i)
    const row={actor,design,action,setting,light,color,seed,variant:1}
    const b=motion(row)
    if (b.lean!==t.neckX||b.hands[0][0]!==t.reach||b.gesture!==t.gesture||
        b.posture!==t.posture||b.bounce!==t.bounce) continue
    if (b.car && b.hands[1][1]-b.wheel[1]!==t.steering) continue
    if (b.keys && b.hands[1][0]-b.hands[0][0]!==t.keySpan) continue
    if (b.fly && b.props[0]!==t.wings)continue
    b.floor+=t.hipY-b.cy
    b.cx=t.hipX;b.cy=t.hipY
    if (b.actor==='rabbit')b.hy=Math.max(20-b.cy,b.hy)
    if (b.car) {b.hood=t.hood;b.bodyPaint=paint[Number(t.carPaint)]}
    if (b.keys)b.bodyPaint=paint[Number(t.keyboardPaint)]
    b.facing=r.facing
    b.eye=t.eyeColor
    for(const key of ['trim','outfit','tailLift','scarf'])b[key]=t[key]
    const result={b,row}
    motions.set(signature,result)
    return result
  }
  throw Error('Unable to produce '+signature)
}
function draw(r,s) {
  const {b,row}=plan(r),surface=s===1?plane():high()
  const worldSeed=sky(r.tags)
  const env={...b,seed:worldSeed}
  const geo=setting(surface,env,(b.car||b.keys)?{...b,pose:'airborne'}:b)
  if (b.car||b.keys) platform(surface,b)
  figure(surface,b)
  if (b.facing==='right') surface.reflect()
  const d=describe(row,b,surface.anchors,geo)
  const {hip,neck,farGrip}=d.anchors
  const adapt=x=>b.facing==='left'?x:95-x
  const tags={...d,wings:b.fly?b.props[0]:'none',neckX:adapt(neck[0])-adapt(hip[0]),neckY:neck[1]-hip[1],
              hipX:adapt(hip[0]),hipY:hip[1],reach:adapt(farGrip[0])-adapt(hip[0]),
              sunX:adapt(d.sun[0]),sunY:d.sun[1]}
  for (const key of Object.keys(r.tags)) assert.equal(tags[key],r.tags[key],key+' in case '+r.case+' seed '+r.tape)
  assert.equal(d.facing,r.facing)
  const img=s===1?surface.img:surface.pixels
  for(const [name,xy] of Object.entries(d.anchors)){
    const [x,y]=xy
    assert(x>=0&&x<96&&y>=0&&y<64,name+' outside image')
    if (['eye','nearGrip','farGrip'].includes(name))
      for(let u=0;u<s;u++)for(let v=0;v<s;v++)assert.equal(surface.seg[(s*y+u)*96*s+s*x+v],1)
  }
  fs.writeSync(outputs[s-1],img)
  fs.writeSync(outputs[s+1],surface.seg)
  return {...d,case:r.case,tape:r.tape,worldSeed}
}
for(const r of records) {
  const a=draw(r,1)
  assert.deepEqual(a,draw(r,2))
  fs.writeSync(outputs[4],JSON.stringify(a)+'\n')
}
for(const fd of outputs)fs.closeSync(fd)
console.log('Verified',records.length,'pairs',motions.size,'foreground slots',skySeeds.size,'worlds')
