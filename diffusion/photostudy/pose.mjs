/* Rasterize a measured 2D rig without image copying, sprite transforms or learned inference. */
import {W,H,N} from './quantize.mjs'

const lerp=(a,b,t)=>[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t]
const offset=(a,x,y)=>[a[0]+x,a[1]+y]

class Plot{
 constructor(bounds,background){
  this.b=bounds;this.p=Buffer.from(background);this.mask=Buffer.alloc(N);this.owner=0
  this.x=Array.from({length:W},(_,x)=>bounds.left+(x+.5)*bounds.width/W)
  this.y=Array.from({length:H},(_,y)=>bounds.top+(y+.5)*bounds.height/H)
 }
 box(l,t,r,b,color,ok){
  const x=Math.max(0,Math.floor((l-this.b.left)*W/this.b.width)),y=Math.max(0,Math.floor((t-this.b.top)*H/this.b.height))
  const u=Math.min(W,Math.ceil((r-this.b.left)*W/this.b.width)),v=Math.min(H,Math.ceil((b-this.b.top)*H/this.b.height))
  for(let j=y;j<v;j++)for(let i=x;i<u;i++)if(ok(this.x[i],this.y[j])){
   this.p[j*W+i]=color
   this.mask[j*W+i]=this.owner
  }
 }
 oval([cx,cy],rx,ry,c,inside=0){
  this.box(cx-rx,cy-ry,cx+rx,cy+ry,c,(x,y)=>{
   const r=((x-cx)/rx)**2+((y-cy)/ry)**2
   return r<=1&&r>=inside*inside
  })
 }
 dot(p,r,c){this.oval(p,r,r,c)}
 line([x,y],[u,v],d,c){
  const r=d/2,dx=u-x,dy=v-y,g=dx*dx+dy*dy||1
  this.box(Math.min(x,u)-r,Math.min(y,v)-r,Math.max(x,u)+r,Math.max(y,v)+r,c,(a,b)=>{
   const t=Math.min(1,Math.max(0,((a-x)*dx+(b-y)*dy)/g))
   return (a-x-dx*t)**2+(b-y-dy*t)**2<=r*r
  })
 }
 path(pos,w,c){for(let i=1;i<pos.length;i++)this.line(pos[i-1],pos[i],w,c)}
 tube(pos,w,c,hi=null){
  this.path(pos,w+10,0);this.path(pos,w,c)
  if(hi!=null)this.path(pos.map(q=>offset(q,-w*.12,-w*.25)),Math.max(4,w*.17),hi)
 }
 poly(points,c){
  const xs=points.map(p=>p[0]),ys=points.map(p=>p[1])
  this.box(Math.min(...xs),Math.min(...ys),Math.max(...xs),Math.max(...ys),c,(x,y)=>{
   let inShape=false
   for(let i=0,j=xs.length-1;i<xs.length;j=i++){
     if((ys[i]>y)!==(ys[j]>y)&&x<(xs[j]-xs[i])*(y-ys[i])/(ys[j]-ys[i])+xs[i])inShape=!inShape
   }
   return inShape
  })
 }
}
function wheel(p,s,i){
 const [cx,cy,rx,ry]=s.wheels[i]
 const mid=[cx,cy],at=(a,r)=>offset(mid,rx*r*Math.cos(a),ry*r*Math.sin(a))
 p.owner=2
 const disc=s.disc&&i===1
 if(disc){
  p.oval(mid,rx,ry,0)
  if(s.disc==='stripe'){
   for(let r of [.85,.59,.33])p.oval(mid,rx*r,ry*r,7,1-.135/r)
   p.oval(mid,rx*.89,ry*.89,6,.96)
  }else{
   for(let j=0;j<2;j++){
     const t=j*Math.PI+(s.disc==='polo'?.3:-.4)
     p.poly([mid,...Array.from({length:9},(_,k)=>at(t+.18*k,.86))],s.disc==='polo'?5:10)
     p.line(at(t+.32,.33),at(t+.32,.84),8,s.disc==='polo'?6:11)
   }
  }
 }else{
  for(let j=0;j<16;j++)p.line(mid,at((j+.2)*Math.PI/8,.96),4,j%2?1:12)
 }
 p.oval(mid,rx+4,ry+4,0,.785)
 p.oval(mid,rx-3,ry-3,s.disc==='stripe'?1:s.disc?1:4,.90)
 p.oval(mid,rx*.87,ry*.87,s.disc?10:12,.94)
 p.path(Array.from({length:11},(_,k)=>at(3.75+k*.12,1)),5,12)
 p.dot(mid,13,0);p.dot(mid,7,12)
}
function chassis(p,s){
 p.owner=2
 const [f,r]=s.dir===1?[s.wheels[1],s.wheels[0]]:s.wheels,mid=s.hub
 const [,tone,hi]=s.frame
 p.tube([r,s.rear,s.seat],10,1,hi)
 p.tube([r,mid,s.rear],12,tone,hi)
 if(s.disc===null){
   for(const o of [0,23]){
     const path=Array.from({length:14},(_,k)=>{
       const q=lerp(s.fork,s.rear,k/13)
       return offset(q,0,22+o-44*Math.sin(k*Math.PI/13))
     })
     p.tube(path,7,tone)
   }
 }else p.tube([s.fork,s.rear],14,tone,hi)
 p.tube([f,s.fork,s.bar],12,tone,hi)
 p.tube([s.fork,mid],16,tone,hi)
 if(s.disc==='stripe')p.tube([s.fork,lerp(s.fork,mid,.6)],9,11,12)
 p.tube([offset(s.seat,-38,-3),s.seat,offset(s.seat,36,-6)],12,1,12)
 const grips=[s.farArm[3],...(s.mallet?[offset(s.bar,-53,-4)]:[s.nearArm[3]])]
 for(const g of grips)p.tube([s.bar,g],9,tone,hi)
 if(s.disc==='aero'){
   const g=s.nearArm[3]
   p.tube([g,offset(g,-25,-3),offset(g,-29,-29),offset(g,-13,-42),offset(g,28,-34)],10,1,hi)
 }
 p.dot(mid,22,0);p.dot(mid,17,1);p.dot(mid,13,0)
 for(const q of [s.nearLeg[3],s.farLeg[3]]){
   p.tube([mid,q],8,1,12)
   p.line(offset(q,-21,9),offset(q,21,9),13,0)
   p.line(offset(q,-15,11),offset(q,15,11),5,10)
 }
 p.dot(mid,7,12)
 if(s.mallet){
  p.tube([s.nearArm[3],s.mallet],6,15)
  p.tube([offset(s.mallet,-12,14),offset(s.mallet,12,-14)],12,1,12)
 }
}
const bodyPaint=(actor,s)=>actor==='frog'?[9,13,14,8]:actor==='fox'?[4,5,6,8]:actor==='robot'?[1,9,11,12]:[4,5,6,7]
function leg(p,s,actor,near){
 p.owner=1
 const [hip,knee,ankle,pedal]=near?s.nearLeg:s.farLeg
 const skin=bodyPaint(actor,s)
 const d=near?1:.83
 p.tube([hip,knee],37*d,skin[near?2:0],near?skin[3]:null)
 p.tube([knee,ankle],28*d,skin[near?2:1],near?skin[3]:null)
 p.tube([hip,lerp(hip,knee,.70)],s.shorts*d,near?1:0,near?s.trim:null)
 if(actor==='robot'){
  p.dot(knee,23,0);p.dot(knee,17,skin[near?2:1]);p.dot(knee,8,1)
 }
 p.tube([lerp(knee,ankle,.86),ankle],29*d,near?12:9)
 const tip=offset(pedal,s.dir*31,-6),heel=offset(pedal,-s.dir*23,-8)
 p.tube([ankle,heel,tip],17*d,near?1:0,near?12:null)
}
function arm(p,s,actor,near){
 p.owner=1
 const [a,b,c,g]=near?s.nearArm:s.farArm
 const color=bodyPaint(actor,s)
 p.tube([a,b,c,g],near?25:21,color[near?2:1],near?color[3]:null)
 p.tube([a,lerp(a,b,.43)],near?43:36,near?s.jersey[1]:s.jersey[0],near?s.trim:null)
 if(actor==='robot'){p.dot(b,20,0);p.dot(b,13,11);p.dot(b,6,1)}
 p.tube([c,g],19,near?1:0,near?11:null)
 p.dot(g,16,0);p.dot(g,10,near?7:6)
}
function face(p,s,actor){
 const [xx,yy]=s.head,dir=s.dir
 const M=(x,y)=>[xx+x*dir,yy+y]
 const poly=(coords,c)=>p.poly(coords.map(([x,y])=>M(x,y)),c)
 const dot=(x,y,r,c)=>p.dot(M(x,y),r,c)
 const path=(coords,w,c)=>p.path(coords.map(([x,y])=>M(x,y)),w,c)
 const eye=(x,y)=>{dot(x,y,15,0);dot(x,y,10,8);dot(x+5,y+2,8,0);dot(x+2,y-2,3.8,8)}
 if(actor==='fox'){
  poly([[-61,-30],[-73,-100],[-8,-62],[39,-88],[39,-38],[84,1],[31,53],[-40,53],[-71,13]],0)
  poly([[-52,-30],[-62,-84],[-8,-47],[29,-70],[31,-34],[73,3],[29,42],[-35,46],[-62,11]],6)
  poly([[-49,-64],[-44,-26],[-21,-45]],4)
  poly([[-55,1],[-22,15],[17,1],[72,5],[29,45],[-23,40]],8)
  poly([[-42,20],[7,26],[31,18],[8,37],[-26,34]],7)
  eye(23,-13);dot(68,4,10,0)
  path([[56,16],[42,21],[33,17]],5,0)
 }else if(actor==='frog'){
  p.oval(M(0,3),75,55,0);p.oval(M(0,1),67,49,13)
  p.oval(M(4,11),63,34,14);p.oval(M(7,24),48,21,8)
  for(let x of [-28,30]){
    dot(x,-37,33,0);dot(x,-37,26,14);eye(x+5,-36)
  }
  path([[-25,4],[-5,15],[28,13],[59,3]],6,0);dot(37,-3,4,0);dot(52,-5,4,0)
 }else if(actor==='robot'){
  path([[-24,-52],[-33,-82]],10,0);dot(-33,-82,14,0);dot(-33,-82,9,5)
  p.tube([M(-23,-5),M(22,-5)],98,10,12)
  poly([[-47,-25],[-30,-42],[47,-42],[68,-22],[68,14],[51,28],[-32,26],[-47,16]],0)
  for(const x of [4,43]){dot(x,-6,14,9);dot(x,-6,10,11);dot(x+3,-9,5,12)}
  dot(-56,0,21,0);dot(-56,0,14,1);dot(-56,0,8,7)
  path([[-2,34],[32,34]],6,8)
 }else{
  p.oval(M(2,-3),39,49,0);p.oval(M(5,-2),33,42,6)
  poly([[24,-9],[49,11],[30,17],[19,28],[2,17]],7)
  path([[4,1],[40,-2]],13,0);path([[14,1],[23,0]],5,11)
  path([[29,24],[14,22]],4,4)
  p.oval(M(-6,-30),55,32,0);p.oval(M(-6,-31),48,25,s.helmet)
  path([[-39,-36],[-20,-47],[6,-46]],7,8)
  path([[-43,-17],[48,-21]],9,0);path([[0,-23],[56,-27]],6,s.trim)
 }
}
export function render(view,bounds,background,actor='rider',bike=view){
 const s=view,p=new Plot(bounds,background)
 const [f,r]=s.wheels
 for(const q of [f,r])p.oval([q[0],q[1]+q[3]+6],q[2]*1.27,8,1)
 if(actor==='fox'){
  p.owner=1
  const base=s.hip,tail=[base,offset(base,-s.dir*96,-21),offset(base,-s.dir*139,-80),offset(base,-s.dir*176,-91)]
  p.tube(tail,47,6,7);p.tube([tail[2],tail[3]],41,8)
 }
 wheel(p,s,0);wheel(p,s,1)
 leg(p,s,actor,false);arm(p,s,actor,false)
 chassis(p,bike)
 p.owner=1
 p.tube([s.neck,s.hip],s.torsoWidth,s.jersey[1],s.jersey[2])
 p.tube([lerp(s.neck,s.hip,.82),s.hip],s.torsoWidth*.97,1)
 p.path([lerp(s.neck,s.hip,.11),lerp(s.neck,s.hip,.60)],11,s.trim)
 p.path([lerp(s.neck,s.hip,.25),lerp(s.neck,s.hip,.50)].map(pt=>offset(pt,4,-s.torsoWidth*.36)),7,s.jersey[3])
 p.tube([s.neck,s.head],34,bodyPaint(actor,s)[1])
 leg(p,s,actor,true);face(p,s,actor);arm(p,s,actor,true)
 return {pixels:p.p,owners:p.mask}
}
