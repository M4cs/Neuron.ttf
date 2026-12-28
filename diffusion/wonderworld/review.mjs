import {sheet} from './sheet.mjs'
import {draw} from './art.mjs'
import {row,worlds} from './scene.mjs'
const out=[]
for(let i=0;i<worlds.length;i++){
  for(let j=0;j<6;j++){
     const q=row(i,j,j%3,(i*3+j)%16,j%2===1)
     out.push(draw(q))
  }
}
sheet('artwork.png',out,6,1)
const focus=[]
for(let i=0;i<7;i++){
  const j=[0,0,1,2,1,3,0][i]
  for(const p of [false,true])focus.push(draw(row(i,j,[0,1,1,0,0,1,2][i],5,p)))
}
sheet('pair-review.png',focus,2,2)
