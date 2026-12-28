import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P} from './ink.mjs'
// Hooves and paws are planted in distinct authored stride phases. Entries list
// front far, rear far, front near, rear near knee, wrist and contact coordinates.
export const GAITS=[
 [[68,102,77,113,74,120],[111,101,103,113,99,122],[51,101,42,113,34,120],[135,98,146,110,154,118]],
 [[53,104,51,116,46,122],[126,100,132,112,137,121],[48,92,42,105,47,111],[115,99,108,114,101,123]],
 [[48,101,39,107,36,116],[123,104,119,116,114,123],[61,100,73,108,72,116],[135,95,144,103,155,107]],
 [[64,100,61,111,57,120],[104,103,93,113,86,122],[48,101,44,115,40,123],[132,104,127,115,121,123]]]
function ribbon(g,c,w,q){
 const a=[],b=[]
 for(let i=0;i<w.length;i++){
   const j=Math.max(0,i-1),k=Math.min(w.length-1,i+1),dx=q[k*2]-q[j*2],dy=q[k*2+1]-q[j*2+1]
   const f=w[i]/Math.max(1,Math.hypot(dx,dy)),x=q[i*2],y=q[i*2+1]
   a.push(x-dy*f,y+dx*f);b.unshift(x+dy*f,y-dx*f)
 }
 g.p(c,a.concat(b))
 for(let i=0;i<w.length-1;i++)g.e(c,q[i*2],q[i*2+1],w[i])
}
export function legs(g,j,fur,near,type='hoof',stride=GAITS[j]){
 const {p,l,e,d,mark}=g,[dark,base,lit,hi]=fur
 const paw=type==='paw',big=type==='heavy',camel=type==='camel',rex=type==='rex'
 const hue=near?base:dark,mid=near?lit:base
 for(const hind of [true,false]){
   if(rex&&!hind)continue
   let [u,v,x,y,z,t]=stride[Number(hind)+(near?2:0)]
   const h=hind?118:70,root=hind?84:82
   if(rex)[u,v,x,y,z,t]=(near?[[108,97,129,111,131,122],[105,98,103,107,91,122],[109,98,134,102,148,114],[116,99,139,112,132,123]]:[[87,98,89,112,78,120],[126,104,139,108,142,116],[98,100,94,113,85,122],[94,94,99,105,86,115]])[j]
   if(paw)t=Math.min(121,t)
   const widths=big?[11.5,8.5,7.5,7.5]:rex?[13,8,5,5]:pawn()
   function pawn(){return [hind?9:7,camel?3.5:paw?5:4,paw?3.4:camel?2.5:3,paw?3.4:2.8]}
   const pts=[h,root,u,v,x,y,z,t-4]
   ribbon(g,K,widths.map(w=>w+1.2),pts)
   ribbon(g,dark,widths,pts)
   ribbon(g,hue,widths.map((w,i)=>w-[1.5,1,1,1][i]),pts.map((a,k)=>a-Number(k%2===0)))
   if(near)l(mid,1,[h-4,root+2,u-2,v-1,u-2,v+2])
   if(near)l(mid,1,[x-1,y-1,z-1,t-4])
   if(!near&&dark===K)l(N,1,[u,v+2,x,y,z,t-4])
   mark((near?'near':'far')+(hind?'Hind':'Front'),z,t)
   if(big){
     e(K,z,t-3,9,5);e(hue,z,t-4,8,4);l(dark,1,[z-6,t-8,z-2,t-7,z+4,t-9])
     for(let k=0;k<3;k++){e(dark,z-6+k*5,t-1,2.5,2.8);e(near?I:mid,z-6+k*5,t-1,1.6,1.9)}
   }else if(paw||rex||camel){
     const cream=paw?(near?F:lit):camel?dark:mid
     e(K,z-2,t-2,7.3,4.2);e(hue,z-2,t-2,6.4,3)
     e(cream,z-4,t-2,4.9,2.4)
     if(paw)e(cream,z-1,t-4,3.6,2.1)
     for(const a of [-5,-2])l(dark,1,[z+a,t-2,z+a-1,t])
     if(rex)for(const a of [-6,-2,2])p(near?F:lit,[z+a,t-3,z+a+2,t,z+a-3,t])
   }else{
     if((j+Number(hind))%3!==2||j===3){
       l(near?F:mid,4,[x,y-2,z,t-4])
       l(near?I:dark,1,[x+1,y-1,z+1,t-3])
     }
     const f=t-(x>z?6:5)
     p(K,[z-3,f,z+3,f-1,z+5,t-1,z+3,t+1,z-6,t+1,z-6,t-1])
     p(near?S:K,[z-2,f+1,z+2,f,z+3,t-1,z-4,t])
     if(near)l(V,1,[z-2,f+1,z-4,t-1])
     if(j===3) p(near?F:mid,[z-3,f-5,z+3,f-6,z+5,f+2,z+2,f,z+1,f+2,z-3,f+1,z-6,f+3])
   }
 }
}
