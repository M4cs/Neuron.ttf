import {brush} from './ink.mjs'
import {file} from './plan.mjs'
import fs from 'node:fs'
const pack=['berries','fruit','greens','mains','sweets']
export const sources=pack.map(k=>k+'.mjs').filter(k=>fs.existsSync(file(k)))
const dishes={}
for(const k of sources)Object.assign(dishes,await import('./'+k))
const key=q=>q.noun.replaceAll('-','_')
export const ready=q=>key(q) in dishes
export function render(q){const g=brush(q);dishes[key(q)](g);return g.finish()}
