import {plane} from '../detailstudy/draw.mjs'
import {motion} from './motion.mjs'
import {portrait} from './heads.mjs'
import {tail,leg,body,arm,hand} from './body.mjs'
import {prop,light,grip} from './props.mjs'
import {roles} from './split.mjs'
import {canvasFor} from './canvas.mjs'

// World-space anchors always remain on the 96 × 64 grid, including mirrored frames.
export function draw(row,stage){
 const b=motion({...row,canvas:canvasFor(row)}),s=plane()
 s.pixels.fill(16)
 light(s,b)
 tail(s,b)
 leg(s,b,0);leg(s,b,1)
 arm(s,b,0)
 body(s,b)
 portrait(s,b)
 arm(s,b,1)
 s.anchors.face=[b.hx,b.hy]
 if(!b.eating)s.anchors.mouth=b.mouth.slice()
 prop(s,b)
 if(stage)stage('beforeHands',s)
 hand(s,b,0);hand(s,b,1)
 grip(s,b)
 if(row.facing==='right')s.reflect()
 const mask=Buffer.allocUnsafe(s.seg.length)
 for(let i=0;i<s.seg.length;i++)mask[i]=roles[s.seg[i]]
 const {lean,bend,lift,stride,reach,coat,ink}=b
 const details={...row,canvas:b.canvas,lean,bend,lift,stride,reach,coat,ink,anchors:s.anchors}
 return {idx:s.pixels,parts:s.seg,mask,anchors:s.anchors,details}
}
