import {surface} from './surface.mjs'
import {rig} from './rig.mjs'
import {bench,piano} from './instruments.mjs'
import {tail,legs,body,arms,paws} from './cats.mjs'
import {head} from './heads.mjs'
export function draw(r){
 const b=rig(r),s=surface()
 tail(s,b);bench(s,b);legs(s,b)
 piano(s,b);arms(s,b,'far');body(s,b);arms(s,b,'near');head(s,b);paws(s,b)
 if(b.facing==='right')s.reflect()
 return {idx:s.idx,parts:s.parts,anchors:b.anchors}
}
