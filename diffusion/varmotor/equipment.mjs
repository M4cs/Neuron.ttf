import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P} from './surface.mjs'
import {rear,saddle,controls,peg} from '../varcast/chassis.mjs'
import {car,chassis} from '../vardrive/vehicle.mjs'
// Adapted steering geometry from Vardrive.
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

export function frame(s,b){(b.motor?rear:chassis)(s,b.prop)}
export function cushion(s,b){if(b.motor)saddle(s,b.prop)}
export function footrest(s,b){if(b.motor)peg(s,b.prop)}
export function grips(s,b){(b.motor?controls:wheel)(s,b.prop)}
export function door(s,b){if(!b.motor)car(s,b.prop)}
