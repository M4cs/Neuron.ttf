import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P} from './surface.mjs'
import {head} from './face.mjs'

function leg(s,q,side){
 const g=s.part(side+'Leg'),f=s.part(side+'Foot')
 const knee=q.a[side+'Knee'],foot=q.a[side+'Foot']
 g.stroke(S,4,...q.a.hip,...knee,...foot)
 f.oval(q.ink[1],...foot,3,1.75)
}
function torso(s,q){
 const [x,y]=q.a.neck,[bx,by]=q.a.hip
 const [dark,base,lit,pale]=q.ink,t=q.toad
 const g=s.part('torso'),v=s.part('neck',x,y)
 const coat=t==='dune'?[N,A,I]:t==='willow'?[V,U,F]:t==='brook'?[B,R,O]:t==='spade'?[S,N,C]:t==='moss'?[N,L,G]:[B,O,Y]
 const [lo,mid,hi]=coat
 g.oval(lo,bx,by-4,q.width+1,8)
 g.stroke(lo,q.width*1.5,...q.a.neck,...q.a.hip)
 g.e(mid,bx-1,by-6,q.width,7)
 g.e(dark,x,y,q.width+1,6)
 g.e(base,x-1,y-.5,q.width,5)
 g.e(pale,x-3,y,q.width-2,5)
 g.p(lo,x+3,y-3,x+7,y-1,bx+q.width,by-2,bx+1,by,bx-4,by-6)
 g.l(hi,1,x+3,y+1,x+1,y+4,bx-2,by-2)
 g.p(mid,x+3,y+2,x+6,y,x+7,y+2,bx+2,by-3)
 if(t==='willow'||t==='cinder'){
    v.fill(B,2,-2,11,-4,18,-5+q.bounce,27,-3+q.pitch,22,-1+q.pitch,26,1+q.pitch,17,0,10,-1,4,1)
    v.p(R,4,-2,16,-4+q.bounce,24,-3+q.pitch,19,-2+q.pitch,21,0,13,-2)
    v.hair(q.rim,12,-3+q.bounce,17,-4+q.bounce,24,-3+q.pitch)
    v.stroke(R,3,-6,-2,-1,0,6,-2);v.hair(Y,-5,-2,0,-1,4,-2)
 }else if(t==='spade'){
    v.fill(S,-8,-3,1,-1,7,-4,8,-1,2,3,-5,2)
    v.l(I,1,-7,-1,1,1,7,-2)
    for(let i=0;i<3;i++)v.d(K,1+i*2,1-i)
 }else{
    v.fill(lo,-7,-2,-3,0,1,0,6,-3,8,-3,4,2,0,3,-6,1)
    v.l(mid,1,-6,-1,-2,1,1,1,6,-2)
    v.hair(hi,-4,0,-1,1,1,1,6,-2)
    v.pin(F,1,2)
 }
}
function arm(s,q,side){
 const near=side==='near'
 const shoulder=q.a[side+'Shoulder'],elbow=q.a[side+'Elbow'],grip=q.a[side+'Grip']
 const [x,y]=shoulder
 const g=s.part(side+'Arm'),[lo,mid,hi,pale]=q.ink
 const width=q.toad==='willow'?3:4
 g.stroke(near?mid:lo,width,...shoulder,...elbow,...grip)
 g.e(near?mid:lo,...elbow,width*.65)
 g.e(near?hi:mid,x-.5,y-1,width*.7,width*.62)
 g.l(near?hi:mid,1,grip[0]+1,grip[1]-1,elbow[0]-.5,elbow[1]-1,x,y-1)
 g.hair(near?pale:hi,grip[0]+2,grip[1]-1.25,(elbow[0]+grip[0])/2,(elbow[1]+grip[1])/2-1.25)
 if(near){
   g.e(lo,x+.75,y-.5,.95,1.25);g.pin(lo,x+.25,y+1.5)
   g.pin(pale,x-1,y-1);g.hair(q.rim,x-1,y-2,x+.5,y-2)
 }
}
function wheel(s,q){
 const [x,y]=q.a.wheelHub,gear=s.part('controls',x,y)
 gear.stroke(S,2,-10,7,-4,3,0,0)
 gear.hair(I,-9,6,-4,2,0,-1)
 // Separate, visible padded rim arcs for hand-contact supervision.
 for(const [side,n] of [['far',-1],['near',1]]){
    const g=s.part(side+'Grip',x,y)
    const path=[0,-6,n*3.5,-5,n*5.5,-3,n*5.5,3,n*3.5,5,0,6]
    g.stroke(S,1,...path)
    g.hair(n===1?N:q.glint,...path)
    g.hair(q.rim,0,-6,n*3,-5.5,n*4,-5)
    gear.l(K,1,n*5.5,n*q.steering,0,0)
    gear.hair(U,n*4,n*q.steering-.5,0,-.5)
 }
 gear.l(K,1,0,0,-1,5)
 gear.oval(S,0,0,1.65);gear.e(q.rim,0,0,1.15);gear.pin(F,-.35,-.5)
}
function hand(s,q,side){
 const [x,y]=q.a[side+'Grip'],[lo,mid,hi,pale]=q.ink
 const g=s.part(side+'Hand',x,y)
 g.oval(mid,.25,.25,2.25,2.15)
 g.e(hi,-.15,-.25,1.95,1.8)
 for(const [l,r,k] of [[-2,0,-1.5],[-2.5,-.75,0],[-2,-.5,1.5]]){
   g.l(lo,1,l+.5,k+.5,r,k+.5)
   g.l(hi,1,l,k,r,k);g.hair(pale,l,k-.3,r-.3,k-.3)
 }
 g.e(lo,1.2,0,1.1,1.5);g.e(hi,1.5,-.5,.8,1.2);g.pin(pale,1.5,-1)
}
export function driver(s,q){
 leg(s,q,'far')
 arm(s,q,'far')
 torso(s,q)
 leg(s,q,'near')
 arm(s,q,'near')
 head(s,q)
 wheel(s,q)
 hand(s,q,'far')
 hand(s,q,'near')
}
