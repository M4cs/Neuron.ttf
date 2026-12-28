import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P,stream} from '../designstudy/ink.mjs'
import {layout} from '../designstudy/layout.mjs'
import {plan} from './split.mjs'

const tones={
  red:[B,R,O,Y],golden:[B,O,Y,F],blue:[N,A,C,I],purple:[S,V,U,P],
  silver:[S,N,I,F],rose:[B,R,P,F],green:[N,L,G,Y],bronze:[B,R,O,F]
}
export const legacy=actor=>['robot','fox','toad'].includes(actor)
export function motion(row) {
  const {actor,action,design,color}=row
  const car=action==='driving', keys=action==='playing keys'
  const info=plan.actors[actor], variant=[...info.train,...info.test].indexOf(design)
  // Reuse pose choices independent of the new head and body drawings.
  const movement=car?'reading':keys?'playing guitar':action
  const original=legacy(actor)
  const base=layout({...row,action:movement,...(original?{}:{actor:'fox',design:'ember'})})
  const rng=stream(row.seed,41), {pick,int}=rng
  const b={...base,...row,car,keys,ink:tones[color],pose:plan.poses[action]}
  if (!original) {
    b.kind=variant
    b.eye=pick([C,Y,G,O])
    if (actor==='rabbit') b.hy=Math.max(20-b.cy,b.hy)
    if (actor==='owl') b.hx-=1
  }
  if (car || keys) {
    b.book=false; b.fly=false; b.music=keys; b.fish=false
    b.cx=car?int(51,56):int(51,62)
    b.cy=car?int(41,43):int(39,42)
    b.lean=car?-3:-2
    b.hx=b.lean-1+b.posture
    b.hy=int(-20,-19)
    if (actor==='rabbit') b.hy=Math.max(20-b.cy,b.hy)
    b.floor=b.cy+(car?17:13)
    b.mood=car?'focused':'joyful'
    if (car) {
      b.props=['convertible','steering wheel']
      b.bodyPaint=pick([[B,R,O,Y],[N,A,C,I],[S,V,U,P],[B,O,Y,F]])
      b.wheel=[-19+b.posture,-10]
      const d=pick([-2,-1,1,2])
      b.hands=[[b.wheel[0]-5,b.wheel[1]-d],[b.wheel[0]+5,b.wheel[1]+d]]
      b.gesture=d>0?'turning left':'turning right'
      b.hood=pick(['coupe','roadster'])
    } else {
      b.props=['electric keyboard','keyboard stand']
      b.hands=[[-22+int(-3,2),-3],[-7+int(-3,2),-3]]
      b.gesture=pick(['chord','melody'])
      b.bodyPaint=pick([[B,R,O,Y],[N,A,C,I],[S,V,U,P]])
    }
  }
  return b
}
const surfaces={
  'cherry pond':['by a cherry blossom pond','over a cherry blossom pond'],
  'pine lake':['beside a pine forest lake','over a pine forest lake'],
  harbor:['in a quiet harbor','above the lighthouse'],
  canal:['beside a city canal','over a city canal']
}
const periods={sunset:'at sunset',moonlight:'in the moonlight',daylight:'on a sunny day',dawn:'at dawn'}
export function describe(row,b,anchors,geo) {
  const {facing,pose,outfit,props,gesture,mood}=b
  const verb=b.car?'driving a car':b.keys?'playing keys':row.action
  const prompt='a '+row.color+' '+row.actor+' '+verb
  const caption=prompt+' '+surfaces[row.setting][+b.fly]+' '+periods[row.light]
  const hidden=b.car?['hip','nearFoot','farFoot']:[]
  // Labels only. No further RNG calls, pixel samples or geometry traces.
  const paint=b.bodyPaint?String([R,A,V,O].indexOf(b.bodyPaint[1])):'none'
  const carPaint=b.car?paint:'none', keyboardPaint=b.keys?paint:'none'
  const steering=b.car?b.hands[1][1]-b.wheel[1]:0
  const keySpan=b.keys?b.hands[1][0]-b.hands[0][0]:0
  const {posture,bounce,tailLift,eye:eyeColor,scarf,trim}=b
  return {...row,facing,pose,outfit,props,gesture,mood,prompt,caption,anchors,...geo,hidden,
    carPaint,keyboardPaint,hood:b.hood||'none',steering,keySpan,posture,bounce,tailLift,eyeColor,scarf,trim}
}
