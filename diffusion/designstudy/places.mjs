import {setting} from './shores.mjs'
import {plane} from './ink.mjs'
import {examples} from './split.mjs'
import {board} from './board.mjs'
const grid=board(4,4,3)
let n=0
for(const row of examples()){
 if(row.variant!==7||row.action!=='fishing'||row.actor!=='robot'||row.design!=='riveter')continue
 const canvas=plane()
 setting(canvas,{...row,facing:'left'},{cx:59,floor:51,pose:'seated'})
 grid.add(n++,canvas.img)
}
grid.save('out/places.png')
