// Original low-slung roadster, commuter cycle and touring motorcycle.
// Keep 84-cell mounts fixed. Both vehicle and rider face screen left.
import {sprite} from './pixels.mjs'
const travel='Travel & Places', fixed={center:false}
// Rim code: 1 aubergine black, 2 tyre charcoal, 3 nickel, 4 pale sun.
// 5,6,7 are material-specific accents.
const auto='1b1327 393a54 8299b0 fff0c3 8e1734 de2a36 ff8753'
const bike='191428 3f3954 82a0ad ffe7a7 135564 1ba89c 82f0bc'
const moto='1b1325 3c3850 8c9bac ffe5a5 783532 d36929 f7b946'
function hub(g,x,y){
 const {e,r,l,d}=g
 e(1,x,y,8.8);e(2,x,y-1,7.4,6.8);e(1,x,y,6.7)
 e(3,x,y,5.7);e(4,x-1,y-1,4.8);e(2,x,y,4.6)
 l(3,2,x-2,y+3,x+2,y+3)
 r(3,x-4,y-1,x+4,y);r(3,x-1,y-4,x,y+4)
 e(1,x,y,3);e(3,x,y,2.3);r(4,x-2,y-1,x,y)
 d(4,x+1,y+1);r(3,x-3,y-7,x+1,y-7)
}
sprite('vintage-roadster|vintage roadster|classic roadster|vintage convertible|open sports roadster|retro roadster|touring roadster|pixel roadster|vintage sports car',auto,'highway',g=>{
 const {d,r,p,e,l}=g
 // Low inclined windshield, inset vent glass and nickel edge.
 p(1,19,39,20,37,26,26,29,26,29,29,25,39)
 p(3,21,38,27,27,28,27,24,38)
 l(4,1,22,35,26,28);r(4,26,27,27,27)
 // Quilted headrest and down-swept walnut dash. Keep the cabin open.
 p(1,54,40,56,33,58,31,62,31,64,34,60,42)
 p(5,55,40,58,32,61,32,62,34,59,40)
 l(7,1,56,38,58,33,61,33);r(2,57,37,59,39)
 l(1,4,26,39,34,34);l(3,1,27,38,34,33)
 // Hollow wheel. Dark rim/light lower arc surrounds the driver's grips.
 e(1,35,33,5.7,5.2);e(0,35,33,3.85,3.5)
 l(7,1,31,31,33,29,36,29,39,31)
 l(3,1,32,36,35,37,38,36)
 l(1,1,31,35,35,33,39,35);r(1,34,32,35,34);d(4,34,33)
 // Lower sill and rounded, separated wheel arches.
 p(1,1,44,4,40,10,38,15,37,25,37,28,39,36,40,48,40,56,37,63,35,73,35,80,37,81,45,82,47,81,51,74,52,71,53,14,53,4,52,1,50)
 p(5,3,44,9,40,16,38,25,38,30,40,43,41,55,39,62,36,72,36,79,38,80,46,77,49,67,50,5,51)
 p(6,3,43,9,40,15,38,24,38,30,40,42,41,55,39,62,36,72,36,79,38,79,43,69,42,60,43,49,48,27,48,19,44,6,45)
 p(7,4,43,10,40,16,38,22,38,28,41,22,40,14,40,8,43)
 l(4,1,10,40,15,39,20,39);r(4,22,39,23,39)
 p(7,48,41,56,39,63,36,73,36,77,38,66,38,59,40)
 l(4,1,60,38,65,37,73,37)
 // Door skin, chromed sill, latch, front air vents, tail lens.
 p(5,26,41,33,42,52,41,55,40,53,47,51,49,31,49,29,47)
 p(6,29,42,34,43,50,42,53,41,52,46,50,48,32,48,30,47)
 l(7,1,29,41,39,42,48,41,54,40)
 r(4,42,42,49,42);r(1,46,44,50,45);r(3,47,44,50,44);d(4,50,44)
 r(5,27,44,30,48); for(const x of [27,29])l(1,1,x,44,x+1,47)
 p(7,31,43,38,43,35,44,32,44);r(7,48,47,50,47)
 r(1,30,49,53,49);r(3,26,50,55,50);r(4,32,50,45,50)
 l(5,2,70,40,79,40);r(1,77,39,80,42);r(7,78,39,79,41);d(4,79,39)
 // Front light and bumper. Rear trim and two tiny chrome exhausts.
 p(1,3,42,6,40,8,40,9,43,7,46,2,46)
 p(7,3,43,5,41,7,41,8,43,6,45,3,45)
 r(4,4,42,6,44);r(1,1,47,9,49);r(3,1,47,9,48);r(4,1,47,5,47)
 r(1,74,46,82,49);r(3,74,46,82,47);r(4,78,46,81,46)
 r(3,75,50,80,50);d(4,80,50)
 // Mask wells then draw wheels and painted upper arches.
 for(const x of [17,65]){
   e(1,x,49,10.4,9.6)
   hub(g,x,49)
   l(5,1,x-10,48,x-9,44,x-5,40,x-2,39,x+3,39,x+7,41,x+10,46,x+10,49)
   l(7,1,x-10,45,x-7,41,x-3,39,x+3,39,x+6,40)
   l(4,1,x-6,40,x-3,39,x+1,39)
 }
 // Passenger edge and wing mirror.
 l(1,1,29,40,35,41,46,41,55,39)
 r(1,25,36,29,39);r(7,26,36,28,37);d(4,26,36)
},travel,fixed)

function spoke(g,x,y,radius,metal){
 const {e,r,l,d}=g
 e(1,x,y,radius);e(2,x,y-.6,radius-1)
 e(1,x,y,radius-2);e(metal,x,y,radius-3)
 e(0,x,y,radius-4.4)
 for(let j=0;j<10;j++){
   const t=Math.PI*j*.2+.095
   const a=x+Math.round((radius-4.2)*Math.cos(t)),b=y+Math.round((radius-4.2)*Math.sin(t))
   l(j%2?2:3,1,x,y,a,b)
 }
 l(4,1,x-radius+4,y-3,x-radius+6,y-6,x-radius+8,y-8)
 e(1,x,y,3.25);e(metal,x,y,2.05);d(4,x-1,y-1)
}
sprite('vintage-bicycle|vintage bicycle|vintage bike|vintage pushbike|retro bicycle|retro pushbike|city cruiser bicycle|commuter bicycle|classic bicycle|pixel bicycle',bike,'boulevard',g=>{
 const {r,e,d,l,p}=g
 // Thin bright rims on chunky tires. Keep clear negative space between spokes.
 spoke(g,17,54,15.7,3);spoke(g,66,54,15.7,3)
 l(1,3,54,41,61,38,70,38,76,41)
 l(6,2,55,41,61,38,70,38,76,41)
 r(7,62,38,69,38)
 // Chrome fork, sprung lamp and leather handle wraps.
 l(1,4,17,54,21,49,28,30,31,25,31,18)
 l(3,2,17,54,21,49,28,30,31,25,31,18)
 l(4,1,18,52,21,47,26,34)
 l(1,3,23,32,29,32)
 e(1,21,31,4.5,4.2); e(5,22,31,3.1,2.6)
 e(4,20,31,2.2,3.1);d(7,22,31)
 l(1,4,26,17,31,17,34,20,37,20)
 l(3,2,26,17,31,17,34,20,37,20)
 r(1,24,15,29,18);r(5,25,16,28,17);r(7,25,16,28,16)
 r(1,33,18,39,21);r(5,34,19,38,20);r(7,34,19,38,19)
 // Rear support, chain cover and far pedal.
 l(1,2,56,36,66,54,72,36)
 r(1,54,34,75,36);r(3,55,34,74,35);r(4,56,34,69,34)
 l(1,3,43,53,49,59,53,59);r(1,49,59,55,60)
 l(1,4,66,54,43,54,52,36,66,54)
 l(5,2,66,54,43,54,52,36,66,54)
 l(7,1,55,39,65,53)
 p(1,42,48,67,51,68,55,44,59,40,57)
 p(5,42,50,66,52,67,54,44,57,41,56)
 l(6,2,45,51,66,53);l(7,1,45,51,64,52)
 // Petrol-teal double-diamond frame with a polished top edge.
 l(1,5,28,31,52,33,43,53,27,33)
 l(5,3,28,31,52,33,43,53,27,33)
 l(6,2,28,31,52,33,43,53,27,33)
 l(7,1,29,30,50,32);l(7,1,28,34,42,52)
 l(1,4,26,35,28,29);l(6,2,26,35,28,29)
 r(4,27,30,29,31)
 l(1,4,44,51,52,36);l(3,2,44,51,52,36)
 l(6,2,44,52,50,39);l(7,1,44,50,49,39)
 p(1,44,35,49,34,55,33,58,34,57,37,54,38,46,37)
 l(2,2,46,36,54,35,56,35);r(3,53,34,56,34)
 // Chainring and a forward pedal under the boot.
 e(1,43,53,6.1);e(3,43,53,4.8);e(2,43,53,3.8)
 e(4,43,53,2.3);l(1,3,43,53,37,46)
 l(3,1,43,52,38,46);r(1,33,45,40,47);r(4,34,45,39,45)
 e(1,66,54,2.7);d(4,65,53)
},travel,fixed)

sprite('vintage-motorcycle|vintage motorcycle|vintage motorbike|classic motorcycle|retro motorcycle|retro motorbike|vintage scrambler|touring motorcycle|pixel motorbike',moto,'coastline',g=>{
 const {r,e,d,l,p}=g
 for(const x of [15,66]){
   e(1,x,52,12.6);e(2,x,51,10.6);e(1,x,52,9.7)
   e(3,x,52,8.4);e(1,x,52,6.7);e(2,x,52,5.4)
   for(let a=0;a<6;a++){
    const u=Math.PI*a/3+.2
    l(3,2,x,52,x+Math.round(7*Math.cos(u)),52+Math.round(7*Math.sin(u)))
   }
   e(1,x,52,4.0);e(3,x,52,3.25);e(2,x,52,2.05);r(4,x-2,50,x-1,51)
   l(4,1,x-7,49,x-5,46,x-2,44,x+1,44)
 }
 // Rear fender, tail light, spring and gearbox cradle.
 p(1,51,39,62,36,73,36,80,41,80,44,72,41,65,40,56,44)
 p(6,53,39,63,37,72,37,78,40,73,39,65,39,59,41)
 l(7,1,63,37,71,37,75,39);r(1,78,39,82,43);r(6,79,40,81,42);d(4,80,40)
 l(1,6,29,39,35,53,43,55,66,52,54,39,29,38)
 l(3,3,33,41,36,53,46,54,66,52)
 l(2,3,31,38,46,46,63,52)
 l(1,5,60,40,65,52);l(2,3,60,40,65,52)
 for(let y=0;y<4;y++)r(3,59+y,41+2*y,62+y,41+2*y)
 // Front mudguard and twin fork with fluid reflections.
 p(1,1,48,4,41,9,38,18,37,24,40,28,45,27,48,21,43,13,41,7,43)
 p(6,3,45,6,41,10,39,17,38,23,40,25,43,19,41,11,40,7,42)
 l(7,1,5,42,10,39,17,38);r(4,8,40,11,40)
 l(1,6,15,52,27,29,30,25)
 l(3,3,15,52,27,29,30,25);l(4,1,15,49,23,34)
 l(2,3,16,51,21,42)
 r(3,16,47,19,48);e(1,15,52,3.1);e(3,15,52,2.0);d(4,14,51)
 // Lower frame and a finned engine, with brass cap.
 p(1,28,37,38,35,49,39,55,45,53,53,47,56,32,55)
 p(2,30,40,38,37,48,40,52,45,52,52,35,54)
 for(let j=0;j<3;j++)l(3,1,31+j,42+j*2,40+j,41+j*2)
 e(1,44,49,6.3);e(3,44,49,5.1);e(2,44,49,4.2);e(5,44,49,2.8);e(7,43,48,1.65)
 r(5,52,42,56,47);r(6,53,42,55,45)
 // Swept exhaust, steel frame glints, toe peg.
 l(1,5,31,42,29,49,34,56,48,57,72,54)
 l(3,2,31,42,29,49,34,56,48,57,72,54)
 l(4,1,29,48,34,55,43,56)
 p(1,51,55,74,51,76,56,53,59)
 p(3,53,56,73,52,74,55,54,58)
 l(4,1,56,55,72,53);r(2,72,54,73,55)
 r(1,32,49,39,51);r(4,33,49,37,49)
 // Two-tone lacquer tank, long black leather saddle, pilot light.
 p(1,25,34,30,29,37,29,44,33,49,39,47,42,34,41,27,38)
 p(5,27,34,31,30,37,30,43,34,47,39,45,41,32,39)
 p(6,27,34,31,30,37,30,42,33,46,38,36,38,30,37)
 p(7,28,34,31,31,37,30,40,32,33,32,31,34)
 l(4,1,29,33,32,31,35,31)
 p(4,34,35,41,35,43,37,37,37)
 r(1,31,28,34,29);r(3,31,28,33,28)
 p(1,43,36,53,36,60,33,66,33,68,36,65,38,54,41,46,40)
 p(2,46,37,53,37,60,34,65,34,66,36,54,39,48,39)
 l(3,1,55,36,61,34,65,34)
 // Twin near/far bar grips and distinct warm round headlamp.
 l(1,5,27,30,30,23,33,23);l(3,2,27,30,30,23,33,23)
 l(1,3,24,20,31,20,35,23,39,23)
 l(3,1,25,20,31,20,35,23,39,23)
 r(1,23,18,28,21);r(5,24,19,27,20);r(7,24,19,27,19)
 r(1,34,21,39,24);r(2,35,22,38,23);r(3,35,22,38,22)
 l(1,3,24,28,28,28)
 e(1,20,29,6.0,6.4);e(3,20,29,4.75,5.25)
 e(5,19,29,4.35,5.0);e(7,18,29,3.5,4.2);e(4,17,28,2.3,3.5)
 r(3,20,24,22,24)
},travel,fixed)
