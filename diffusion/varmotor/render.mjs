import {surface} from './surface.mjs'
import * as kit from '../varmotion/costume.mjs'
import {draw as pose} from '../varskeleton/index.mjs'
// A standalone reference. Organic artists supply their own callbacks instead.
const art=Object.fromEntries(Object.entries(kit).map(([key,callback])=>[key,(s,...args)=>callback({...s,
 part:(name,...offset)=>s.part(name==='trim'?'seam':name,...offset)},...args)]))
export function draw(row){return pose(row,art,surface)}
