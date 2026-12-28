import assert from 'node:assert/strict'
import {plane} from '../designstudy/ink.mjs'
import {plane as high} from '../detailstudy/draw.mjs'
import {examples,plan,id,roles} from '../scenestudy/split.mjs'
import {motion} from '../scenestudy/motion.mjs'
import {world} from '../scenestudy/world.mjs'
import {actor} from '../scenestudy/figure.mjs'
export function compile(row) {
 const commands=[],b=motion(row),stages={}
 const proxy={brush:(tag,x=0,y=0)=>{
  const g={}
  for(const name of ['l','d','e','p','fill','oval','stroke','sparkle','r','mark'])
    g[name]=(...args)=>commands.push({name,x,y,tag,args})
  return g
 }}
 world(proxy,b);stages.start=commands.length
 actor(proxy,b,k=>{stages[k]=commands.length})
 const cases=[commands]
 const shift=7+((row.seed>>>7)%3)
 cases.push(commands.map(q=>(q.tag===id.arm||q.tag===id.hand)?{...q,x:q.x-shift,y:q.y-shift+2}:q))
 // Draw the handle, spoke or rod after the palms.
 const above=q=>q.tag===id.controls||q.tag===id.rod
 cases.push([...commands.filter(q=>!above(q)),...commands.filter(above)])
 // Reverse one depth relation without obscuring the hands. A door behind
 // both legs, a motorcycle's far foot above its engine, or the dock across
 // the angler's dangling legs. Shapes, positions and paints are identical.
 if(b.car){
  const legs=q=>q.tag===id.leg||q.tag===id.foot
  cases.push([...commands.filter(q=>!legs(q)),...commands.filter(legs)])
 }else if(b.bike) {
  const {start,farLeg,beforeLeg}=stages
  cases.push([...commands.slice(0,start),...commands.slice(farLeg,beforeLeg),...commands.slice(start,farLeg),...commands.slice(beforeLeg)])
 }else{
  const front=q=>q.tag===id.foreground
  cases.push([...commands.filter(q=>!front(q)),...commands.filter(front)])
 }
 assert(cases.every(v=>v.length===commands.length))
 return cases
}
export function draw(commands,row,s) {
 const surface=s===1?plane():high(),cache=new Map()
 for(const op of commands) {
  const key=((op.tag*512+op.y)*512+op.x)
  let g=cache.get(key)
  if(!g){g=surface.brush(op.tag,op.x,op.y);cache.set(key,g)}
  g[op.name](...op.args)
 }
 if(row.facing==='right')surface.reflect()
 return {img:s===1?surface.img:surface.pixels,parts:surface.seg,anchors:surface.anchors}
}
