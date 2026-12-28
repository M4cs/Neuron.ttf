import {plane} from '../designstudy/ink.mjs'
import {plane as high} from '../detailstudy/draw.mjs'
import {motion} from './motion.mjs'
import {world} from './world.mjs'
import {actor} from './figure.mjs'
import {roles,plan} from './split.mjs'
export function draw(row,scale=1,watch) {
 const b=motion(row),s=scale===1?plane():high()
 world(s,b);actor(s,b,watch)
 if (b.facing==='right')s.reflect()
 const img=scale===1?s.img:s.pixels
 const mask=Buffer.alloc(img.length)
 for(let i=0;i<mask.length;i++)mask[i]=roles[s.seg[i]]
 const {pose,gesture,outfit,horizon,steering,bounce,scarf,tailLift,eyeColor}=b
 const [x,y,r]=b.sun
 const info={...row,pose,gesture,outfit,steering,bounce,scarf,tailLift,eyeColor,posture:b.lean,pitch:b.pitch,
     trim:b.rim,glint:b.glint,bodyPaint:b.fish?'none':String(b.paint),carPaint:b.car?String(b.paint):'none',props:[row.object],
     garment:b.coat[1],tone:b.ink,gearTone:b.fish?[]:b.metal,viewAngle:b.height,
     hidden:b.car?['hip','nearFoot','farFoot']:b.bike?['farFoot']:[],
     anchors:s.anchors,sun:[b.facing==='left'?x:95-x,y,r],horizon}
 if(scale===2){
   const q=v=>2*v+.5
   info.anchors=Object.fromEntries(Object.entries(info.anchors).map(([k,xy])=>[k,xy.map(q)]))
   info.sun=[q(info.sun[0]),q(y),2*r]
   info.horizon=q(horizon)
 }
 return {img,mask,parts:s.seg,details:info}
}
