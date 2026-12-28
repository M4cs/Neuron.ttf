import {stars,ribbon,mirror,ripples,margin} from './air.mjs'
const layouts=[[137,7,61,22],[61,4,139,25],[115,13,50,15],[74,11,143,17],[150,8,86,30],[45,15,116,20]]
function tower(g,x,y,h){
 const {mark,l,r,p,d}=g
 const Y=u=>y+h*u/74
 g.features.tower=[x,y,x,Y(74)]
 mark(2,'tower')
 // Lattice feet diverge from the slender shaft below the two observation decks.
 for(const side of [-1,1]){
   const edge=[x+side*2,Y(23),x+side*3,Y(38),x+side*5,Y(49),x+side*8,Y(59),x+side*11,Y(66),x+side*17,Y(74)]
   l(0,4,...edge);l(5,3,...edge);l(7,1,...edge)
   l(6,2,x+side*11,Y(74),x+side*7,Y(62),x+side*6,Y(59))
   l(5,2,x+side*2,Y(28),x-side*2,Y(35),x+side*3,Y(43))
   l(6,1,x+side*4,Y(48),x-side*5,Y(54),x+side*8,Y(60),x-side*10,Y(66))
   for(let j=0;j<3;j++){
     const v=49+6*j,w=5+1.8*j
     r(j%2===1?6:5,x-w,Y(v),w*2)
   }
 }
 r(5,x-1,y+2,3,Y(25)-y-2)
 for(const v of [3,9,15,21])r(8,x-1,Y(v),3,Math.max(1,h*.04))
 r(0,x-2,Y(13),5);d(8,x,y);d(5,x,y+1)
 for(const [v,w] of [[24,4],[42,8]]){
    p(5,x-w,Y(v),x+w,Y(v),x+w-1,Y(v+5),x-w+1,Y(v+5))
    r(0,x-w-1,Y(v),2*w+3,3);r(7,x-w,Y(v)+1,2*w+1);r(8,x-w+1,Y(v),2*w-1)
    for(let i=-w+1;i<w;i+=3)d(5,x+i,Y(v)+2)
 }
 p(5,x-12,Y(67),x-8,Y(60),x+8,Y(60),x+12,Y(67),x+6,Y(64),x,Y(63),x-6,Y(64))
 l(7,1,x-11,Y(67),x-7,Y(64),x,Y(63),x+7,Y(64),x+11,Y(67))
 d(8,x,Y(37));g.star(x,y,2,8,5)
}
function blocks(g,tier,base,skip,seed){
 const {r,d,l,mark,row}=g,{i,f,pick}=g.rng(seed)
 const t=row.tone,low=tier===0
 let x=-4
 const back=[[2,1,9],[1,9,1],[2,4,2]][t],light=[[3,11,15],[10,3,11],[3,15,6]][t]
 while(x<192){
    const w=low?i(4,11):i(6,16)
    const h=low?i(14,37):i(12,36)
    const y=base-h+(Math.abs(x+w*.5-skip)<21?11:0)
    const c=low?pick(back):pick([0,0,1,9]),glow=pick(light)
    mark(1+tier,'house')
    r(c,x,y,w,base-y)
    r(low?1:0,x+w*.73,y,w*.27,base-y)
    r(c,x+1,y-2,w*.6,3)
    if(f()<.53){r(c,x+3,y-6,1,5);d(5,x+3,y-7)}
    mark(1+tier,'window')
    if(low){
      r(glow,x+1,y+1,w*.58)
      for(let j=y+4;j<base;j+=3)for(let a=x+1;a<x+w-1;a+=2)if(f()<.22)d(glow,a,j)
    }else{
      const u=f()<.38
      for(let j=y+3;j<base;j+=4){
        if(u&&f()<.62)r(glow,x+1,j,w-3)
        else for(let a=x+1;a<x+w-2;a+=3)if(f()<.4)r(f()<.82?glow:7,a,j,i(1,2))
      }
      if(f()<.27)r(pick([15,11,3]),x+1,y+1,1,base-y-4)
    }
    x+=w-1
 }
}
const east=['0001000','1111111','0101010','0111110','0101010','0111110','0011100','0101010','1001001']
const capital=['0001000','1111111','0000000','0111110','0100010','0111110','0001000','0101010','1011001']
function sign(g,x,y,ink,back){
 const {r,d,mark}=g
 mark(2,'sign')
 r(0,x-2,y-2,13,29);r(back,x-1,y-1,11,27);r(0,x,y,9,25)
 for(const [j,m] of [east,capital].entries())for(let u=0;u<m.length;u++)for(let v=0;v<7;v++)
   if(m[u][v]==='1')d(ink,x+1+v,y+2+u+12*j)
}
function foreground(g,side){
 const {mark,l,d,r,p}=g,{i,f,pick}=g.rng(885)
 const X=v=>side?v:191-v
 for(const left of [true,false]){
    const x=left?0:168,w=24,h=left===side?34:45
    mark(2,'house')
    r(0,x,h,w,82-h);r(9,x,h,w,2);r(1,x+4,h-4,14,4)
    r(1,left?x:x+18,h+4,6,79-h)
    mark(2,'window')
    for(let v=h+5;v<=75;v+=5)for(let u=x+3;u<x+w-3;u+=4)if(f()<.78)r(pick([10,11,3,15,7]),u,v,2,2)
    if(left===side)sign(g,left?13:172,h+7,12,11)
    else{r(5,x+9,h+2,7,22);r(15,x+10,h+3,5,20);for(let j=0;j<4;j++)r(8,x+10,h+5+5*j,4,2)}
 }
 mark(2,'cable')
 const base=X(12),end=X(67)
 l(0,2,base,28,base,82)
 l(0,2,X(3),30,X(24),30)
 for(let i=0;i<3;i++){
    const y=27+i*4
    l(0,1,X(16),y,X(27),y-1,X(43),y-7,X(55),y-16,end,y-29)
 }
 for(const u of [6,12,18])r(0,X(u),28,2,4)
}
export function tokyo(g){
 const {row,r,e,mark,d,p,l}=g,{i,pick,f}=g.rng(737)
 const [tx,top,mx,my]=layouts[row.layout]
 const x=tx+i(-7,7),y=top+i(-2,3),t=row.tone
 if(t===0)g.bands(0,0,10,1,23,9,36,10,48,3,61,15)
 if(t===1)g.bands(0,0,22,1,36,9,52,10,65,11)
 if(t===2)g.bands(0,1,12,2,27,3,41,15,52,5,65,6)
 stars(g,1,92,38,t===2?[3,15,7,8]:[9,2,11,12])
 const moonX=Math.max(71,Math.min(120,mx+i(-7,7))),moonY=Math.max(18,Math.min(24,my+i(-4,4)))
 g.prop(()=>{
   mark(0,'moon')
   const a=iForMoon(row.seed)
   for(let u=-a-1;u<=a+1;u++)for(let v=-a-1;v<=a+1;v++){
      const cut=(u-9)*(u-9)+(v+5)*(v+5),dist=u*u+v*v
      if(dist<=(a+1)**2&&cut>(a-1)**2)d(dist<=a*a&&cut>a*a?8:t===2?7:12,moonX+u,moonY+v)
   }
   g.features.moon=[moonX,moonY,a]
 })
 ribbon(g,23,51,t===2?[15,6,3]:[9,1,2],14)
 blocks(g,0,73,x,321)
 blocks(g,1,78,x,179)
 tower(g,x,y,80-y)
 foreground(g,row.layout%2===0)
 mark(2,'bridge')
 r(0,0,77,192,8);r(9,0,78,192,3)
 for(let j=0;j<190;j+=11){r(0,j,75,1,5);r(j%2?15:7,j+1,76,4)}
 const trainX=i(23,106)
 r(1,trainX,72,62,6);r(12,trainX,72,62,1);r(5,trainX,76,62,1)
 for(let j=0;j<14;j++)r(j%3?7:11,trainX+2+4*j,74,3)
 r(8,trainX+60,74,2,2)
 mirror(g,83,9,[0,1,1,2,4,5,5,6,7,9,10,10,11,9,10,3])
 ripples(g,84,106,[1,9,0],66)
 mark(2,'reflection')
 for(let j=0;j<29;j++){
   const xx=i(0,191),y=i(84,95),color=pick([10,11,15,7,3,5])
   for(let v=y;v<104;v+=i(2,5))r(color,xx+i(-2,2),v,i(1,6))
 }
 mark(3,'ground')
 r(1,0,101,192,28);r(0,0,99,192,5);r(2,0,100,192);r(9,0,104,192)
 for(let j=0;j<63;j++){
    const v=i(106,128),x=i(-3,192)
    r(pick([2,0,9,9,1]),x,v,i(3,15))
 }
 for(let j=-80;j<240;j+=40)l(0,1,96+(j-96)*.63,105,j,127)
 r(0,0,117,192);r(9,0,118,192)
 mark(4,'cable')
 for(const side of [0,1]){
   const u=side?150:0
   r(0,u,93,42,2);r(0,u,95,42,1);r(side?3:10,u,92,42)
   for(let j=0;j<4;j++)r(0,u+13*j,93,2,14)
 }
 for(let j=0;j<24;j++){
    const x=pick([i(0,34),i(158,191)]),u=i(105,125)
    r(pick([11,3,15]),x,u,i(2,7))
 }
 g.features.horizon=83;g.features.train=[trainX,72,trainX+62,77]
 margin(g,112,'riverside pavement',[44,51,148,112])
}
function iForMoon(seed){return 13+seed%3}
