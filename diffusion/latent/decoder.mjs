// Final projection. Each token is a learned discrete code. Its decoder
// predicts one palette index for each local cell, before any positions are
// known. The same COLR square and GPOS pair rules serve every reconstruction.
import fs from 'node:fs'
import {Typeface} from '../../glyph/ttf.mjs'
import {range,invariant,sfnt} from '../../glyph/binary.mjs'
import {Layout,positionTables} from '../engine/layout.mjs'
import {layers} from './layers.mjs'
import {compact} from './compact.mjs'
import {directory,creditTable} from '../atlas/paint.mjs'
import {lig,table,reverse,axis} from '../type.mjs'
export const digits='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_'
export function make(name,dir,spec=null,dec=null){
 const data=spec||JSON.parse(fs.readFileSync(dir+'/codec.json'))
 const decoder=dec||fs.readFileSync(dir+'/decoder.u8')
 const {width:W,height:H,codes:K,palette,block:B}=data
 invariant(decoder.length===K*B*B,'Mismatched decoder')
 const f=new Typeface(name,W,H),l=new Layout()
 f.glyphs[f.mask].rects=[]
 const alloc=n=>range(n).map(()=>f.allocate())
 const run=k=>l.run(k)
 const expand=(rows,chunk=500)=>{
    const parts=[]
    for(let i=0;i<rows.length;i+=chunk){
       l.multiple(new Map(rows.slice(i,i+chunk)))
       parts.push(...l.items.pop().parts)
    }
    return run(l.add(2,parts))
 }
 const drop=keys=>expand(keys.map(k=>[k,[]]),5000)
 const symbols=alloc(K)
 return {f,l,alloc,run,expand,drop,roots:dir,data,symbols,decoder,W,H,K,palette,B,w:W/B,h:H/B}
}
export function grid(c,tokens){
 const {l,f,alloc,expand,run,w,h}=c
 const [ax,ay]=alloc(2),xs=alloc(w),ys=alloc(h)
 expand(tokens.map(g=>[g,[ax,ay,g]]))
 // Number from the end of the line. No user-supplied pixel coordinates.
 const col=[reverse(l,[ax],[xs[w-1]],[],[ay,tokens,f.end])]
 for(const [k,g] of xs.entries())col.push(reverse(l,[ax],[xs[(k+w-1)%w]],[],[ay,tokens,g]))
 run(l.add(8,col))
 const row=[reverse(l,[ay],[ys[h-1]],[],[tokens,f.end])]
 for(const [k,g] of ys.entries()){
    row.push(reverse(l,[ay],[ys[(k+h-1)%h]],[],[tokens,xs[0],g]))
    row.push(reverse(l,[ay],[g],[],[tokens,xs,g]))
 }
 run(l.add(8,row))
 return {xs,ys}
}
export function decode(c,book){
 const {f,l,W,H,B,alloc,expand,drop,run,palette,symbols,decoder}=c
 const pigments=[],square=f.allocate([[0,0,1,1]])
 for(const rgb of palette){
    const color='#'+Buffer.from(rgb).toString('hex'),id=f.allocate([[0,0,1,1]])
    if(!f.palette.has(color))f.palette.set(color,f.palette.size)
    f.images.push([id,[[square,f.palette.get(color)]]])
    pigments.push(id)
 }
 const x=alloc(W),y=alloc(H),u=alloc(B),v=alloc(B)
 const {xs,ys}=grid(c,symbols)
 invariant(B*B*3+2<=64,'Decoder block needs an intermediate pass')
 const local=range(B*B)
 expand(symbols.map((g,i)=>[g,local.flatMap(p=>[u[p%B],pigments[decoder[i*B*B+p]],v[Math.floor(p/B)]])]))
 const body=local.flatMap(()=>[u,pigments,v])
 run(l.add(6,xs.map((id,i)=>{
    const offset=table(l,u[0],x.slice(i*B,i*B+B))
    return l.rule([id,ys,...body],local.map(p=>[2+p*3,offset]))
 })))
 const columns=local.flatMap(()=>[x,pigments,v])
 run(l.add(6,ys.map((id,i)=>{
    const offset=table(l,v[0],y.slice(i*B,i*B+B))
    return l.rule([id,...columns],local.map(p=>[3+p*3,offset]))
 })))
 drop(xs.concat(ys))
 const mx=new Map(x.map((id,i)=>[id,f.scale*i])),my=new Map(y.map((id,i)=>[id,-f.scale*i]))
 return {gpos:positionTables(pigments,mx,my),info:{x,y,pigments,em:f.em,square,end:f.end}}
}
export function emitFont(c,gsub,gpos){
 if(c.selectorTop)invariant(c.f.glyphs.length>=c.selectorTop,'Temporary glyphs exceed final font')
 const bytes=c.f.write(gsub,gpos)
 if(c.data.credits){
    const tables=directory(bytes)
    tables.name=creditTable(tables.name,c.data.credits)
    if(c.gdef)tables.GDEF=c.gdef
    return sfnt(tables)
 }
 if(!c.gdef)return bytes
 return sfnt({...directory(bytes),GDEF:c.gdef})
}
export function finish(c,base,extra={},schedule=null){
 const {l,f,roots,symbols,palette,B,W,H,K}=c
 const at=l.main.length
 const {gpos,info}=c.layers?layers(c):c.compact?compact(c):decode(c)
 const gsub=schedule?axis(l,f,schedule.prefix,schedule.stages,l.main.slice(schedule.suffix)):l.build()
 const binary=emitFont(c,gsub,gpos)
 const stats={width:W,height:H,codes:K,block:B,bytes:binary.length,GSUB:gsub.length,GPOS:gpos.length,glyphs:f.glyphs.length,passes:l.main.length,lookups:l.items.length,decodePasses:l.main.length-at}
 fs.writeFileSync(roots+'/'+base+'.ttf',binary)
 fs.writeFileSync(roots+'/'+base+'.json',JSON.stringify({...stats,...info,palette,symbols,...extra})+'\n')
 console.log(base,JSON.stringify(stats))
}
export function proof(dir,raw=false,layered=false){
 const info=JSON.parse(fs.readFileSync(dir+'/codec.json'))
 if(raw){info.block=1;info.codes=info.palette.length}
 const c=make(raw?'Direct samples':'Latent samples',dir,info,raw?Buffer.from(range(info.codes)):null)
 const {f,l,symbols,alloc,run,K}=c
 c.layers=layered
 const alphabet=alloc(64)
 invariant(K<=4096,'The diagnostic string carries 12 bits per code')
 for(const [i,ch] of [...digits].entries())f.chars.set(ch.charCodeAt(0),alphabet[i])
 f.chars.set(124,f.end)
 run(lig(l,symbols.map((token,i)=>[[alphabet[i>>6],alphabet[i&63]],token])))
 finish(c,raw?'Direct':'Decode',{digits})
}
