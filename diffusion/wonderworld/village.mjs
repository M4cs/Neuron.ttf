import {solar,ribbon,range,stars,mirror,ripples,rocks,margin} from './air.mjs'
const layouts=[
 [126,21,60,[[27,79,1.25],[78,74,.84],[166,79,.82]],151,139,-1],
 [58,16,153,[[43,82,.83],[102,78,.72],[147,82,1.21]],77,50,1],
 [112,28,57,[[21,80,1.16],[63,79,1.01],[153,75,.82]],44,139,1],
 [72,22,149,[[25,75,.68],[125,78,.98],[167,82,1.19]],111,49,-1],
 [137,23,78,[[18,68,.68],[60,74,.85],[113,83,1.17]],165,152,1],
 [83,17,139,[[34,81,1.26],[107,78,.82],[159,74,.77]],60,147,-1]]
function fuji(g,x,y,h,t){
 const {p,l,d,mark}=g
 mark(1,'ridge')
 const a=[10,2,1][t],b=[9,1,9][t],c=[12,15,10][t],s=[8,8,12][t]
 p(a,x-94,y+h,x-54,y+h*.79,x-30,y+h*.53,x-13,y+7,x-7,y,x-2,y+1,x+7,y,x+15,y+10,x+31,y+h*.53,x+53,y+h*.78,x+89,y+h)
 p(b,x,y+4,x+7,y,x+15,y+10,x+31,y+h*.53,x+53,y+h*.78,x+89,y+h,x+36,y+h,x+20,y+h*.71,x+24,y+h*.83,x+4,y+21,x+7,y+35,x-4,y+14)
 p(c,x-29,y+h*.52,x-13,y+7,x-7,y,x+7,y,x+15,y+10,x+26,y+h*.47,x+12,y+14,x+14,y+18,x+2,y+10,x+2,y+16,x-3,y+12,x-12,y+22,x-11,y+14)
 p(s,x-22,y+15,x-7,y,x+2,y,x-3,y+6,x+1,y+9,x-7,y+7,x-15,y+15,x-10,y+7)
 l(c,1,x-14,y+17,x-35,y+31,x-41,y+33)
 l(c,1,x+12,y+15,x+20,y+23)
 l(a,1,x+19,y+26,x+42,y+40)
 g.features.peak=[x,y]
}
function pagoda(g,x,y,h,t){
 const {p,r,d,l,mark}=g
 const dark=t===0?1:0,edge=t===2?9:4,wall=t===2?4:5
 mark(1,'tower')
 r(dark,x-7,y-h+9,15,h-8)
 for(let j=0;j<4;j++){
   const a=8+j*2,v=y-h+10+j*7
   r(wall,x-a*.45,v,Math.round(a*.9),7)
   for(let u=-1;u<=1;u++)r(7,x+u*(a*.28),v+3,1,2)
   p(dark,x-a-1,v-1,x-a*.52,v-1,x,v-(j===0?6:4),x+a*.6,v-1,x+a+1,v-2,x+a-1,v+2,x-a+1,v+2)
   l(edge,1,x-a-1,v-2,x-a+2,v-1,x-3,v-2)
   r(dark,x-a*.68,v+5,a*1.36)
 }
 l(dark,1,x,y-h+5,x,y-h-4);r(edge,x-1,y-h,3);d(7,x,y-h-4)
}
function clump(g,x,y,a,c,salt){
 const {e,l,d,r,hi}=g,{i,f,pick}=g.rng(salt)
 const [bottom,mid,lit,high]=c
 e(bottom,x,y,a,a*.55)
 for(let j=0;j<17;j++){
   const angle=f()*Math.PI*2
   const u=x+Math.cos(angle)*a*(.4+.5*f()),v=y+Math.sin(angle)*a*.48
   e(v>y?bottom:mid,u,v,a*(.18+.24*f()),a*(.12+.23*f()))
 }
 for(let j=0;j<a*1.8;j++){
    const u=x+(f()-.5)*a*1.8,v=y+(f()-.78)*a
    const c=v<y-a*.22?lit:mid
    r(c,u,v,i(1,4),i(1,2))
    if(j%4===0&&hi)d(high,u+2,v-1)
 }
}
function maple(g,left,t){
 const {p,l,d,r,mark}=g
 const [x,k]=left?[0,1]:[191,-1],u=n=>x+k*n
 const bark=t===0?4:1,edge=t===2?2:5
 mark(4,'tree')
 p(0,u(0),93,u(9),65,u(11),45,u(7),33,u(18),11,u(15),-1,u(0),0)
 l(0,6,u(5),56,u(16),32,u(31),19,u(55),10)
 l(0,4,u(16),32,u(38),29,u(46),22)
 l(0,3,u(6),36,u(28),11,u(30),0)
 l(bark,2,u(3),57,u(13),32,u(31),18,u(52),11)
 l(edge,1,u(11),38,u(14),33,u(31),19)
 mark(4,'leaf')
 const colors=t===2?[1,4,5,6]:[4,5,6,7]
 let j=0
 for(const [a,b,c] of [[7,10,20],[28,4,15],[48,7,16],[61,2,14],[4,31,14],[35,19,9],[21,13,11],[45,26,7]]){
    clump(g,u(a),b,c,colors,87+j++)
 }
}
function cottage(g,x,y,k,t,seed){
 const {p,l,r,d,e,mark,hi}=g,{i,pick}=g.rng(seed)
 const a=20*k,H=16*k,attic=19*k
 const u=x-a*.38,v=y-H
 const roof=t===2?[0,1,9,10]:t===1?[0,1,4,5]:[1,4,5,6]
 const [shade,low,main,edge]=roof
 mark(2,'house')
 r(0,x-a-1,v-1,2*a+2,H+2)
 r(4,x-a+1,v+2,2*a-2,H-3)
 const window=t===2?7:t===1?7:8
 mark(2,'window')
 for(let j=0;j<6;j++){
   const left=x-a+2+j*(2*a-3)/6,width=(2*a-3)/6-1
   if(j!==2){
     r(j===5?6:window,left,v+4,width,H-7)
     r(t===2?6:5,left,y-6,width,1)
     if(hi&&k>.81){r(4,left+width*.52,v+4,1,H-7);r(4,left,v+7,width,1)}
   }else{r(0,left,v+3,width,H-3);r(1,left+1,v+5,width-2,H-5)}
   r(0,left-1,v+1,1,H-1)
 }
 mark(2,'wood')
 r(0,x-a,v+1,2*a,2);r(0,x-a,y-3,2*a,1);r(shade,x-a-2,y,2*a+5,2)
 r(edge,x-a-1,y-1,2*a+2)
 mark(2,'roof')
 p(shade,x-a-5,v+2,u,v-attic-1,x+a*.63,v-attic-1,x+a+5,v+2)
 p(main,u+1,v-attic+2,x+a*.65,v-attic+2,x+a+3,v,x-1,v)
 p(low,u,v-attic+2,x-2,v,x-a-3,v)
 for(let j=0;j<k*19;j++){
   const offset=i(1,Math.round(a*.96)),left=u+offset,start=v-attic+i(2,7)
   if(hi||j%2===1)l(pick([edge,low,main]),1,left,start,left+4,start+i(5,10))
 }
 l(shade,2,x-a-5,v+2,u,v-attic,x+2,v+1,x+a+5,v+1)
 l(edge,1,x-a-5,v,u-1,v-attic-1,x+a*.7,v-attic-1)
 l(shade,2,u-2,v-attic,x+a*.67,v-attic)
 r(low,x-1,v,Math.round(a+5))
 p(4,x-a+1,v-1,u,v-attic+5,x-2,v-1)
 l(0,1,u,v-attic+4,u,v-1);r(0,u-5*k,v-5,10*k)
 mark(2,'window')
 for(const sign of [-1,1])r(window,u+sign*2.7*k-1,v-9*k,2,3*k)
 mark(2,'wood')
 r(0,x-a-5,v,2*a+10,2)
 r(edge,x-a-3,v-1,Math.round(a))
 mark(2,'light')
 for(const off of [-a+1,a-1]){
   l(0,1,x+off,v+1,x+off,v+5)
   e(5,x+off,v+6,k*1.65,k*2.6)
   r(7,x+off-1,v+5,1,3)
   d(0,x+off,v+9)
 }
}
function gate(g,x,y,k,t){
 const {l,r,p,mark}=g
 mark(2,'gate');g.features.gate=[x,y]
 const a=12*k,v=y-35*k
 for(const j of [-1,1]){
    l(0,6,x+j*(a+.2),y,x+j*(a-2.5),v)
    l(5,4,x+j*a,y-4,x+j*(a-2.5),v)
    l(6,1,x+j*a-1,y-5,x+j*(a-2.5)-1,v+3)
    r(1,x+j*a-3,y-4,6,4)
 }
 r(4,x-a-5,v+7,a*2+10,4)
 r(5,x-a-5,v+7,a*2+10,3)
 r(5,x-2,v+2,5,6)
 r(5,x-a-6,v,2*a+12,4)
 r(6,x-a-6,v,2*a+12)
 p(0,x-a-10,v-4,x-7,v-2,x+8,v-2,x+a+10,v-4,x+a+7,v+1,x-a-7,v+1)
 l(6,1,x-a-10,v-4,x-7,v-2,x+8,v-2,x+a+10,v-4)
 r(0,x-3,v+3,7,7);r(7,x-1,v+4,2,4)
}
export function village(g){
 const {row,mark,r,p,d,e,l}=g,{i,f,pick}=g.rng(911)
 const t=row.tone,night=t===2
 const [mt,top,sun,group,tower,arch,side]=layouts[row.layout]
 const dx=i(-5,5),h=i(81,86)
 if(t===0)g.bands(0,10,13,11,30,12,43,8,55,7)
 else if(t===1)g.bands(0,2,14,3,24,15,39,6,50,7)
 else {g.bands(0,0,16,1,33,9,59,10);stars(g,1,72,35)}
 solar(g,sun+dx,i(18,29),i(8,12),night)
 ribbon(g,6,34,t===2?[9,1]:t===0?[12,8]:[6,7,15],17)
 fuji(g,mt-dx,top+i(-4,3),46,t)
 range(g,72,17,2,t===0?9:1,177)
 pagoda(g,tower+dx,65,37,t)
 mark(1,'leaf')
 for(let j=0;j<25;j++){
   const x=j*8+i(-4,5),y=i(53,67)
   const tones=night?[1,4,5,6]:j%3?[4,5,6,7]:[5,6,7,8]
   clump(g,x,y,i(6,13),tones,300+j)
 }
 mark(1,'ground');r(night?1:4,0,67,192,h-67)
 mark(1,'leaf')
 for(let j=0;j<15;j++)clump(g,j*14,68+i(-3,3),i(7,13),night?[0,1,4,5]:j%2?[4,5,6,7]:[4,6,7,8],400+j)
 mark(1,'wall')
 for(let y=0;y<3;y++)for(let x=-1;x<26;x++)r(pick(night?[0,9,1]:[0,1,4]),x*8+(y%2)*4,h-9+y*3,7,2)
 for(let j=0;j<3;j++){
   const [x,y,k]=group[j]
   cottage(g,x+dx,y+h-84,k*(.95+.09*f()),t,336+j)
 }
 mark(2,'rock')
 for(let j=0;j<24;j++)rocks(g,j*9,h,i(8,15),i(2,6),night?[0,1,9]:[0,4,6])
 const size=.92+f()*.14
 g.prop(()=>gate(g,arch+dx,h+1,size,t))
 mirror(g,h+2,9,[1,9,2,3,4,4,5,7,7,9,10,11,12,13,13,15])
 ripples(g,h+2,107,night?[1,9,10,6]:[10,11,9,7],99)
 mark(3,'ground')
 p(night?1:4,0,98,40,100,63,106,108,102,143,102,191,96,191,127,0,127)
 r(night?1:4,0,106,192,22)
 mark(3,'path')
 p(night?9:5,0,114,36,109,81,108,141,104,192,104,192,128,0,128)
 for(let j=0;j<18;j++){const y=i(110,127);r(night?1:4,i(-3,185),y,i(5,28))}
 for(let j=0;j<36;j++){
    const x=i(15,171),y=i(113,127),w=i(2,10)
    l(night?10:6,1,x,y,x+w,y,x+w+1,y-1)
 }
 maple(g,side<0,t)
 mark(4,'leaf')
 for(const [x,y,a] of [[6,111,26],[27,123,22],[178,117,21],[190,100,12]])clump(g,x,y,a,night?[0,1,4,5]:[0,4,5,6],892+x)
 for(let j=0;j<75;j++){
    const x=i(1,190),y=j<32?i(10,101):i(109,127),c=pick(night?[5,6,4]:[5,6,7])
    if(g.hi||j%2===0)r(c,x,y,i(1,3),1)
    if(j%6===0)d(c,x+1,y-1)
 }
 g.features.horizon=h;g.features.tower=[tower+dx,28]
 margin(g,112,'stone path',[49,49,143,112])
}
