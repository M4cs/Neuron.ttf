import {fileURLToPath} from 'node:url'
import fs from 'node:fs'
import {examples} from './split.mjs'
import {panel} from '../caststudy/sheet.mjs'
import {draw} from './render.mjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
fs.mkdirSync('pilot',{recursive:true})
const rows=Array.from(examples())
const wanted=[['russet','driving','mountains','sunset',0],['pond','driving','mountains','sunset',0],['harbor','riding','city','moonlight',0],['glass','fishing','cherry grove','sunset',3],['dune','riding','sea cliffs','daylight',4],['gauge','fishing','cherry grove','moonlight',4]]
const a=panel(4,3,4,6)
const selected=wanted.map(([d,v,p,t,r])=>rows.find(q=>q.design===d&&q.action===v&&q.setting===p&&q.light===t&&q.variant===r))
const details=[]
for(let j=0;j<selected.length;j++){
 const q=selected[j],lo=draw(q),hi=draw(q,2)
 a.add(2*j,lo);a.add(2*j+1,hi,2);details.push(lo.details)
}
a.save('paired')
fs.writeFileSync('pilot/rows.jsonl',details.map(q=>JSON.stringify(q)).join('\n')+'\n')
console.log(selected.map(q=>[q.id,q.color,q.design,q.split]))
