import {surface} from '../varcast/surface.mjs'
import {compose} from '../varcast/render.mjs'
import {rig} from './rig.mjs'
import * as rabbit from './body.mjs'
export function draw(record){return compose(surface(),rig(record),rabbit)}
