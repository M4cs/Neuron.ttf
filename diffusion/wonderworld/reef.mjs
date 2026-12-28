import {rocks,margin} from './air.mjs'
const designs=[[60,40,119,28],[138,22,75,50],[97,52,129,51],[42,21,68,15],[160,46,107,17],[118,8,63,46]]
function seafloor(g,sun,tint,z,top,step,colors){
 const {r,d,p,mark}=g,{i,f}=g.rng(852+step)
 mark(z,'reef')
 for(let x=-4;x<196;x+=step){
   const y=top-i(0,11)-Math.floor(8*Math.cos(x*.074))
   const v=colors[x>sun?1:0]
   r(v,x,y,step+1,108-y)
   if(f()<.48)r(v,x+2,y-i(3,10),Math.max(1,step*.32),12)
   if(f()<.51)p(v,x,y+5,x+step*.45,y-i(3,13),x+step,y+4)
 }
}
function grass(g,x,y,h,color,lit,salt){
 const {p,l}=g,{f,i}=g.rng(salt)
 for(let j=0;j<7;j++){
   const v=(f()-.5)*h*.81,b=h*(.35+.65*f()),w=i(2,5)
   p(color,x-2,y,x+v*.57-w,y-b*.56,x+v*.55,y-b*.78,x+v,y-b,x+v*.72,y-b*.74,x+v*.57+w*.53,y-b*.55,x+1,y)
   if(j%2===0)l(lit,1,x,y-1,x+v*.55-w*.4,y-b*.55,x+v*.59,y-b*.78,x+v,y-b)
 }
}
function coral(g,x,y,size,hues,salt){
 const {l,e,d}=g,{f,i}=g.rng(salt)
 function branch(u,v,angle,len,t){
   const mid=angle+f()*.34-.17
   const a=u+Math.sin(angle)*len*.37,b=v-Math.cos(angle)*len*.37
   const xx=a+Math.sin(mid)*len*.63,yy=b-Math.cos(mid)*len*.63
   const w=t>2?3:t>1?2:1
   l(hues[0],w+1,u+1,v+1,a+1,b+1,xx+1,yy+1)
   l(hues[t<=0?2:1],w,u,v,a,b,xx,yy)
   if(t>0){
     branch(xx,yy,mid+(.26+f()*.52),len*(.56+f()*.27),t-1)
     branch(xx,yy,mid-(.26+f()*.52),len*(.56+f()*.27),t-1)
     if(t>1&&f()<.5)branch(a,b,angle*.56,len*.87,t-2)
   }else{d(hues[3],xx,yy);if(g.hi)e(hues[2],xx+1,yy+1,1)}
 }
 for(let j=-1;j<2;j++)branch(x,y,j*.78,size*(.78+.26*f()),g.hi?3:2)
}
function arch(g,x,y,t){
 const {p,l,r,d,mark}=g
 const a=18,top=y-44,c=t===2?[0,2,3,12]:[1,9,11,12]
 g.features.arch=[x,top,x,y]
 mark(2,'ruin')
 for(const side of [-1,1]){
   const u=x+side*a
   r(c[0],u-5,top+13,11,28)
   r(c[1],u-5,top+13,7,28)
   r(c[2],u-4,top+14,3,21);r(c[3],u-4,top+14,1,18)
   for(let j=0;j<3;j++)r(c[j?0:2],u-6,top+15+8*j,12,1)
   for(const k of [15,37]){r(c[0],u-7,top+k,15,4);r(c[2],u-7,top+k,11);r(c[1],u-7,top+k+1,11)}
 }
 for(let j=0;j<12;j++){
   const start=j*Math.PI/12,end=(j+1)*Math.PI/12
   const corner=(angle,b)=>[x+b*Math.cos(angle),top+17-b*Math.sin(angle)]
   p(j%3?c[1]:c[0],...corner(start,23),...corner(end,23),...corner(end,13),...corner(start,13))
   l(c[0],1,...corner(start,14),...corner(start,23));l(c[2],2,...corner(start,23),...corner(end,23))
 }
 p(c[0],x-5,top-8,x+5,top-8,x+3,top+3,x-3,top+3)
 p(c[2],x-4,top-7,x+4,top-7,x+2,top+2,x-2,top+2)
 r(c[3],x-3,top-7,6);r(c[0],x-1,top-5,2,4)
 for(const [u,v] of [[x-19,top+1],[x-7,top-6],[x+9,top-5],[x+19,top+4]]){
    r(c[3],u,v,6);r(c[2],u+1,v,1,5);r(c[2],u+4,v,1,8)
 }
}
function sea(g,sun,t){
 const {mark,out,hi,d,r,dot,W,H}=g,{i,f}=g.rng(27)
 const colors=[[0,1,9,10,11,12,8],[0,9,10,11,12,7,8],[0,1,2,9,10,11,12]][t]
 const rays=Array.from({length:14},(_,j)=>[i(-59,56),f()*.67+.19,i(1,j%3===0?8:5),f()*.9+.8])
 const split=f()*.28+.16
 mark(0,'ray')
 for(let j=0;j<H;j++){
   const y=j*out
   for(let q=0;q<W;q++){
     const x=q*out,dx=x-sun
     const w=Math.sin(x*.055+y*.023)*.15+Math.sin(y*.27+x*.052)*.11
     let v=4.93-y*.035-Math.abs(dx)*.015+w
     for(const [a,s,u,intensity] of rays){
       const v0=a+(a*.006*s-split)*y
       const d=Math.abs(dx-v0)/(u*(1+y*.007))
       if(d<1)v+=intensity*(1-y*.009)*(d<.65?1:.64)
     }
     if(y<4)v+=.6
     dot(colors[Math.max(0,Math.min(6,Math.floor(v)))],q,j)
   }
 }
 mark(0,'wave')
 for(let j=0;j<128;j++){
   const x=i(-5,192),y=Math.floor(Math.pow(f(),2)*16)
   const w=i(2,13)
   if(hi||j%2===0)r(colors[i(3,6)],x,y,w)
   if(j%4===0)r(colors[5],x+w-i(1,4),y+1,i(1,7))
 }
}
export function reef(g){
 const {mark,r,d,l,e,p,row,rng}=g
 const t=row.tone,{i,f,pick}=rng(839)
 const [sx,left,gate,right]=designs[row.layout],sun=sx+i(-12,10),x0=gate+i(-5,5)
 sea(g,sun,t)
 seafloor(g,sun,t,1,90,7,t===2?[1,1]:[9,9])
 seafloor(g,sun,t,1,98,13,t===2?[0,1]:[1,9])
 mark(1,'reef')
 for(const side of [-1,1]){
   const a=side===-1?0:191,h=side<0?left:right
   p(1,a,92,a,71-h*.71,a-side*14,74-h*.71,a-side*20,73-h*.55,a-side*28,76,a-side*42,91)
   for(let j=0;j<9;j++)grass(g,a-side*i(4,34),93,i(9,22),1,9,j+200+side)
 }
 g.prop(()=>arch(g,x0,92,t))
 mark(3,'sand')
 const c=t===2?[1,9,10,11]:[9,10,11,12]
 p(c[2],0,96,37,93,74,89,104,91,131,88,164,95,192,91,192,128,0,128)
 r(c[1],0,99,192,29)
 p(c[2],0,104,69,96,151,103,181,110,140,108,82,106,32,111)
 for(let j=0;j<58;j++){
   const x=i(2,188),y=i(92,126),w=i(2,11)
   l(pick([c[0],c[2],c[3]]),1,x,y,x+w,y,x+w+2,y-1)
 }
 mark(2,'rock')
 for(const [u,v,a,b] of [[28,108,53,26],[160,103,40,18],[178,91,37,right],[7,87,33,left]])rocks(g,u,v,a,b,[0,1,9])
 for(let j=0;j<12;j++)rocks(g,j%2?i(12,52):i(140,182),i(99,118),i(9,26),i(6,21),[0,1,9])
 mark(4,'coral')
 for(const [x,y,h] of [[10,91,38],[22,83,33],[169,88,32],[189,93,35],[139,115,22],[41,111,23]])grass(g,x,y,h,9,11,x)
 for(const [x,y,b,k] of [[17,82,16,0],[172,89,18,1],[155,107,13,0],[40,104,12,1],[6,112,9,2],[187,109,10,2]]){
   coral(g,x,y,b,[[4,5,6,7],[2,3,15,8],[4,15,6,8]][k],2317+x)
 }
 mark(4,'rock')
 for(let j=-1;j<13;j++){
    const x=j*16,y=136-(Math.abs(x-96)>45?14:1)
    rocks(g,x,y,i(25,39),i(9,21),[0,1,9])
 }
 mark(4,'coral')
 for(const [x,y,h] of [[12,129,26],[26,125,21],[177,127,25],[56,127,11],[151,123,19]])grass(g,x,y,h,0,1,x+17)
 for(let j=0;j<4;j++){const x=j%2?i(142,185):i(6,45);coral(g,x,i(115,126),i(4,8),[1,5,6,7],1452+j)}
 mark(2,'water')
 for(const x of [i(28,53),i(106,168),i(79,98)]){
    const y0=i(21,47)
    for(let k=0;k<8;k++){
       const a=x+i(-6,6),b=y0+k*4
       if(k%4===2){e(11,a,b,2);e(9,a,b,1);d(12,a-1,b-1)}
       else if(g.hi||k%2===0)d(k%2?12:11,a,b)
    }
 }
 for(let j=0;j<73;j++){
    const x=i(1,190),y=i(10,94)
    if(g.hi&&x>26&&x<166)d(j%5?11:12,x,y)
 }
 g.features.horizon=90;g.features.sunbeam=[sun,0]
 margin(g,106,'sand',[55,40,137,106])
}
