import {cloud,range,ribbon,mirror,ripples,margin,rocks} from './air.mjs'
const places=[
 [38,144,101,1,58,-1],
 [151,50,83,1,48,1],
 [28,107,157,0,53,1],
 [137,65,55,0,61,-1],
 [81,152,26,0,47,-1],
 [167,48,101,1,55,1]]
const skies=[
 {sky:[0,1,20,2,31,3,47,15,55,6,63,7],cloud:[1,2,3],far:2,mid:1,glass:7,wall:4,rain:3,boat:[2,6,7,8],glow:6,ray:7},
 {sky:[0,0,27,1,47,9,61,10],cloud:[0,1,9],far:9,mid:1,glass:7,wall:9,rain:10,boat:[1,9,11,12],glow:10,ray:12},
 {sky:[0,1,14,9,37,10,57,11,64,12],cloud:[1,9,10],far:10,mid:9,glass:8,wall:1,rain:11,boat:[9,10,12,8],glow:11,ray:12}
]
function house(g,x,y,w,h,c,seed){
 const {mark,r,p,d,l}=g,{i,f}=g.rng(seed)
 mark(1,'house')
 r(0,x-1,y-h,w+2,h);r(c.wall,x+1,y-h+1,w-3,h-2)
 r(c.mid,x+w*.61,y-h+2,w*.35,h-2)
 r(0,x+1,y-h-4,3,6)
 mark(1,'roof')
 p(0,x-3,y-h+2,x+w*.34,y-h-6,x+w,y-h-3,x+w+2,y-h+2)
 l(c.rain,1,x-3,y-h,x+w*.34,y-h-6,x+w-1,y-h-3)
 mark(1,'window')
 for(let v=y-h+4;v<y-3;v+=5){
    for(let u=x+2;u<x+w-2;u+=4){
       const ink=f()>.38?c.glass:6
       r(0,u-1,v-1,4,5);r(ink,u,v,2,3);d(6,u,v+2)
    }
 }
}
function crane(g,x,y,s,c){
 const {mark,l,r,d,p}=g
 const u=q=>x+q*s
 mark(1,'tower')
 l(0,2,u(-5),y,u(1),y-29,u(6),y)
 l(0,2,u(-10),y-28,u(29),y-28)
 l(0,1,u(-9),y-29,u(1),y-40,u(29),y-29);r(0,x,y-42,2,16)
 l(c.rain,1,u(-9),y-29,u(26),y-29)
 for(let j=0;j<5;j++)l(0,1,u(-4),y-4-4*j,u(5),y-9-4*j)
 r(1,u(-10),y-27,6,6);r(0,x-4,y-30,9,7);r(c.glass,x-3,y-27,6,2)
 l(0,1,u(22),y-27,u(22),y-10)
 r(0,u(22)-2,y-12,5,4);d(5,x,y-43)
}
function beacon(g,x,y,h,c,s){
 const {mark,r,d,p,e,l}=g
 const top=y-h
 g.features.beacon=[x,top,x,y]
 mark(2,'beacon')
 p(0,x-11,y,x-5,top+13,x+5,top+13,x+11,y)
 p(12,x-9,y,x-4,top+13,x+2,top+13,x+6,y)
 p(c.mid,x+2,top+13,x+4,top+13,x+9,y,x+4,y)
 for(let j=0;j<2;j++){
   const v=top+19+j*(h-17)*.45,w=5+j*1.9
   p(4,x-w,v,x+w,v,x+w+1,v+8,x-w-1,v+8)
   p(5,x-w,v,x+2,v,x+2,v+8,x-w-1,v+8)
   r(6,x-w,v,2,7);r(0,x-1,v-3,2,4)
 }
 r(0,x-2,y-7,5,8);r(c.glass,x-1,y-6,2,2)
 r(0,x-8,top+12,17,4);r(6,x-7,top+13,10)
 for(let j=-8;j<=8;j+=4)r(0,x+j,top+9,1,5)
 r(0,x-8,top+9,17)
 r(0,x-5,top+4,11,9)
 r(c.glass,x-4,top+5,9,7);r(8,x-3,top+5,4,7)
 p(0,x-7,top+4,x,top-2,x+7,top+4);p(5,x-6,top+3,x,top-1,x+5,top+3)
 l(0,1,x,top-6,x,top);d(5,x,top-6)
 r(c.ray,x-8,top+7,17);r(8,x-5,top+8,11)
 g.star(x+2*s,top+7,2,8,c.ray)
}
function sail(g,x,y,s,k,c){
 const {mark,l,r,p,d}=g
 const u=v=>x+s*v
 const [shad,near,lit,white]=c.boat
 g.features.boat=[x-26,y-43,x+26,y]
 mark(2,'boat')
 l(0,2,u(0),y-47,u(0),y-3);l(lit,1,u(-1),y-45,u(-1),y-6)
 p(0,u(1),y-43,u(5),y-39,u(21),y-12,u(2),y-12)
 p(lit,u(2),y-41,u(9),y-31,u(19),y-14,u(2),y-14)
 p(white,u(2),y-40,u(11),y-23,u(14),y-15,u(6),y-15)
 p(0,u(-3),y-40,u(-21),y-10,u(-9),y-13,u(-3),y-12)
 p(near,u(-4),y-36,u(-19),y-12,u(-9),y-15,u(-4),y-14)
 l(lit,1,u(-5),y-35,u(-17),y-14)
 l(0,1,u(-22),y-6,u(0),y-45,u(24),y-10)
 l(shad,1,u(2),y-31,u(11),y-24)
 p(5,u(-1),y-47,u(-10),y-46,u(-1),y-43)
 r(0,x-11,y-11,18,8);r(lit,x-10,y-11,16)
 for(let j=0;j<3;j++)r(7,x-8+j*5,y-9,3,2)
 p(0,u(-26),y-9,u(8),y-6,u(26),y-11,u(18),y-1,u(-15),y)
 p(shad,u(-21),y-7,u(10),y-5,u(21),y-8,u(17),y-3,u(-14),y-2)
 l(white,1,u(-24),y-9,u(8),y-6,u(25),y-10)
 l(5,1,u(-15),y-2,u(18),y-3)
 for(let j=0;j<4;j++)r(j%2?lit:shad,x-19+8*j,y+j%2,12)
 for(let j=0;j<8;j++)r(j%3?shad:lit,x+(j*13)%31-16,y+2+j,2+(j*17)%7)
}
export function harbor(g){
 const {row,mark,r,p,l,d,e}=g,{i,pick,f}=g.rng(7128)
 const [u,v,cr,city,h,a]=places[row.layout],c=skies[row.tone]
 const x=u+i(-6,6),y=i(73,78),height=h+i(-4,4),sun=y-height+7
 const dir=x<95?1:-1
 const bx=v+i(-8,8),by=i(88,94)
 g.bands(...c.sky)
 ribbon(g,17,59,[c.cloud[0],c.cloud[1],c.cloud[2]],34)
 for(let j=0;j<8;j++)cloud(g,i(-9,200),i(5,31),i(32,95),i(8,25),c.cloud,806+j)
 // The beam cuts across banks of fog. Its height varies with the beacon.
 mark(0,'fog')
 for(let j=0;j<14;j++){
    const t=(j-7)/7,len=63+i(0,11)
    if(j%3)l(c.ray,1,x,sun,x+dir*len,sun+Math.round(t*6))
 }
 for(let j=0;j<24;j++){
    const q=i(8,65),b=sun+i(-4,5)
    r(c.rain,x+q*dir,b,i(2,7))
 }
 range(g,78,18,1.8,c.far,6357)
 mark(1,'house')
 for(let j=0;j<24;j++){
    const u=j*9-4,w=i(7,14),h=i(7,16)
    r(c.mid,u,y-h,w,h)
    for(let k=0;k<h/4;k++)if(f()>.45)r(c.glass,u+2,y-h+2+k*3,i(2,4))
 }
 crane(g,cr,y-1,cr<115?1:-1,c)
 const base=x<82?126:7
 for(let j=0;j<(city?5:3);j++)house(g,base+14*j,y-2,i(12,21),i(9,19),c,j+3433)
 beacon(g,x,y-4,height-4,c,dir)
 mark(2,'rock')
 for(let j=0;j<9;j++)rocks(g,x+(j-4)*8,y+1,i(10,21),i(4,10),[0,1,c.wall])
 mark(2,'pier')
 r(0,0,y-1,192,3)
 for(let j=0;j<195;j+=15){r(0,j,y-4,2,4);r(j%2?7:6,j+1,y-2,5)}
 mirror(g,y+2,9,[0,1,1,2,4,5,6,6,7,9,10,10,11,9,2,3])
 ripples(g,y+3,105,[1,9,c.rain],92)
 mark(2,'reflection')
 for(let j=0;j<35;j++){
   const xx=pick([x,x,x,base+i(2,52)]),yy=i(y+2,102)
   r(pick([c.glow,7,6,5]),xx+i(-5,5),yy,i(2,8))
 }
 g.prop(()=>sail(g,bx,by,a,city,c))
 mark(3,'pier')
 r(0,0,99,192,29);r(9,0,100,192)
 for(let j=0;j<5;j++){
   const top=102+j*5
   r(1,0,top,192,4)
   for(let u=-10;u<=190;u+=i(25,51)){
     r(0,u,top,1,4);r(pick([2,9]),u+2,top,i(7,22));d(0,u+2,top+2)
   }
 }
 mark(3,'reflection')
 for(let j=0;j<57;j++){
   const q=j%2===0?x:base+18
   r(pick([c.glow,c.wall,2,6,9]),q+i(-17,8),i(104,126),i(3,12))
 }
 mark(4,'pier')
 for(const side of [0,1]){
   const X=v=>side?191-v:v
   for(const u of [12,38]){
      r(0,X(u)-4,87,9,23);r(c.mid,X(u)-3,88,3,21);r(c.glow,X(u)-3,87,7)
      r(4,X(u)-5,91,11,3);r(0,X(u)-5,92,11)
   }
   for(const q of [-13,12])l(0,2,X(q),93,X(q+8),97,X(q+15),98,X(q+25),93)
   for(let k=0;k<5;k++){r(0,X(i(10,17)),i(110,125),i(6,12))}
 }
 mark(2,'rain')
 for(let j=0;j<165;j++){
   const x=i(-6,198),y=i(0,124),h=i(2,8)
   if(y>93&&x>40&&x<151)continue
   const ink=j%5===0?c.rain:j%3===0?c.far:c.mid
   if(g.hi||j%2===0)l(ink,1,x,y,x+a*(1+(h>5)),y+h)
 }
 for(let j=0;j<11;j++){
    const u=i(3,188),v=i(103,127)
    r(c.rain,u-2,v,5);d(c.rain,u-2,v-1);d(c.rain,u+2,v-1)
 }
 margin(g,113,'wet jetty',[45,42,147,113]);g.features.horizon=y+2
}

