import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P} from '../varcast/surface.mjs'
export {face} from './heads.mjs'
const jackets={
 courier:[B,O,Y,F],willow:[N,A,C,I],angora:[S,V,U,P],jack:[B,R,O,Y],snowshoe:[S,N,I,F],patch:[N,L,G,Y]
}
export function back(s,b){
 const a=b.a,[x,y]=a.tail,[u,v]=a.neck
 const g=s.part('detail'),fur=b.rabbit==='snowshoe'?F:I
 const [under,coat,trim]=jackets[b.rabbit]
 const r=b.rabbit==='angora'?6:b.rabbit==='jack'?3.8:4.6
 for(const [z,d] of [[1,-2],[3,0],[2,2],[-2,-1]])g.e(K,x+z,y+d,3.45)
 g.oval(fur,x,y,r,r-.5);g.e(F,x+.8,y-1,r-.9,r-1.2)
 for(const [z,d] of [[1,-2],[3,0],[2,2],[-2,-1]])g.e(F,x+z,y+d,2.5)
 g.hair(I,x-1,y+1,x+1,y+2,x+3,y)
 if(b.rabbit==='courier'){
  g.fill(B,u+5,v-5,u+12,v-4,u+15,v+1,u+15,v+8,u+10,v+9,u+5,v+4)
  g.p(O,u+7,v-3,u+11,v-3,u+14,v+2,u+13,v+5,u+8,v+5)
  g.l(B,2,u+7,v+2,u+14,v+1);g.r(Y,u+10,v+1,u+12,v+3);g.d(F,u+11,v+1)
 }else{
  const t=b.rabbit==='jack'?26:20
  g.fill(under,u-2,v,u+5,v-3,u+11,v-2,u+t-4,v-5+b.bend,u+t,v-3+b.bend,u+t-5,v,u+t,v+3,u+t-8,v+2,u+10,v+2,u+4,v+1)
  g.p(coat,u+4,v-1,u+13,v-1,u+t-3,v-4+b.bend,u+t-7,v,u+t-4,v+1,u+12,v+1)
  g.l(trim,1,u+10,v,u+17,v-2+b.bend)
  g.hair(F,u+11,v-1,u+16,v-3+b.bend)
 }
}
export function torso(s,b){
 const g=s.part('torso'),h=s.part('neck')
 const [deep,base,lit,hi]=b.ink
 const [dark,coat,trim]=jackets[b.rabbit]
 const [x,y]=b.a.hip,[u,v]=b.a.neck,[a,d]=b.a.face
 const w=b.wide+1
 g.oval(deep,x,y-2,w+1,4.6);g.e(base,x-1,y-3,w,4)
 g.stroke(base,w+4,u,v,x,y-3)
 g.fill(dark,u-w+1,v-1,u+3,v-4,u+w,v,x+w,y-1,x-3,y,u-w,v+5)
 g.p(coat,u-w+1,v,u+2,v-3,u+w-1,v+1,x+w-2,y-2,x-3,y-2)
 g.l(trim,1,u+w-1,v+2,x+w-1,y-1,x+1,y-1)
 g.p(F,u-w,v+1,u-2,v,u,v+5,x-3,y-2,u-w+2,v+5)
 g.l(hi,1,u-w,v,u-4,v+4)
 if(b.rabbit==='jack'){g.l(I,2,u+1,v+1,x+4,y-3);g.l(K,1,u,v+1,x+3,y-3)}
 if(b.rabbit==='angora'||b.rabbit==='snowshoe')for(let i=-4;i<6;i+=3)g.e(I,u+i,v,2.2)
 if(b.rabbit==='courier')g.stroke(B,1,u+4,v,x-5,y-2)
 h.stroke(lit,5,u,v,a,d+4)
 h.stroke(trim,2,u-4,v,u+5,v-1);h.l(F,1,u-3,v-1,u+2,v-2)
 h.oval(B,u-4,v+1,1.3);h.d(Y,u-4,v+1)
}
export function leg(s,b,side){
 const near=side==='near'
 const g=s.part(side+'Leg'),f=s.part(side+'Foot')
 const [deep,base,lit,hi]=b.ink,[dark,coat,trim]=jackets[b.rabbit]
 const [x,y]=b.a.hip,[u,v]=b.a[side+'Knee'],[a,d]=b.a[side+'Foot']
 const r=b.rabbit==='jack'?4:b.rabbit==='angora'||b.rabbit==='snowshoe'?6:5
 // A round haunch folds over the seat and a long hock reaches the peg.
 g.stroke(near?base:deep,r+1,x,y-2,u,v)
 g.oval(near?base:deep,x-2,y-2,r+1,r+.4)
 g.e(near?lit:base,x-3,y-3,r,r-.9)
 g.l(hi,1,x-r,y-4,x-3,y-r-1,x,y-r-1)
 g.stroke(near?dark:deep,4,u,v,a,d-2)
 g.l(near?coat:base,2,u+1,v,a+1,d-4);g.hair(trim,u+1,v,a+1,d-4)
 g.oval(near?deep:dark,u,v,3,2.8);g.e(near?lit:base,u-1,v-.5,2.4,2.1)
 g.hair(F,u-2,v-1,u,v-2)
 const boot=b.rabbit==='snowshoe'?F:near?coat:N
 f.fill(boot,a-8,d,a-6,d-2,a-3,d-2,a-2,d-4,a+1,d-3,a+2,d+1,a-6,d+1)
 f.l(F,1,a-7,d-1,a-5,d-2,a-3,d-1)
 f.l(K,1,a-7,d+1,a+2,d+1)
 f.l(I,1,a-3,d-3,a,d-3);f.d(Y,a,d-2)
}
export function arm(s,b,side){
 const near=side==='near'
 const [dark,coat,trim]=jackets[b.rabbit],[deep,base,lit,hi]=b.ink
 const [x,y]=b.a[side+'Shoulder'],[u,v]=b.a[side+'Elbow'],[a,d]=b.a[side+'Grip']
 const g=s.part(side+'Arm')
 const w=b.rabbit==='jack'?3:b.rabbit==='angora'?5:4
 g.stroke(near?coat:dark,w+1,x,y,u,v)
 g.stroke(near?base:deep,w,u,v,a+1,d)
 g.l(near?lit:base,1,u-1,v-1,a+2,d-1)
 const j=Math.round((u*2+a)/3),h=Math.round((v*2+d)/3)
 g.stroke(near?coat:dark,w+1,x,y,u,v,j,h)
 g.l(near?trim:coat,2,x-1,y-1,u-1,v-1,j-1,h-1)
 if(near){
   g.oval(dark,x,y,3.7,3.1);g.e(coat,x,y-.5,3.1,2.6)
   g.l(trim,1,x-2,y-2,x,y-3,x+2,y-2)
   if(b.rabbit==='courier')g.l(F,1,x-1,y-1,x,y,x+2,y-1)
   if(b.rabbit==='snowshoe'||b.rabbit==='angora')g.e(F,j-1,h-1,2)
   if(b.rabbit==='jack')g.l(Y,1,x,y-1,u,v-1)
 }
}
export function hands(s,b){
 for(const side of ['far','near']){
   const [x,y]=b.a[side+'Grip'],g=s.part(side+'Hand',x,y)
   const [deep,base,lit,hi]=b.ink
   g.oval(deep,0,0,2.6,2.25)
   g.e(base,.2,-.4,2.6,2.1)
   g.e(lit,-.6,-.7,2.1,1.55);g.e(F,-1,-1,1.5,1)
   g.l(deep,1,0,1,1,0)
   g.d(hi,-2,0);g.pin(P,-1,1)
 }
}
