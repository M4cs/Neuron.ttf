import {file,plan,rows} from './plan.mjs'
import {brush} from './ink.mjs'
import fs from 'node:fs'
import {draw} from '../varfur/render.mjs'
import {deflateSync} from 'node:zlib'
const palette=[...plan.palette,[244,236,212]]
const packs=['pasture','companions','hoof','herd']
export const set={}
for(const k of packs)if(fs.existsSync(file(k+'.mjs')))Object.assign(set,await import('./'+k+'.mjs'))
function u32(n){const v=Buffer.alloc(4);v.writeUInt32BE(n>>>0);return v}
function crc(b){
 let n=-1
 for(const q of b){n^=q;for(let j=0;j<8;j++)n=(n>>>1)^(-(n&1)&0xedb88320)}
 return n^-1
}
function png(name,w,h,bytes){
 const group=(t,b)=>{const data=Buffer.concat([Buffer.from(t),b]);return Buffer.concat([u32(b.length),data,u32(crc(data))])}
 fs.writeFileSync(file(name+'.png'),Buffer.concat([
  Buffer.from('89504e470d0a1a0a','hex'),group('IHDR',Buffer.concat([u32(w),u32(h),Buffer.from([8,2,0,0,0])])),
  group('IDAT',deflateSync(bytes,{level:8})),group('IEND',Buffer.alloc(0))]))
}
function plots(name,tiles,nx,rect,z){
 const [x0,y0,cw,ch]=rect,w=nx*cw*z,h=Math.ceil(tiles.length/nx)*ch*z
 const data=Buffer.alloc((w*3+1)*h)
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){
   const u=Math.floor(x/z),v=Math.floor(y/z),ix=Math.floor(v/ch)*nx+Math.floor(u/cw)
   const p=(v%ch+y0)*192+u%cw+x0,n=tiles[ix]?.[p]??16,k=y*(w*3+1)+1+x*3
   let color=palette[n]
   if(n===16&&(Math.floor(v/ch)+Math.floor(u/cw))%2===1)color=[233,222,198]
   data[k]=color[0];data[k+1]=color[1];data[k+2]=color[2]
 }
 png(name,w,h,data)
}
const actions=['jumping','riding','running','cycling','surfing','driving','skateboarding','snowboarding','dancing','sleeping']
const heads=[],samples=[],recipes=[],states=[]
for(const q of rows)if(q.noun in set){
 const g=brush(q);set[q.noun](g)
 const a=g.finish().pixels
 heads.push(Buffer.from(a))
 if(q.layout===0){
   const closed=brush({...q,sleeping:true})
   set[q.noun](closed)
   states.push(Buffer.from(a),closed.finish().pixels)
 }
 if(q.layout<2){
   const motion={action:actions[(q.species*3+q.layout*4)%actions.length],design:q.furDesign,color:q.furColor,gesture:(q.species+q.layout*4)%6}
   if(motion.action==='sleeping'){
    const h=brush({...q,sleeping:true});set[q.noun](h);a.set(h.finish().pixels)
   }
   const m=draw(motion),[x,y]=m.anchors.face,offset=(y-24)*384+(x-48)*2
   const tile=Buffer.from(m.back)
   for(let i=0;i<a.length;i++)if(a[i]!==16)tile[i+offset]=a[i]
   for(let i=0;i<a.length;i++)if(m.front[i]!==16)tile[i]=m.front[i]
   samples.push(tile)
   recipes.push({id:q.id,noun:q.noun,...motion,face:[x,y]})
 }
}
const final=process.argv.includes('--release')&&heads.length===56
const prefix=final?'':'rough-'
plots(prefix+'portraits',heads,heads.length>24?8:4,[58,14,76,60],heads.length>24?3:4)
plots(prefix+'actions',samples,4,[0,0,192,128],2)
if(final)plots('expressions',states,4,[58,14,76,60],3)
if(final)fs.writeFileSync(file('actions.json'),JSON.stringify(recipes,null,2)+'\n')
console.log('Drawings',heads.length,'action examples',samples.length)
