import {id} from '../varskeleton/index.mjs'
import {mid} from './geometry.mjs'
import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P} from '../designstudy/ink.mjs'
const ramp=(a,b,t)=>a+(b-a)*t
const cap=(x,a,b)=>Math.min(b,Math.max(a,x))
// Cubic Hermite sweep, radius varies through each control. Continuous fur and
// pigment run from shoulder to paw rather than outlining individual joints.
function curve(controls){
 const steps=[]
 for(let i=0;i<controls.length-1;i++){
  const a=controls[Math.max(0,i-1)],b=controls[i],c=controls[i+1],d=controls[Math.min(i+2,controls.length-1)]
  const n=Math.max(4,Math.ceil(Math.hypot(c[0]-b[0],c[1]-b[1])*1.55))
  for(let j=0;j<n+(i===controls.length-2?1:0);j++){
   const s=j/n,t=s*s,u=t*s
   const at=k=>b[k]+.5*((c[k]-a[k])*s+(2*a[k]-5*b[k]+4*c[k]-d[k])*t+(3*b[k]-3*c[k]+d[k]-a[k])*u)
   steps.push([at(0),at(1),Math.max(.2,ramp(b[2],c[2],s))])
  }
 }
 return steps
}
function coat(g,path,shade,options={}){
 const samples=curve(path),end=samples.length-1
 const {stroke=.95,off=.55,tip=false}=options
 const ink=typeof shade==='function'?shade:()=>shade
 for(const [x,y,r] of samples)g.e(K,x,y,r+stroke)
 for(const [x,y,r] of samples)g.e(ink(0)[0],x,y,r)
 for(let i=0;i<=end;i++){
  const [x,y,r]=samples[i],t=i/end
  const [shadow,base,crown]=ink(t)
  const c=tip&&t>.9?(.9-t)*(-10):0
  if(c>0)g.e(shadow,x,y,r)
  g.e(base,x-r*.075,y-Math.min(.85,r*.2),r*.866)
  if(r>1.22)g.e(crown,x-r*.14,y-r*off,r*.36,r*.31)
 }
 return samples
}
const colors=f=>[f.dark,f.base,f.lit]
const shade=f=>[K,f.dark,f.base]
const white=[I,F,F],grey=[K,S,N]
const ink=(f,near)=>near?colors(f):shade(f)
const p3=(p,w)=>[p[0],p[1],w]
export function tail(s,b){
 const {kind,f,h:x,v:y,j,car,four,sleep,bike}=b
 if(sleep||car)return
 const g=s.part('tail')
 if(kind==='bear'||kind==='hare'){
  const hare=kind==='hare',u=x+(hare?7.5:8),v=y-(four?2:5)
  g.oval(hare?I:f.dark,u,v,hare?4.3:3.4,hare?4.2:3)
  g.e(hare?F:f.base,u-.35,v-.8,hare?3.9:2.8,hare?3.25:2.1)
  if(hare){g.p(F,u+2,v-1,u+5,v-2,u+3,v+1);g.e(F,u+1,v+1.2,1.6)}
  g.hair(hare?Y:f.lit,u-1,v-2,u+1,v-2.5,u+2,v-1.4)
  return
 }
 const d=[0,3,-3,1,4,0,-2][j],t=y-(four?6:9)-d
 const end=x+Math.min(30,88-x)
 const swing=bike?-3:0
 let path,palette
 if(kind==='cat'){
  path=[[x+1,y-2,2.4],[x+9,y-.5,2.3],[x+17,y-3,2.1],[x+23,t-2,1.85],[x+21,t-9,1.8],[x+16,t-9,1.65],[x+15,t-6,1.3]]
  if(four)path=[[x+3,y-2,2.65],[x+10,y-4,2.3],[x+16,t-3,2.1],[end-3,t-1,1.85],[end+1,t-4,1.9],[end,t-8,1.4]]
  palette=u=>u>.87?white:(u>.71&&u<.8)||(u>.5&&u<.59)?shade(f):colors(f)
 }else if(kind==='dog'){
  path=[[x+2,y-2,3.4],[x+10,y-4,4],[x+14,t-3,3.9],[x+13,t-9+d*.5,3.3],[x+9,t-11+d*.5,2.5],[x+5,t-9,1.2]]
  if(four)path=[[x+2,y-3,3.4],[x+9,t,4.2],[x+16,t-3,4.6],[end-5,t+2,3.15],[end,t+3,.6]]
  palette=u=>u>.7?white:colors(f)
 }else if(kind==='raccoon'){
  path=[[x+2,y-1,3.4],[x+10,y-1,5.6],[x+17,t+4,5.8],[end-5,t,5],[end,t-4,3.15]]
  palette=u=>u>.93?grey:Math.floor(6.1*u)%2===0?grey:[f.base,f.lit,f.edge]
 }else if(kind==='skunk'){
  path=[[x+2,y-1,4],[x+11,y-5,6.2],[x+16,t-7,7],[x+13,t-10,5.3],[x+7,t-12,2]]
  palette=u=>u>.74?white:colors(f)
 }else{
  path=[[x+2,y-1,3.2],[x+9,y-2.5+swing,5.8],[x+15,t+2+swing,6.8],[end-7,t-2+swing,5.45],[end,t-6+swing,1.65],[end+2,t-8+swing,.35]]
  if(four)path=[[x+1,y-2,3.7],[x+9,t+4,5.35],[x+16,t,6.3],[end-4,t+1,4.45],[end+2,t+d,1.15],[end+4,t-1+d,.35]]
  palette=u=>u>.7?white:colors(f)
 }
 const run=coat(g,path,palette,{tip:true})
 if(kind==='raccoon'){
  for(const [i,at] of [.27,.59,.88].entries()){
   const k=Math.floor((run.length-2)*at)
   const [cx,cy,r]=run[k],[px,py]=run[k+1]
   const u=Math.hypot(px-cx,py-cy),a=(px-cx)/u,b=(py-cy)/u
   const span=i===2?1.48:1.76
   for(let j=-Math.floor(r*2)+1;j<Math.floor(r*2);j++){
    const t=j*.5,dx=cx-t*b+a*t*t*.033,dy=cy+t*a+b*t*t*.033
    for(let n=-Math.floor(span*2);n<=span*2;n++){
      const x=Math.round(2*(dx+n*a*.5)+.5),y=Math.round(2*(dy+n*b*.5)+.5)
      const slot=y*192+x
      if(s.parts[slot]===id.tail&&s.idx[slot]!==K)s.idx[slot]=t< -r*.27?N:S
    }
   }
  }
 }
 if(kind==='fox'||kind==='skunk'||kind==='dog'){
  const at=u=>run[Math.floor((run.length-1)*u)]
  const [cx,cy,w]=at(.55),[p,q]=at(.35),[u,v]=at(.75)
  if(kind==='skunk'){
   for(let i=10;i<run.length-7;i++){const [a,b,r]=run[i];g.e(F,a+.3,b-r*.28,1.6,1.6)}
  }else{
   g.hair(f.edge,p,q-w*.33,cx,cy-w*.58,u-1,v-2)
   const [a,b]=at(.68)
   g.p(f.base,a-1,b+.6,a+2,b-1,a+1,b+1.5)
   if(kind==='fox')g.p(F,u,v,u-3,v+2,u+1,v+1.2)
  }
 }
}
export function leg(s,b,side){
 const {a,f,kind,h,v,four,sleep}=b
 const near=side==='near'
 const g=s.part(side+'Leg')
 const first=[h+(four?(near?1:-3):(near?1:-1)),v-1]
 const k=a[side+'Knee'],end=a[side+'Foot']
 const hock=a[side+'Hock']??[Math.round(k[0]*.42+end[0]*.58+(four?5:1)),Math.round(k[1]*.34+end[1]*.66)]
 const thick=f.thigh*(near?1:.91)
 const upper=kind==='hare'?1.35:1.19
 const field=ink(f,near)
 let path=[p3(first,thick*upper),p3(mid(first,k),thick*upper),p3(k,thick*.87),p3(hock,f.hock),p3(end,f.hock*.82)]
 if(sleep)path=[p3(first,thick*1.8),p3(k,thick*1.25),p3(end,f.hock)]
 if(b.car)path=[p3(first,3),p3(k,2.6),p3(end,1.5)]
 coat(g,path,u=>u>.65&&['fox','raccoon'].includes(kind)?grey:field)
 if(near&&!sleep&&!b.car){
  const [x,y]=mid(first,k,.7)
  g.e(f.lit,x-.6,y-1.15,thick*.55,thick*.33)
  if(kind==='cat'){g.hair(f.dark,x+.5,y-1,x+1,y+.8,x+2.5,y+1)}
  if(kind==='hare')g.hair(f.bib,k[0]-.5,k[1],hock[0]-.5,hock[1])
 }
}
export function limb(s,b,side){
 const {a,f,kind,sleep,four}=b
 const near=side==='near'
 const g=s.part(side+'Arm')
 const shoulder=a[side+'Shoulder'],elbow=a[side+'Elbow'],paw=a[side+'Grip']
 const wrist=mid(elbow,paw,.72)
 const m=f.wrist*(near?1:.92)
 const start=[shoulder[0],Math.max(shoulder[1],b.fy+9)]
 const path=[p3(start,m*1.32),p3(mid(start,elbow,.38),m*1.26),p3(elbow,m),p3(wrist,m*.81),p3(paw,m*.79)]
 if(sleep){path[0][1]-=1;path[1][1]-=.75}
 const field=ink(f,near)
 coat(g,path,t=>['fox','raccoon'].includes(kind)&&t>.61?grey:field,{stroke:.83})
 if(near){
  const [x,y]=mid(start,elbow,.39)
  g.hair(f.edge,x-.8,y-m*.7,x-1.7,y-m*.65)
  if(kind==='cat'||kind==='dog'){
   const [u,v]=mid(start,elbow,.68)
   g.e(f.dark,u,v-.3,m*.72,m*.48)
  }
 }
}
function foot(s,b,side,fore){
 const {a,f,kind,bike,sleep,four,car}=b
 const near=side==='near'
 const g=s.part(side+(fore?'Hand':'Foot'))
 const [x,y]=a[side+(fore?'Grip':'Foot')]
 const grasp=fore&&(bike||car)
 const tuft=kind==='hare'&&!fore
 const mitt=['raccoon','fox'].includes(kind)
 const w=(fore?f.paw:f.toes)*(grasp?.93:1)
 const r=grasp?2.17:fore?Math.min(2.48,w*.86):bike?1.83:2.1
 const offset=fore?(grasp?0:four?-.6:0):tuft?-1.1:-.5
 const u=x+offset,v=y+(fore?0:.32)
 const light=mitt?S:(near?f.base:f.dark)
 const fur=mitt?N:(near?f.lit:f.base)
 const sock=kind==='cat'||kind==='dog'||kind==='hare'
 g.e(K,u,v+.18,w+.85,r+.8)
 g.e(light,u,v,w,r)
 g.e(fur,u-.1,v-.55,w*.84,r*.67)
 if(sock)g.e(near?F:I,u-w*.45,v+.2,w*.66,r*.76)
 if(tuft){g.e(P,u-1,v+.4,w*.44,.72);g.hair(F,u-3,v-.5,u,v-.5)}
 if(grasp){
   g.hair(K,u-w*.64,v+.15,u+.35,v+.61,u+.9,v+.1)
   g.e(light,u+.7,v-.26,w*.47,r*.4)
   g.hair(near?f.edge:f.lit,u-1,v-1,u+.65,v-1.2)
 }else{
   for(const s of [-.56,.03]){
    const a=u+w*s
    g.hair(mitt?K:f.dark,a,v+r-.1,a+.25,v+r*.49)
   }
   g.hair(sock?F:mitt?I:fur,u-w*.58,v-.9,u-.3,v-1.2)
 }
}
export const shoe=(s,b,side)=>foot(s,b,side,false)
export const hand=(s,b,side)=>foot(s,b,side,true)

export function body(s,b){
 const {f,kind,a,h,v,m,n,fx,fy,four,sleep,bike,car}=b
 const g=s.part('torso')
 const chest=f.chest,haunch=f.haunch
 let outline
 if(four){
  outline=[[fx+1,fy+4,chest*.6],[m,n-.4,chest],[m+6,n-1,chest+.25],[(m+h)*.5,n*.4+v*.6-2,f.belly+.6],[h-1,v-1,haunch],[h+2,v,haunch*.69]]
 }else if(sleep){
  outline=[[fx+1,fy+3,chest*.75],[m,fy+5,chest+1.5],[h-8,fy+.45,chest+2.3],[h+1,v,haunch+3],[h-1,v+4,haunch+1.7],[h-8,v+5,chest*.7]]
 }else{
  outline=[[fx,fy+5,chest*.64],[m,n+1,chest],[(m+h)*.5,(n+v)*.5,Math.max(chest,f.belly)], [h,v-2,haunch*.91],[h+.5,v,haunch*(bike||car?.52:.68)]]
 }
 coat(g,outline,colors(f))
 const ground=Buffer.from(s.idx),labels=Buffer.from(s.parts)
 const chestg=s.part('chest')
 const field=kind==='bear'?f.lit:f.bib
 if(four){
  chestg.e(field,m-1,n+.4,chest*.82,chest*.84)
  chestg.p(field,m-chest+1,n,m-4,n+5,m+3,n+6,m+5,n+chest+1,m+7,n+4,m+9,n+4,m+6,n+1)
  chestg.hair(F,m-chest*.45,n-2,m-chest*.44,n+1,m-1,n+3)
  const belly=s.part('belly')
  belly.p(field,m+2,n+4,m+10,n+3,h-1,v+1,h-5,v+f.belly*.39,m+10,n+5,m+4,n+5)
 }else if(!sleep){
  const stop=bike||car?Math.max(n+2,v-1):v+.4
  chestg.p(field,m-chest*.86,n-1,m-chest*.77,n+2,m-chest*.36,n+chest*.75,h-2,stop,h+.2,stop-1,m+1,n+chest*.45,m+chest*.7,n-1)
  chestg.e(field,m-1,n-.6,chest*.67,3.9)
  chestg.hair(F,m-chest*.57,n,m-3,n+2,m-3,n+3)
  if(kind==='bear'){
   chestg.p(F,m-chest*.64,n,m,n+2,m+6,n,m,n+5)
  }
 }
 const brush=s.part('fur')
 const x=(four||sleep)?h-7:h+1,y=(four||sleep)?v-2:v-3
 if(kind==='dog'){
   brush.e(f.dark,x,y-1,3,2.1);brush.e(f.dark,x+3,y-1.6,1.45)
   brush.e(f.lit,x-4,y+1,.9)
 }
 if(kind==='cat'||kind==='raccoon'){
  for(let j=0;j<3;j++){
   const u=x+(four?(j-1)*4:1),w=y+(four?-1:(j-1)*2.35)
   if(four)brush.p(f.dark,u-1,w-1,u+.7,w+2,u+1,w-.9)
   else brush.p(f.dark,u-1,w,u+1.4,w-1,u+1.5,w)
  }
 }
 if(kind==='skunk'){
  brush.l(F,2,m+3,n-3,h-4,v-5,h+2,v-3)
 }
 if((kind==='fox'||kind==='hare')&&!sleep){
   brush.hair(f.edge,h-2,v-4,h+.5,v-4.5,h+1.5,v-3.5)
   brush.d(f.lit,h+2,v-2.5)
 }
 // Keep colored locks and markings inside the dark silhouette.
 for(let q=0;q<ground.length;q++){
  if(s.parts[q]!==labels[q]&&(labels[q]!==id.torso||ground[q]===K)){
   s.idx[q]=ground[q];s.parts[q]=labels[q]
  }
 }
 if(sleep)wrap(s,b)
}
function wrap(s,b){
 const {h:x,v:y,m,f,kind}=b
 const g=s.part('tail')
 if(kind==='bear'||kind==='hare'){
  const p=kind==='hare'
  g.oval(p?I:f.dark,x+7,y+2,p?4.9:3.25,p?4.5:3.1)
  g.e(p?F:f.base,x+6.7,y+.8,p?4.4:2.68,p?3.7:2.1)
  g.e(p?I:f.lit,x+5.3,y-.3,1.6,.78)
  return
 }
 const width=kind==='cat'?2.65:5
 const path=[[x+3,y-3,3.55],[x+9,y+1,width],[x+6,y+7,width+.3],[x-3,y+9,width-.65],[m+2,y+9,width-.6],[m-4,y+6,width*.54]]
 const ink=u=>kind==='raccoon'&&Math.floor(u*7)%2===0?grey:u>.74?white:colors(f)
 coat(g,path,ink,{tip:true})
 g.hair(f.edge,x+8,y,x+8,y+4,x+6,y+5)
}
export function collar(s,b){
 const {fx,fy,m,n,f,kind,four,sleep,car,bike}=b
 if(sleep)return
 const g=s.part('chest')
 const u=fx+(four?2:1),v=fy+9
 const w=Math.min(6,f.chest*.74)
 // A ruff of overlapping tapered locks bridges the jaw and chest.
 if(kind==='fox'||kind==='dog'||kind==='skunk'){
   const top=four?v-1:v
   g.p(f.bib,u-w,top-.3,u-1,top+1,u+w,top-1,u+w-.3,top+1,u+3,top+.9,u+2,top+3.1,u+.2,top+1.8,u-1,top+3,u-3,top+1,u-w,top+1.3)
   g.hair(F,u-1,top+1,u+2,top+1)
 }else if(kind==='raccoon'||kind==='hare'){
   g.e(f.bib,u,v+.75,w*.8,1.45)
   g.e(f.bib,u+2,v+1.9,1.4)
 }
}
