import {table} from '../type.mjs'
// Several side-view classes expose the hip and ankle in the lower
// third of the actor field. Bend that portion in local coordinates.
// Front-facing busts keep the rigid motion. The same action can be
// used with any supported noun, setting, color, or camera.
const walkers=new Set(('cow dog cat pig goat horse black-cat sheep ewe zebra ox donkey llama bison ram water-buffalo tiger leopard elephant guide-dog poodle service-dog deer moose boar camel two-hump-camel mammoth rhinoceros hippopotamus giraffe sauropod unicorn action-horse action-unicorn action-dinosaur').split(' '))
const steps={
  'jumping a fence':'leap','flying with wings':'leap','jumping over':'leap',jumping:'leap',running:'stride',walking:'step',chasing:'stride',
  leading:'stride',kicking:'kick',sleeping:'nest','lying on':'nest',skipping:'leap',
  'flying free':'leap','flying over':'leap','playing soccer':'kick',dancing:'step'
}
export function motionClasses(spec){return spec.subjects.flatMap((key,i)=>walkers.has(key)?[i]:[])}
export const movement=name=>steps[name]||null
// The transform is inverse-sampled, with integer coordinates multiplied
// by 1000 for repeatability. Any point outside the source is inactive.
export function articulate(name,x,y,w,h){
 const px=1000*x+500,py=1000*y+500
 const hip=name==='nest'?530:622
 const d=Math.max(0,py-hip*h)
 if(!d)return y*w+x
 const middle=500*w+65*h
 const u=px-middle
 let a=px,b=py
 if(name==='nest'){
    b+=Math.floor(d*11/10)
 }else{
    const front=u<0
    const angle=name==='step'?(front?34:38):name==='kick'?(front?145:8):name==='stride'?(front?93:108):(front?156:144)
    const lift=name==='step'?6:name==='kick'?(front?70:0):name==='stride'?35:(front?75:68)
    const dx=Math.min(Math.floor(d*angle/100),Math.floor(Math.abs(u)*87/100))
    a+=front?dx:-dx
    b+=Math.floor(d*lift/100)
 }
 const i=Math.floor(a/1000),j=Math.floor(b/1000)
 return i>=0&&i<w&&j>=0&&j<h?j*w+i:0
}
export function strides(c,anchor,directions,local){
 const {spec:m,l,txt:{objects}}=c
 const labels=anchor.walkers.map(j=>objects[j])
 const groups=new Map()
 for(const {id,motion} of directions)if(motion){
    if(!groups.has(motion))groups.set(motion,[])
    groups.get(motion).push(id)
 }
 const parts=[]
 for(const [name,ids] of groups){
    const values=local.map((g,i)=>local[articulate(name,i%m.w,Math.floor(i/m.w),m.w,m.h)])
    parts.push(l.rule([ids,local,labels],[[1,table(l,local[0],values)]]))
 }
 if(parts.length)l.run(l.add(6,parts))
}
