// Interior furniture and kitchen objects. Front elevations keep handles and
// other identifying silhouettes intact when reduced to a 72x48 diffusion grid.
import {sprite} from './pixels.mjs'
const walnut='1d1729 4a2533 85402c b66735 dd9546 f4c468 fff0c3'
const shelf='231831 583041 995336 e29a4b f3dd9b 23847c c5413d'
const ice='20172d 2c3b54 326378 4aa99b 90d8bc d87347 fff3d0'
const chrome='211730 36465b 7488a1 aed2d0 d85b39 eda454 fff2bc'
const oven='251932 3c384d 677083 a4b1bf 9e332d ed5b32 ffe298'
const ember='181229 403040 794045 aa5743 de6830 ffa734 fff185'
const silk='23172e 462139 803747 bf5344 df843d f8b74c ffefac'
function foot(g,x,y){g.r(2,x,y,x+5,y+3);g.r(3,x,y,x+1,y+2)}
sprite('grandfather-clock|grandfather clock|standing grandfather clock|floor clock|wooden grandfather clock|tall clock',walnut,'clockchamber',g=>{
 const {e,r,l,p,d,edge}=g
 foot(g,24,77);foot(g,53,77)
 e(2,42,7,6);e(5,41,6,4.5);e(7,40,4,1.4)
 for(const x of [23,60]){r(3,x-1,8,x+1,21);e(5,x,9,2.5)}
 e(2,42,24,20.7);e(4,42,23,18.4)
 r(2,22,19,61,38);r(3,24,36,59,72)
 r(1,30,36,53,70);r(2,32,36,51,67)
 l(6,2,42,38,42,60);e(4,42,60,6);e(6,41,59,5);e(7,39,57,2)
 for(const x of [26,56]){r(4,x,35,x+2,70);r(5,x,38,x,66)}
 r(2,21,69,62,77);r(4,22,70,61,73);r(5,23,70,56,71)
 r(3,19,75,64,78);r(4,21,75,62,75)
 r(3,20,35,63,38);r(5,22,35,60,36)
 e(1,42,21,15.5);e(5,42,21,14.5);e(7,42,21,12.2)
 for(let i=0;i<12;i++){
  const x=42+Math.round(10*Math.cos(i*Math.PI/6)),y=21+Math.round(10*Math.sin(i*Math.PI/6))
  r(2,x,y,x+1,y+1)
 }
 l(1,2,35,17,42,21,48,14);e(3,42,21,2)
 d(7,41,21);edge()
})
sprite('bookcase|bookcase|bookcases|shelf of books|wooden bookcase|bookshelves|shelves of books|shelving unit',shelf,'library',g=>{
 const {r,p,l,edge}=g
 r(2,9,5,74,78);r(3,11,8,72,76);r(1,15,10,68,73)
 for(let floor=0;floor<3;floor++){
   const y=29+floor*22
   r(2,16,y-17,67,y-1)
   const fills=[[6,7,3,4,6,5,7],[7,6,4,7,6,5,3],[4,3,6,5,7,6,4]][floor]
   let x=17
   for(let i=0;i<fills.length;i++){
    const w=[5,6,4,7,5,4,5][i],h=[17,12,15,16,13,17,14][(i+floor*3)%7]
    const dx=(i===4&&floor!==2?5:0)
    const left=x+dx,ink=fills[i]
    p(ink,x,y-1,left,y-h,left+w-1,y-h,x+w-1,y-1)
    l(ink===5?4:5,1,left,y-h+2,left+w-2,y-h+2)
    if(w>4)l(2,1,x+w-1,y-1,left+w-1,y-h)
    if(i%3===1)r(5,x,y-4,x+w-2,y-4)
    x+=w+1+dx
   }
   r(3,12,y,71,y+3);r(4,12,y,70,y+1)
 }
 r(3,6,4,77,9);r(4,7,4,76,6);r(5,11,4,56,4)
 for(const x of [11,69]){r(4,x,9,x+1,74);r(2,x-1,77,x+3,80)}
 edge(1,2)
})
sprite('refrigerator|refrigerator|fridge|fridges|refrigerators|icebox|retro fridge|freezer|kitchen fridge',ice,'kitchen',g=>{
 const {r,p,l,e,edge}=g
 foot(g,22,77);foot(g,58,77)
 p(2,15,8,22,3,58,3,68,8,70,15,70,73,65,78,19,78,15,73)
 p(3,58,5,66,9,69,14,69,71,64,77,59,77)
 p(4,17,10,23,4,58,4,62,8,62,73,59,76,20,76,17,72)
 p(5,18,10,23,5,57,5,60,8,25,8,22,11,22,71,18,70)
 p(5,24,10,57,10,56,17,48,20,25,22)
 l(7,2,19,12,24,6,45,6)
 r(1,16,29,69,31);r(5,19,32,60,33)
 for(const y of [19,36]){
  const h=y<30?6:14
  r(2,23,y,28,y+h+1);r(7,23,y,26,y+h);r(3,24,y+h,26,y+h)
 }
 r(2,43,13,56,15);r(7,43,13,54,14)
 p(7,42,40,54,43,51,56,39,53);l(2,1,44,46,50,47);l(2,1,43,49,48,50)
 e(6,48,41,3);r(7,47,39,48,40)
 r(2,36,72,57,73);r(3,36,69,56,69);edge(1,2)
})
sprite('toaster|toaster|toasters|bread toaster|pop up toaster|electric toaster|retro toaster|two slice toaster',chrome,'kitchen',g=>{
 const {r,e,l,p,edge}=g
 foot(g,15,66);foot(g,59,66)
 p(2,6,38,11,31,58,26,72,30,75,36,75,61,69,66,13,69,6,64)
 p(3,8,39,17,31,58,27,70,31,73,37,72,60,63,64,12,67,8,62)
 p(4,7,37,14,31,59,27,71,32,59,38,11,41);l(1,3,16,36,62,31)
 function toast(x,y){
  p(1,x,y+20,x-1,y+6,x+3,y,x+22,y-2,x+26,y+1,x+27,y+15)
  r(5,x,y+1,x+24,y+17);e(5,x+4,y+3,6,5);e(5,x+19,y+1,6,5)
  e(7,x+4,y+3,4,3);e(7,x+19,y+1,4,3);r(7,x+2,y+2,x+22,y+16)
  p(6,x+3,y+14,x+3,y+6,x+8,y+3,x+20,y+3,x+22,y+14)
  r(5,x+6,y+10,x+8,y+11);r(7,x+16,y+6,x+18,y+7)
 }
 toast(37,18);toast(16,22)
 p(2,9,39,65,34,67,45,64,60,10,66)
 p(4,10,40,62,36,62,61,13,65,10,61)
 p(3,35,38,61,36,61,56,52,61,30,61)
 p(7,13,41,38,39,27,49,12,53)
 l(7,2,12,61,45,59);r(2,69,39,71,55)
 r(1,67,43,80,47);r(5,72,42,80,45);r(6,72,42,78,43)
 e(1,53,53,5);e(5,52,52,4);e(7,51,51,2);r(2,18,57,31,58)
 edge(1,2)
})
sprite('oven|oven|ovens|kitchen stove|kitchen range|gas stove|baking oven|stove top|cooker stove|stovetop oven',oven,'kitchen',g=>{
 const {r,p,l,e,edge}=g
 foot(g,13,77);foot(g,64,77)
 r(2,8,16,75,78);p(4,9,16,19,5,65,5,74,16)
 for(const x of [28,55]){
   e(1,x,10,11,4.5);e(3,x,10,7,3);e(1,x,10,5.5,2)
   r(1,x-2,4,x+1,15)
 }
 r(4,10,17,73,28);r(7,11,17,68,18)
 for(const x of [17,27,56,66]){
  e(1,x,23,4.1);e(3,x,22,3);r(7,x,19,x+1,21)
 }
 r(1,35,20,48,26);r(6,38,22,40,24);r(6,44,22,46,24)
 r(3,10,31,73,72);r(2,14,33,69,70)
 r(1,17,38,66,67);r(5,20,41,63,63)
 p(6,22,44,60,44,61,56,53,61,25,61)
 e(5,42,55,15,6);e(7,41,54,14,5);e(6,41,56,12,3)
 r(1,19,59,64,61);r(4,15,32,68,35);r(7,19,32,62,32)
 p(4,20,42,36,42,20,54);p(4,60,50,62,48,62,60,52,60)
 for(let x=18;x<66;x+=5)r(1,x,73,x+2,76)
 edge(1,2)
})
sprite('fireplace|fireplace|fireplaces|hearth|brick fireplace|brick hearth|lit fireplace|open fireplace|fire place',ember,'cabin',g=>{
 const {p,r,e,l,edge}=g
 r(2,8,6,75,74)
 for(let j=0;j<8;j++){
  const y=11+j*8
  for(let i=0;i<5;i++){
   const x=9+i*17-(j%2)*8
   if(x>74)continue
   r(3,Math.max(x,9),y,Math.min(x+15,74),y+6)
   r((i+j)%3===1?2:4,Math.max(x,9),y,Math.min(x+14,74),y+1)
  }
 }
 e(1,42,40,23.6,21.4);r(1,19,40,65,73)
 for(let j=-3;j<=3;j++){
  const a=j*.42,x=Math.round(42+25*Math.sin(a)),y=Math.round(41-25*Math.cos(a))
  r(2,x-4,y-4,x+4,y+4);r(4,x-3,y-4,x+3,y+2);r(5,x-2,y-4,x+3,y-3)
 }
 e(3,42,61,18,10)
 p(5,25,64,24,54,29,45,30,51,36,42,36,31,47,43,47,52,54,45,59,56,58,64,47,69,34,69)
 p(6,30,65,29,56,33,59,37,47,41,40,42,50,47,56,53,51,53,64,48,68,34,68)
 p(7,36,65,40,51,43,60,48,58,46,67,39,69)
 e(6,50,38,1.9,3);e(7,30,38,1.3,2)
 l(1,6,27,63,53,69);l(3,3,27,63,53,69)
 l(1,6,30,70,57,63);l(4,3,30,69,57,62)
 r(1,3,5,80,12);r(3,4,6,79,10);r(4,5,6,78,7);r(5,8,6,49,6)
 r(2,2,73,81,78);r(4,3,73,80,74);edge(1,2)
})
sprite('table-lamp|table lamp|bedside lamp|nightstand lamp|reading light|lamp with shade|lamp with a shade|brass table lamp',silk,'bedroom',g=>{
 const {l,p,r,e,edge}=g
 e(2,41.5,76,20,5);e(4,41.5,74,16,4);e(6,41,73,11,2.5)
 r(3,37,38,46,73);r(6,39,42,42,71)
 e(3,41.5,57,10,12);e(5,40,56,8,11)
 e(6,38,54,5,7);e(7,37,52,2.5,3)
 l(2,1,60,37,60,53);e(5,60,54,2.8)
 e(5,41.5,5,4.2);e(7,40,4,2.3)
 p(3,7,41,22,9,61,9,76,41)
 p(4,9,40,24,9,57,9,68,40)
 p(5,16,40,26,9,52,9,58,40)
 p(6,25,40,32,9,46,9,48,40)
 p(7,33,40,37,10,42,10,42,40)
 for(const [a,b] of [[23,14],[29,23],[37,32],[45,46],[54,61],[60,70]])l(4,1,a,10,b,39)
 r(2,21,7,62,10);r(5,22,7,61,8);r(6,27,7,46,8)
 e(2,41.5,42,34.5,4.8);e(6,41.5,42,31,2.8);e(7,41.5,44,9,4.3);edge()
})
