import {plane} from '../designstudy/ink.mjs'
import {plane as detailed} from '../detailstudy/draw.mjs'
import {setting} from '../designstudy/shores.mjs'
import {motion,describe} from './motion.mjs'
import {platform} from './instruments.mjs'
import {figure} from './figures.mjs'

export function render(row,scale=1,watch) {
  const b=motion(row), surface=scale===1?plane():detailed()
  // Suppress the original water jetty when a road or stage replaces it.
  const geo=setting(surface,b,(b.car||b.keys)?{...b,pose:'airborne'}:b)
  if(b.car||b.keys) platform(surface,b)
  figure(surface,b,watch)
  if(b.facing==='right') surface.reflect()
  const details=describe(row,b,surface.anchors,geo)
  if(scale===2) {
    const shift=x=>2*x+.5
    details.anchors=Object.fromEntries(Object.entries(details.anchors).map(([k,xy])=>[k,xy.map(shift)]))
    details.sun=[shift(details.sun[0]),shift(details.sun[1]),2*details.sun[2]]
    details.horizon=shift(details.horizon)
  }
  return {img:scale===1?surface.img:surface.pixels,mask:surface.seg,details}
}
