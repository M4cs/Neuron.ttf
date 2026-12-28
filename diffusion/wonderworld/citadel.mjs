import {stars,cloud,ribbon,range,rocks,margin} from './air.mjs'
// Base location, half-span, satellite location, pale moon, spire positions and heights.
const designs=[
 [132,65,39,31,79,58,24,[[-.74,21],[-.45,30],[-.22,44],[0,56],[.29,39],[.61,33],[.85,20]]],
 [65,66,27,153,70,125,21,[[-.82,21],[-.42,44],[-.08,57],[.25,48],[.77,27]]],
 [119,67,47,24,67,49,25,[[-.81,29],[-.56,43],[-.23,26],[.23,29],[.47,54],[.77,33]]],
 [63,70,42,160,63,130,22,[[-.81,23],[-.62,29],[-.29,36],[.04,48],[.32,57],[.67,39],[.89,26]]],
 [132,63,40,45,69,78,20,[[-.8,26],[-.58,42],[-.2,31],[.14,43],[.48,48],[.73,31]]],
 [70,68,48,163,79,134,24,[[-.77,28],[-.49,41],[-.24,28],[.1,56],[.32,35],[.63,33],[.81,20]]]
]
const materials=[
 {stone:[1,9,12,8],roof:[0,9,10,11],rock:[0,1,9,10],halo:7,lamp:7,sky:[0,10,16,11,36,12,58,8],cloud:[10,12,8],dot:5},
 {stone:[0,4,6,7],roof:[0,1,2,3],rock:[0,1,4,5],halo:8,lamp:8,sky:[0,1,13,2,27,3,40,15,53,6,67,7],cloud:[2,5,7],dot:15},
 {stone:[1,2,3,12],roof:[0,1,9,10],rock:[0,1,2,3],halo:15,lamp:7,sky:[0,0,13,1,29,9,43,10,59,11,68,12],cloud:[2,3,12],dot:7}
]
function crag(g,x,y,a,b,c,salt){
 const {mark,p,l,r,e}=g,{i,f}=g.rng(salt)
 mark(2,'island')
 p(c[0],x-a,y,x+a,y,x+a*.8,y+7,x+a*.28,y+b*.64,x+a*.16,y+b,x-a*.17,y+b*.7,x-a*.58,y+14)
 let j=0
 for(let u=-a;u<a;){
   const w=i(3,8),h=(1-Math.abs(u)*.72/a)*b*(.55+f()*.64)
   p(c[0],x+u-2,y,x+u+w+2,y,x+u+w-1,y+h*.66,x+u+w*.52,y+h+3,x+u,y+h*.57)
   p(c[u<0?2:1],x+u-1,y,x+u+w-1,y,x+u+w-3,y+h*.61,x+u+2,y+h*.87)
   l(c[u<0?3:2],1,x+u,y+4,x+u+.7,y+h*.37,x+u+2,y+h*.46)
   if(j%2===0)r(c[1],x+u+1,y+2,w,3)
   u+=w;j++
 }
 r(c[0],x-a-1,y-2,a*2+3,5)
 r(c[2],x-a,y-2,a*2+1,2)
 for(let j=0;j<a/2;j++){
   const u=x+i(-a,a),t=i(-3,1)
   e(c[1],u,y+t,3,2);r(c[3],u-2,y+t-2,3)
 }
}
function windows(g,x,y,w,h,m,salt){
 const {mark,r,l,d}=g,{f}=g.rng(salt)
 mark(2,'window')
 for(let j=3;j<h-3;j+=6){
    for(let u=2;u<w-1;u+=4){
        const q=x+u,z=y+j
        r(m.stone[0],q,z,2,3);d(m.stone[0],q,z-1)
        if(f()<.55){r(m.lamp,q,z+1,1,2);d(m.lamp,q,z)}
    }
 }
}
function tower(g,x,y,h,w,m,salt,flag=false){
 const {r,l,d,mark,p}=g
 const [shadow,dark,mid,light]=m.stone
 const [outline,c0,c1,c2]=m.roof
 const h0=Math.round(Math.min(h*.48,w*1.53)),v=y-h+h0
 mark(2,'tower')
 r(shadow,x-w*.5-1,v-1,w+2,y-v+3);r(mid,x-w*.5,v,w,y-v)
 r(dark,x+w*.12,v,w*.39,y-v);r(light,x-w*.5,v+1,1,y-v-2)
 r(shadow,x-w*.5,v+3,w);r(dark,x-w*.5,v+4,w*.57)
 if(h>26){r(shadow,x-w*.5-2,v+7,w+4,2);r(light,x-w*.5-1,v+7,w*.7)}
 windows(g,x-w*.5,v,w,y-v,m,salt)
 mark(2,'turret')
 p(outline,x-w*.75-1,v+2,x-w*.37,v-h0*.34,x,y-h-1,x+w*.37,v-h0*.34,x+w*.75+1,v+2)
 p(c1,x-w*.67,v,x,y-h+1,x+w*.63,v)
 p(c0,x,y-h+1,x+w*.59,v,x+1,v)
 l(c2,1,x-1,y-h+4,x-w*.6,v)
 r(light,x-w*.57,v+2,w*.91)
 d(m.halo,x,y-h-1)
 if(flag){
    l(outline,1,x,y-h-6,x,y-h)
    p(m.dot,x+1,y-h-6,x+10,y-h-4,x+6,y-h-3,x+9,y-h-1,x+1,y-h-2)
    l(m.halo,1,x+1,y-h-6,x+5,y-h-5)
 }
}
function fort(g,x,y,a,m){
 const {r,l,e,d,p,mark}=g
 const [shadow,dark,mid,light]=m.stone
 mark(2,'wall')
 r(shadow,x-a,y-13,2*a,14);r(dark,x-a+1,y-12,2*a-2,10);r(mid,x-a+2,y-12,a-1,9)
 for(let i=-a;i<a;i+=5){
    r(shadow,x+i,y-16,4,4);r(mid,x+i+1,y-15,2,3)
    r(light,x+i,y-15,2)
    if(i%3===0)r(shadow,x+i+1,y-9,1,4)
 }
 r(light,x-a,y-13,2*a)
 r(dark,x-a,y-11,2*a)
 for(let u=-a+3;u<a-2;u+=6){
   if(Math.abs(u)<7)continue
   r(shadow,x+u,y-9,2,4)
   d(light,x+u+1,y-6)
   r(shadow,x+u-1,y-3,4)
   r(mid,x+u+2,y-5,3)
 }
 mark(2,'arch')
 e(light,x,y-8,7,7);r(light,x-7,y-7,15,6)
 e(shadow,x,y-8,6,6);r(shadow,x-6,y-8,13,7)
 e(m.lamp,x,y-7,3,4);r(m.lamp,x-3,y-7,7,6)
 for(let j=-2;j<=2;j+=2)r(dark,x+j,y-11,1,10)
 r(dark,x-4,y-8,9)
 for(const side of [-1,1]){
   const u=x+side*(a-2)
   tower(g,u,y-1,21,8,m,u+16)
 }
}
function chain(g,x,y,a,s,t,m){
 const {mark,l,r,d}=g
 const left=x<s?x+a-4:s+11,right=x<s?s-11:x-a+4
 const top=x<s?y-2:t-2,last=x<s?t-2:y-2
 const h=q=>top+(last-top)*q+Math.sin(Math.PI*q)*6
 mark(2,'bridge')
 const n=Math.max(3,Math.round((right-left)/3))
 let v=left,w=top
 for(let j=1;j<=n;j++){
   const u=left+j*(right-left)/n,b=h(j/n)
   l(0,3,v,w,u,b);l(m.stone[2],1,v,w-1,u,b-1)
   l(m.stone[1],1,v,w-5,u,b-5)
   if(j%2===0)l(0,1,u,b-4,u,b)
   v=u;w=b
 }
}
export function citadel(g){
 const {row,mark,e,p,l,r,d}=g,{i,pick}=g.rng(8312)
 const [cx,cy,A,dx,dy,mx,my,towers]=designs[row.layout]
 const x=cx+i(-5,5),y=cy+i(-2,3),a=A+i(-2,2),sx=dx+i(-4,4),sy=dy+i(-6,6)
 const m=materials[row.tone]
 g.bands(...m.sky)
 if(row.tone!==0)stars(g,0,56,38)
 const moon=[mx+i(-4,4),my+i(-4,4),i(10,15)]
 g.prop(()=>{
   const [u,v,q]=moon;mark(0,'moon')
   e(m.stone[3],u,v,q+1);e(8,u,v,q)
   e(row.tone===1?7:12,u+4,v+3,q*.35,q*.25)
   e(row.tone===1?7:12,u-4,v-5,2)
   g.features.moon=moon
 })
 ribbon(g,33,64,[m.cloud[0],m.cloud[2]],16)
 for(let j=0;j<8;j++)cloud(g,i(-6,198),i(45,70),i(34,75),i(6,16),m.cloud,178+j)
 mark(1,'island')
 for(let j=0;j<5;j++){
   const u=i(6,186),v=i(32,61)
   if(Math.abs(x-u)<a||Math.abs(u-moon[0])<moon[2])continue
   p(m.rock[2],u-7,v,u+8,v-1,u+3,v+7,u,v+13,u-2,v+4)
   r(m.rock[3],u-6,v-2,13,2);r(m.rock[2],u-1,v-8,3,7)
 }
 chain(g,x,y,a,sx,sy,m)
 crag(g,sx,sy,15,18,m.rock,353)
 tower(g,sx-5,sy-3,25,8,m,700,true);tower(g,sx+6,sy,16,6,m,731)
 crag(g,x,y,a,30,m.rock,352)
 mark(2,'wall')
 r(m.stone[1],x-a*.77,y-21,a*1.54,19);r(m.stone[2],x-a*.58,y-24,a*1.15,23)
 for(const [j,[u,h]] of [...towers.entries()].sort((p,q)=>q[1][1]-p[1][1])){
    const H=Math.min(y-10,h+i(-4,3)),w=H>=45?14:H>=34?10:8
    tower(g,x+u*a,y-2,H,w,m,190+j,H>=43)
 }
 fort(g,x,y,a-4,m)
 mark(2,'waterfall')
 for(const side of [-1,1]){
    const u=x+Math.round(side*a*.68),w=side===-1?4:2
    for(let j=0;j<w;j++){
      const q=u+j
      r(j===0?11:j%2?10:12,q,y,1,i(18,41))
      for(let k=0;k<7;k++)r(pick([11,12,8]),q,y+i(1,37),1,i(1,3))
    }
 }
 for(let j=0;j<8;j++){
    const q=i(-8,198);cloud(g,q,i(91,105),i(35,73),i(9,14),m.cloud,419+j)
 }
 mark(3,'ground')
 r(m.rock[0],0,102,192,26)
 r(m.rock[1],0,103,192,25)
 for(let j=0;j<4;j++){
    const y=103+j*5,w=15+6*j
    for(let k=-w*(j%2)*.5;k<192;k+=w){
       r(pick([m.rock[1],m.rock[2]]),k,y,w-1,3)
       r(m.rock[3],k,y,w-2)
       r(m.rock[0],k,y+4,w)
    }
 }
 mark(4,'wall')
 for(const s of [0,1]){
   const u=s===0?0:157
   r(m.rock[0],u,97,35,13);r(m.rock[1],u,99,35,6);r(m.stone[2],u,97,35)
   for(let j=0;j<3;j++){
     const q=u+11*j
     r(m.rock[0],q,90,9,11);r(m.rock[1],q+1,91,6,6);r(m.stone[3],q+1,91,6)
     rocks(g,u+j*14,127,21,i(8,15),m.rock)
   }
 }
 margin(g,112,'battlement',[43,33,149,112]);g.features.horizon=102
 g.features.castle=[x-a,y-58,x+a,y];g.features.satellite=[sx,sy]
}

