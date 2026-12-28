import {alpine,range,solar,ribbon,stars,mirror,ripples,margin,fir,rocks,cloud} from './air.mjs'
const scenes=[
 [137,27,31,[[45,17,53],[100,36,51],[172,44,34]],0,49],
 [58,23,142,[[4,44,41],[96,31,49],[150,10,63]],1,50],
 [146,19,51,[[10,31,52],[62,23,43],[106,38,35],[192,32,40]],0,61],
 [36,18,146,[[15,38,42],[88,12,57],[142,21,51]],1,67],
 [132,31,36,[[5,39,41],[37,21,49],[78,32,48],[169,31,44]],0,41],
 [64,25,149,[[8,24,45],[111,39,33],[153,13,62],[184,29,41]],1,41]
]
const light=[
 {bands:[0,9,12,10,26,11,41,12,55,8],peaks:[11,9,12,8,10],small:[10,9,11,12,9],cloud:[11,12,8],tree:[9,0,13],shore:[0,9,13,14],reflect:[0,1,9,10,1,4,5,11,12,9,10,11,11,9,10,10],wave:[9,10,11,12],rim:12},
 {bands:[0,1,10,2,26,3,40,15,49,6,61,7],peaks:[3,1,15,8,2],small:[2,1,3,15,4],cloud:[2,15,7],tree:[1,0,4],shore:[0,1,4,6],reflect:[0,1,2,4,4,5,6,7,7,9,2,10,11,1,3,5],wave:[2,4,5,7],rim:7},
 {bands:[0,0,16,1,32,9,50,10,63,11],peaks:[9,1,11,12,10],small:[1,9,10,11,2],cloud:[1,9,10],tree:[9,0,1],shore:[0,1,9,10],reflect:[0,1,1,9,1,4,6,6,11,1,9,10,11,1,9,2],wave:[1,9,10,11],rim:11}
]
function lodge(g,x,y,t){
 const {r,l,d,e,p,mark}=g
 const lit=t===1?6:t===0?7:5,dark=t===2?1:4,roof=t===2?10:t===0?12:15
 g.features.cabin=[x-20,y-25,x+19,y]
 mark(2,'house')
 r(0,x-17,y-15,34,16);r(dark,x-16,y-13,22,12);r(4,x-12,y-13,26,11)
 for(let i=0;i<6;i++)r(i%2?dark:0,x-16,y-2-2*i,32)
 r(0,x-7,y-12,6,12);r(dark,x-6,y-10,4,9);d(8,x-3,y-5)
 r(0,x+9,y-25,4,10);r(4,x+9,y-25,1,7)
 mark(2,'roof')
 p(0,x-21,y-12,x-8,y-25,x+10,y-25,x+20,y-12)
 p(dark,x-16,y-13,x-8,y-21,x-1,y-13)
 p(9,x-7,y-24,x+9,y-24,x+17,y-14,x+3,y-14)
 p(roof,x-20,y-14,x-8,y-25,x+11,y-25,x+15,y-19,x+9,y-20,x+10,y-17,x+4,y-19,x,y-17,x-8,y-23)
 l(t===1?7:12,1,x-21,y-13,x-8,y-25,x+10,y-25)
 r(0,x-21,y-13,42);r(roof,x+3,y-14,17)
 mark(2,'window')
 r(7,x-9,y-18,3,3)
 for(const u of [-14,2,10]){
   r(0,x+u-1,y-11,6,8);r(lit,x+u,y-10,4,5)
   r(8,x+u,y-10,4,3);r(4,x+u+2,y-10,1,5);r(4,x+u,y-8,4)
   r(7,x+u-1,y-4,6)
 }
 mark(2,'wood')
 r(0,x-20,y,41,3);r(lit,x-20,y,40)
 for(const u of [-18,13,18])r(0,x+u,y-4,1,7)
 r(0,x+12,y-4,7)
 mark(1,'fog')
 for(const [u,v,w] of [[11,26,3],[12,28,3],[10,30,5],[8,32,3],[4,34,4],[-1,35,4]])r(t===1?3:11,x+u,y-v,w)
}
export function lake(g){
 const {row,r,p,l,d,mark,e}=g,{f,i,pick}=g.rng(7513)
 const [sx,sy,house,peaks,near,border]=scenes[row.layout]
 const t=row.tone,c=light[t],h=i(72,77),x0=sx+i(-6,6),y0=sy+i(-5,4)
 const off=i(-5,5)
 g.bands(...c.bands)
 if(t===2)stars(g,1,143,43,[9,10,11,12])
 solar(g,x0,y0,i(7,11),t===2)
 for(let k=0;k<3;k++)cloud(g,i(4,193),i(33,47),i(38,75),i(5,13),c.cloud,107+k)
 ribbon(g,6,51,[c.cloud[1],c.cloud[2]],17)
 range(g,70,25,2,c.small[0],188)
 const heights=[]
 for(const [u,v,w] of [...peaks].sort((a,b)=>a[1]-b[1])){
   const x=u+off,y=v+i(-5,5),a=w+i(-5,7)
   const size=h-y+2
   alpine(g,x,y,a,size,y<31?c.peaks:c.small,33+u)
   heights.push([x,y,a])
 }
 range(g,h+4,13,1.9,c.tree[0],9311)
 mark(1,'tree')
 for(let j=0;j<108;j++){
   const x=i(-2,194)
   fir(g,x,h-2,i(5,12)+Math.round(4*Math.cos(x*.078)),j%3===0?c.tree[2]:c.tree[0])
 }
 const u=house+off,a=u>96?191:0
 mark(1,'island')
 p(c.tree[1],a,h-9,u,h-5,u+(u>96?-38:38),h+1,a,h+1)
 mark(2,'tree')
 for(let k=0;k<10;k++){
   const x=Math.round(u+(u>96?-1:1)*(k-6)*6)
   fir(g,x,h,i(6,23),c.tree[1],c.tree[2],i(-2,2))
 }
 g.prop(()=>lodge(g,u,h-3,t))
 mark(2,'rock')
 for(let k=0;k<9;k++)rocks(g,u+i(-24,24),h,i(3,10),i(2,4),c.shore)
 mirror(g,h+1,c.wave[0],c.reflect)
 ripples(g,h+1,108,c.wave,125)
 mark(2,'reflection')
 for(let y=h+3;y<111;y+=3){
   const x=x0+i(-5,4),w=i(3,14)
   r(c.rim,x-w*.5,y,w);r(y%2?c.cloud[2]:c.rim,x+3,y+1,5)
 }
 for(const k of [0,1]){
    const X=v=>k?191-v:v
    const top=k===near?border:30
    mark(2,'rock')
    p(c.shore[0],X(0),74,X(29),87,X(51),96,X(0),97)
    mark(2,'tree')
    for(let j=0;j<9;j++){
       const x=4*(j+1)
       fir(g,X(x),87+Math.floor(x/5),Math.round((1.15-x*.021)*top)+i(-6,7),c.tree[1],j%3?c.tree[2]:c.tree[0],i(-4,4))
    }
 }
 mark(3,'ground')
 p(c.shore[1],0,92,29,94,68,103,132,102,171,96,191,93,191,128,0,128)
 r(c.shore[1],0,105,192,23);r(c.shore[2],0,108,192,20)
 p(c.shore[1],43,128,84,110,82,104,108,104,110,110,161,128)
 for(let j=0;j<77;j++){
   const x=i(13,176),y=i(106,126)
   r(j%4?c.shore[1]:c.shore[3],x,y,i(2,10))
 }
 mark(4,'rock')
 for(let j=0;j<18;j++){
   const x=j%2?i(0,40):i(150,192)
   rocks(g,x,i(104,130),i(10,30),i(8,19),c.shore)
 }
 mark(4,'tree')
 fir(g,near?188:3,112,border+31,c.shore[0],c.shore[2],near?-8:9)
 mark(4,'grass')
 for(let k=0;k<78;k++){
   const x=k%2?i(0,42):i(153,191),y=i(106,128)
   l(k%3?c.shore[0]:c.shore[3],1,x,y,x+i(-3,3),y-i(2,9))
   if(k%5===0)r(t===2?10:6,x,y-5,2,2)
 }
 margin(g,113,'rocky trail',[47,41,145,113]);g.features.horizon=h;g.features.peaks=heights
}

