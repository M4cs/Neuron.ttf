// Seven-ink appearance codes shared by the upright and working examples.
// Seated observations never enter the identity bank, even for train actors.
const fs = require('node:fs')
process.chdir(__dirname)
const data=JSON.parse(fs.readFileSync('observations.json')).filter(p=>p.pose!=='seated')
const srgb=k=>Math.max(0,Math.min(255,Math.round(k)))
const lum=([r,g,b])=>.26*r+.56*g+.18*b
const dist=([r,g,b],[u,v,w])=>(r-u)**2+1.35*(g-v)**2+.95*(b-w)**2
const argmin=(colors,p)=>colors.map(v=>dist(v,p)).reduce((win,d,i)=>d<win.d?{i,d}:win,{i:0,d:Infinity})
const read=record=>{
  const rgba=Buffer.from(record.rgba,'base64')
  if(rgba.length!==84*84*4)throw Error(record.name)
  return Array.from({length:84*84},(_,k)=>rgba[k*4+3]<126?null:Array.from(rgba.subarray(4*k,4*k+3)))
}
function centers(samples,n) {
  const sorted=samples.slice().sort((a,b)=>lum(a)-lum(b))
  let colors=[sorted[Math.floor(sorted.length*.08)], sorted[Math.floor(sorted.length*.994)]]
  const bins=new Map()
  for(const p of samples){
    const k=p.map(x=>x>>4).join()
    const b=bins.get(k)??{rgb:[0,0,0],n:0}
    for(let j=0;j<3;j++)b.rgb[j]+=p[j]
    b.n++;bins.set(k,b)
  }
  const raw=[...bins.values()].map(b=>({p:b.rgb.map(x=>x/b.n),n:b.n}))
  const candidates=raw.map(({p,n})=>({p,weight:n**.65*(1+1.7*(Math.max(...p)-Math.min(...p))/255)}))
  while(colors.length<n){
    const score=({p,weight})=>argmin(colors,p).d*weight
    colors.push(candidates.reduce((a,b)=>score(a)>score(b)?a:b).p)
  }
  for(let step=0;step<24;step++){
    const sums=colors.map(()=>[0,0,0,0])
    for(const {p,weight} of candidates) {
      const sum=sums[argmin(colors,p).i]
      for(let j=0;j<3;j++)sum[j]+=p[j]*weight
      sum[3]+=weight
    }
    colors=sums.map((v,j)=>v[3]?v.slice(0,3).map(k=>k/v[3]):colors[j])
  }
  // Keep the lightest facial highlights visible through the low-resolution
  // projection, with a shared contrast response across the whole collection.
  return colors.sort((a,b)=>lum(a)-lum(b)).map(rgb=>rgb.map(x=>srgb((x-100)*1.10+104)))
}
const scenes='lake forest space park meadow meadow park park farm park forest savanna park castle jungle farm'.split(' ')
const subjects=[]
for(const [idx,actor] of [...new Set(data.map(r=>r.actor))].entries()){
  const sources=data.filter(v=>v.actor===actor)
  const art=sources.map(read)
  const palette=centers(art.flat().filter(Boolean),7)
  for(const [j,row] of sources.entries()){
    const work=row.pose==='working'
    const codes=Buffer.from(art[j].map(p=>p?1+argmin(palette,p).i:0))
    const name=(work?'craft-':'explorer-')+actor
    const aliases=work?['working '+actor+' explorer','craft '+actor]:
      ['adventure '+actor,'explorer '+actor,'pixel '+actor,actor+' explorer','traveling '+actor,'travelling '+actor,'adventurer '+actor]
    subjects.push({name,category:'Adventurers',tier:1,scene:scenes[idx],aliases,source:row.sheet,shape:[84,palette,codes.toString('base64')]})
  }
}
if(subjects.length!==32)throw Error('Full corpus required')
fs.writeFileSync('cast84.json',JSON.stringify(subjects)+'\n')
console.log('Encoded',subjects.length,'subject arrays using only standing and working observations')
