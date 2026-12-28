import {stars,margin} from './air.mjs'
function noise(g){
 const table=Float64Array.from({length:256*256},g.rng(239).f)
 return (x,y)=>{
  let a=Math.floor(x),b=Math.floor(y)
  x-=a;y-=b;x=x*x*(3-2*x);y=y*y*(3-2*y)
  const k=((b&255)<<8)+(a&255)
  return ((1-x)*table[k]+x*table[(k+1)&65535])*(1-y)+((1-x)*table[(k+256)&65535]+x*table[(k+257)&65535])*y
 }
}
function planet(g,x,y,R,a){
 const {d,r,e,l,mark,row}=g
 const tones=[[0,1,4,5,6,7,8,15],[0,1,2,3,15,12,8,11],[0,1,9,10,11,12,8,3]][row.tone]
 const ring=side=>{
    for(const [h,c] of [[1.8,tones[3]],[1.67,tones[5]],[1.62,tones[6]],[1.56,tones[4]],[1.46,tones[2]],[1.4,tones[3]]]){
      let old
      for(let j=0;j<=92;j++){
         const v=Math.PI*j/92
         const t=Math.cos(v)*R*h,w=Math.sin(v)*R*h*.175*side
         const p=[x+t*Math.cos(a)-w*Math.sin(a),y+t*Math.sin(a)+w*Math.cos(a)]
         if(old)l(c,1,...old,...p)
         old=p
      }
    }
 }
 g.features.planet=[x,y,R]
 mark(1,'planet')
 ring(-1)
 e(tones[1],x,y,R+1)
 const {i}=g.rng(4887)
 const lanes=Array.from({length:2*R+4},(_,k)=>k%7===2?-1:k%9<=2?1:0)
 for(let v=-R;v<=R;v+=g.out)for(let u=-R;u<=R;u+=g.out){
   const z=R*R-v*v-u*u
   if(z<0)continue
   const depth=Math.sqrt(z)/R
   const shade=(-.83*u-.49*v)/R+.18*depth
   const j=Math.round(v*.91-u*Math.sin(a)*.83+depth*4)
   const band=lanes[Math.min(2*R+3,Math.max(0,R+j))]
   let c=shade<-.2?0:shade<.02?1:shade<.31?2:shade<.69?3:4
   if(c>=2)c=Math.max(1,Math.min(5,c+band))
   if(shade>.8&&depth<.6)c=5
   if(shade>.1&&z<R*1.65)c=6
   if(shade<-.17&&z<R*1.8)c=2
   d(tones[c],x+u,y+v)
 }
 ring(1)
 e(tones[2],x+R*1.27,y-R*.96,3)
 e(tones[4],x+R*1.27-1,y-R*.96-1,2)
 d(tones[6],x+R*1.27-2,y-R*.96-2)
}
export function space(g){
 const {row,rng,mark,dot,W,H,out,star,d,r,l,e}=g
 const {i,f}=rng(14)
 const t=row.tone,k=row.layout
 const ink=[[0,1,2,3,15,7,8],[0,9,10,11,12,7,8],[0,4,5,15,6,7,8]][t]
 const rim=[[0,1,9,10,11,12],[0,1,2,3,15,12],[0,1,2,3,15,12]][t]
 const n=noise(g)
 const y0=i(-10,11),phase=f()*6.2
 const stream=(x,y)=>{
   const X=x-96,Y=y-64
   return [
     y-49-X*.41-12*Math.sin(x*.032+phase),
     Math.min(Math.abs(y-47+X*.56),Math.abs(y-20-X*.49))-14,
     y-40-X*.28-26*Math.sin(x*.023+phase*.35),
     y-50+X*.37-14*Math.cos(x*.054+phase),
     Math.hypot(X*.68+34,Y-2)-54,
     Math.hypot(X*.86-39,Y+31)-62][k]-y0
 }
 mark(0,'nebula')
 for(let j=0;j<H;j++)for(let q=0;q<W;q++){
    const x=q*out,y=j*out
    const z=n(x/32+14,y/26+27),k1=n(x/11+9,y/11+11)
    const z1=z-.5,z2=k1-.5
    const u=x+z1*23+z2*5,v=y+z2*14+z1*24
    const mass=stream(u,v)+Math.sin(v*.135+phase)*6
    const detail=n(u/4+7,v/4+4)-.5,micro=n(x/2+11,y/2+14)-.5
    const line=1-Math.min(1.9,Math.abs(mass)/(19+z*15))
    const core=line*.84+z1*.61+z2*.39+detail*.31+micro*.11
    const pocket=Math.abs(mass+8+8*z1+4*z2)-3
    let b=Math.floor(Math.max(0,(core-.15)*5.4))
    if(pocket<0)b-=2
    if(pocket<3&&pocket>=0)b++
    if(x>58&&x<143&&y>73)b-=1
    if(b<=0)continue
    const colors=mass< -4?rim:ink
    dot(colors[Math.min(colors.length-1,b)],q,j)
 }
 stars(g,0,g.hi?425:310,127,[1,2,12,8],812)
 mark(0,'star')
 for(let j=0;j<92;j++){
    const x=i(0,191),y=i(0,127)
    if(j%13===0)star(x,y,j%3===0?3:2,8,t===1?3:11)
    else if(g.hi||j%2===0)d([7,12,15,8][j%4],x,y)
 }
 for(let j=0;j<3;j++){
   const x=[i(11,44),i(137,178),i(72,113)][j],y=[i(15,56),i(51,106),i(9,23)][j]
   const b=j===1?4:3
   e(1,x,y,b);r(rim[3],x-b-3,y,2*b+7)
   r(rim[3],x,y-b-3,1,2*b+7);e(rim[4],x,y,1)
   star(x,y,b-1,8,8)
 }
 const center=[[142,36],[47,42],[135,66],[52,32],[142,51],[50,65]][k]
 g.prop(()=>planet(g,center[0]+i(-7,7),center[1]+i(-5,5),i(17,23),-.31+f()*.27))
 margin(g,82,'drift',[48,36,144,92]);g.features.horizon=null
}
