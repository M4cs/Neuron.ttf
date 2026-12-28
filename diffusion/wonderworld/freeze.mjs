import {readFileSync,existsSync,writeFileSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
import {createHash} from 'node:crypto'
import {worlds,row} from './scene.mjs'
import {palette,parts,depth} from './ink.mjs'
import assert from 'node:assert/strict'
const groups=worlds.map(([name,prop,lights,layouts],world)=>({
    name,world,prop,lights,layouts:layouts.map((name,layout)=>{
        const q=row(world,layout)
        return {layout,name,source:q.source,split:q.split}
    })
}))
const plan={version:1,name:'Wonderworld',size:[192,128],other:[96,64],palette,parts,depth,groups,variants:16,
    recipe:'Split by world and layout before lighting, variation or optional props. For each split, both resolutions use the same seeded geometry controls.',
    provenance:'Original authored procedural paths and integer rasterizers. No external images, fonts, trained image model or real photos.'}
plan.selection=createHash('sha256').update(JSON.stringify(plan)).digest('hex')
const path=fileURLToPath(new URL('./plan.json',import.meta.url))
if(existsSync(path))assert.deepEqual(JSON.parse(readFileSync(path)),plan)
else writeFileSync(path,JSON.stringify(plan,null,2)+'\n')
console.log('Immutable design schedule',plan.selection)
