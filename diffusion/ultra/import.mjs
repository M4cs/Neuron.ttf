// Optional source import. The SDK contains the resulting indexed shapes, so
// normal builds have no external dependency or network step. Source license
// and attribution in data/Fluent-LICENSE.txt and in the font's name table.
import {Resvg} from '@resvg/resvg-js'
import fs from 'node:fs'
import {range,invariant} from '../../glyph/binary.mjs'
const base='diffusion/atlas/'
const read=f=>JSON.parse(fs.readFileSync(base+f))
const bank=read('data/package/icons.json')
const vocab=read('out/vocab.json')
const dark=[22,17,44]
const shade=(a,b,t)=>a.map((c,i)=>Math.round(Math.max(0,Math.min(255,c*(1-t)+b[i]*t))))
const dist=(a,b)=>(a[0]-b[0])**2+1.25*(a[1]-b[1])**2+.75*(a[2]-b[2])**2
const lum=a=>a[0]*.22+a[1]*.63+a[2]*.15
const clamp=x=>Math.max(0,Math.min(255,Math.round(x)))
function cluster(data,max){
 const hist=new Map()
 for(const col of data){
    const id=col.join('.')
    if(!hist.has(id))hist.set(id,{col,weight:0})
    hist.get(id).weight++
 }
 const atoms=[...hist.values()]
 const means=[atoms.sort((a,b)=>b.weight-a.weight)[0].col]
 while(means.length<max){
    let best=-1,candidate
    for(const {col,weight} of atoms){
       const value=Math.min(...means.map(x=>dist(col,x)))*Math.pow(weight,.36)
       if(value>best){best=value;candidate=col}
    }
    if(best<180)break
    means.push(candidate)
 }
 for(let it=0;it<6;it++){
    const sum=means.map(()=>[0,0,0,0])
    for(const row of atoms){
       const d=means.map(c=>dist(c,row.col)),m=d.indexOf(Math.min(...d))
       for(let i=0;i<3;i++)sum[m][i]+=row.col[i]*row.weight
       sum[m][3]+=row.weight
       row.which=m
    }
    sum.forEach((t,i)=>{if(t[3])means[i]=t.slice(0,3).map(v=>clamp(v/t[3]))})
 }
 return {colors:means,index:c=>hist.get(c.join('.')).which}
}
function rasterize(name){
 const source=bank.icons[name],N=128
 const head='<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 '+(source.width||bank.width)+' '+(source.height||bank.height)+'">'
 const bitmap=new Resvg(head+source.body+'</svg>',{font:{loadSystemFonts:false}}).render()
 const rgba=bitmap.pixels
 const offset=(x,y)=>(y*N+x)*4
 let x0=N,y0=N,x1=0,y1=0
 for(let y=0;y<N;y++)for(let x=0;x<N;x++)if(rgba[offset(x,y)+3]>128){
    x0=Math.min(x0,x);y0=Math.min(y0,y);x1=Math.max(x1,x);y1=Math.max(y1,y)
 }
 invariant(x1>x0,'Could not decode '+name)
 const span=Math.max(x1-x0+1,y1-y0+1)
 const M=84
 const dx=(x0+x1+1-span)/2,dy=(y0+y1+1-span)/2
 const input=range(M*M).map(k=>{
    const x=k%M,y=Math.floor(k/M)
    let a=0,r=0,g=0,b=0
    const samples=[.21,.5,.79]
    for(const v of samples)for(const u of samples){
       const xx=Math.floor(dx+(x+u)*span/M),yy=Math.floor(dy+(y+v)*span/M)
       if(xx<0||xx>=N||yy<0||yy>=N)continue
       const j=offset(xx,yy)
       a+=rgba[j+3];r+=rgba[j];g+=rgba[j+1];b+=rgba[j+2]
    }
    return a>9*98?[r,g,b].map(z=>clamp(z*255/a)):null
 })
 const at=(x,y)=>x>=0&&x<M&&y>=0&&y<M?input[y*M+x]:null
 const toned=input.map((col,index)=>{
    if(!col)return null
    const x=index%M,y=Math.floor(index/M)
    const lo=lum(col)
    const normal=col.map((c,j)=>clamp(lo+1.2*(c-lo)+(j===2?3:0)))
    const rim=!at(x,y-2)||!at(x-2,y)
    const low=!at(x,y+3)||!at(x+3,y)
    const dot=((x%2+y%2)%2===0)
    const depth=(.58*y+.42*x)/M
    const shadow=low?.35:depth>.75?.2:depth>.63&&dot?.08:.04
    if(rim&&lo>56&&!low)return shade(normal,[255,240,185],.58)
    if(rim&&lo<48&&y<20)return shade(dark,[120,131,180],.55)
    const colored=shade(normal,dark,shadow)
    return colored.map(c=>Math.round(c/8)*8).map(clamp)
 })
 const {colors,index}=cluster(toned.filter(Boolean),8)
 const out=Buffer.from(toned.map(c=>c?index(c)+1:0))
 return [M,colors,out.toString('base64')]
}
const shapes={}
let count=0
for(const [name] of vocab.objects){
 shapes[name]=rasterize(name)
 count+=shapes[name][1].length
}
const dest='diffusion/ultra/corpus/shapes.json'
fs.writeFileSync(dest,JSON.stringify(shapes))
console.log('Imported',Object.keys(shapes).length,'shapes',count,'colors',fs.statSync(dest).size,'bytes')
