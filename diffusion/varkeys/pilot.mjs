import fs from 'node:fs'
import assert from 'node:assert/strict'
import {panel} from '../caststudy/sheet.mjs'
import {draw} from './render.mjs'
import {digest} from './plan.mjs'
const p=panel(4,4,4,6)
for(const [i,{row,anchors,sha256}] of JSON.parse(fs.readFileSync('pilot/selection.json')).entries()){
 const a=draw(row)
 assert.deepEqual(a.anchors,anchors)
 assert.equal(digest(a.idx),sha256)
 const img=Buffer.from(a.idx)
 for(let j=0;j<img.length;j++)if(img[j]===16)img[j]=j>=192*112?1:8
 p.add(i,{img},2)
}
p.save('keys')
