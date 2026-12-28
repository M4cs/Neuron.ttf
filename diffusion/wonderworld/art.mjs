import {create} from './ink.mjs'
import {village} from './village.mjs'
import {tokyo} from './tokyo.mjs'
import {reef} from './reef.mjs'
import {space} from './space.mjs'
import {citadel} from './citadel.mjs'
import {lake} from './lake.mjs'
import {harbor} from './harbor.mjs'
export function draw(row,scale=2){
 const g=create(row,scale)
 const fn=[space,village,tokyo,reef,citadel,lake,harbor][row.world]
 if(!fn)throw Error('Unknown world '+row.world)
 fn(g)
 return g
}
