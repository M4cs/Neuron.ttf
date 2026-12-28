import fs from 'node:fs'
import assert from 'node:assert/strict'
import {file,text,plan as base,sha} from './plan.mjs'
import {brush,K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P} from './ink.mjs'
import {rows,id,freeze} from './select-ramen.mjs'
function bowl(g){
 const {j,p,l,e,tag,d,pick}=g
 const a=pick(17,16,18,15),h=pick(15,17,14,16),x=pick(5,3,8,4)
 const [shadow,c,lit]=pick([S,N,A],[B,R,O],[N,A,I],[S,V,U])
 p(shadow,-a,-1,a,-1,a-4,9,6,h,-6,h,4-a,9)
 p(c,1-a,0,a-2,3,a-5,8,5,h-2,-6,h-2,4-a,8)
 p(lit,2-a,2,0,5,1,h-2,-5,h-2,5-a,7)
 l(shadow,2,-6,h-1,6,h-1)
 l(I,1,4-a,7,-7,9,7,9,a-4,7)
 if(j===1){for(let x=-6;x<=6;x+=6)e(F,x,11,1)}
 if(j===2){p(I,-8,7,0,13,8,7);e(R,0,9,2)}
 tag('crust')
 e(shadow,0,-1,a,7);e(F,0,-1,a-1,6)
 tag('filling')
 e(B,0,-1,a-2,5);e(j===3?R:O,0,-1,a-3,4)
 tag('topping')
 for(let k=0;k<3;k++){
  const y=k*2-3
  l(Y,1,-11,y,-8,y+1,-5,y,-2,y+1,2,y-1,6,y+1,8,y,11,y)
 }
 p(N,-a+5,-1,2-a,-8,8-a,-10,11-a,-3);l(L,1,5-a,-7,7-a,-3)
 e(F,-7,-3,5,4);e(Y,-7,-3,3,3);e(O,-7,-3,2,2)
 e(L,10,-2,2);d(G,9,-3);e(L,6,1,1);e(G,-2,2,1)
 tag('stick')
 l(S,2,x-5,-13,16,-18);l(B,2,x-5,-12,17,-12)
 l(O,1,x-5,-13,16,-18);l(Y,1,x-5,-12,17,-12)
 tag('crumb')
 for(let i=0;i<3;i++){
  const u=x-5+3*i
  l(B,3,u,-12-i,u+1,-8,u,-4,u+1,0)
  l(Y,2,u-1,-13-i,u,-8,u-1,-4,u,0)
  d(F,u,-8)
 }
}
const preview=process.argv.includes('--preview')
const folder=preview?'sample-ramen':'out-ramen'
const objs=[],parts=[],meta=[]
for(const q of rows){
 const g=brush(q);bowl(g)
 const {pixels:x,parts:y,bbox,anchors}=g.finish()
 const roles={crust:'rim',filling:'fluid',stick:'handle',crumb:'filling'}
 const z=y.map(v=>id[roles[base.parts[v]]??base.parts[v]])
 objs.push(x);parts.push(z)
 meta.push({...q,name:q.noun,bbox,anchors,shapeSHA:sha(x.map(k=>Number(k===16))),objectSHA:sha(x),partSHA:sha(z)})
}
assert.equal(new Set(meta.map(k=>k.shapeSHA)).size,4)
const files={'objects.u8':Buffer.concat(objs),'parts.u8':Buffer.concat(parts),'objects.jsonl':Buffer.from(meta.map(r=>JSON.stringify(r)+'\n').join(''))}
const hashes=Object.fromEntries(Object.entries(files).map(([k,v])=>[k,sha(v)]))
const source=Object.fromEntries(['plan.json','freeze.json','plan.mjs','ink.mjs','ramen.json','freeze-ramen.json','select-ramen.mjs','ramen.mjs'].map(k=>[k,sha(text(k))]))
files['manifest.json']=Buffer.from(JSON.stringify({preview,selection:freeze.selection,source,palette:base.palette,shape:[4,48,48],hashes},null,2)+'\n')
fs.mkdirSync(file(folder),{recursive:true})
for(const [k,v] of Object.entries(files)){
 const dst=file(folder+'/'+k)
 if(!preview&&fs.existsSync(dst))assert.equal(sha(fs.readFileSync(dst)),sha(v),k)
 else fs.writeFileSync(dst,v)
}
console.log(folder,meta.map(q=>q.bbox),hashes['objects.u8'])
