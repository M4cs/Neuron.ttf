import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P} from '../designstudy/ink.mjs'
const colors={red:[B,R,O,Y],golden:[B,O,Y,F],blue:[N,A,C,I],purple:[S,V,U,P],green:[N,L,G,Y],rose:[B,R,P,F],silver:[S,N,I,F]}
const origins={
 'red panda':[-9,4],toad:[-8,3],fox:[-11,4],robot:[-7,5],wizard:[-8,4],cat:[-8,3],rabbit:[-8,4]
}
const kind={russet:0,brush:2,fjord:3,harbor:0,gauge:1,beacon:3,pond:0,bark:1,crest:3,
 bracken:0,maple:1,summit:2,midnight:0,wayfarer:1,astral:2,tabby:0,cloud:1,sphinx:2,harespring:0,lop:1,snowcap:2}
const coats=[[S,N,A],[S,V,U],[N,L,G],[B,R,O]]
const notes=[[0,0,0,0,0,0],[2,-2,1,2,-2,2],[-1,3,-2,-1,2,-2],[2,1,2,-2,-3,1],
 [-3,-1,-1,2,-1,-2],[0,3,1,-2,3,1],[3,-3,0,0,2,2],[-2,-2,2,-1,1,-1]]
export function motion(row){
 const {actor,action,color,design,gesture:v}=row
 const [shift,sway,lift,reach,bend,stride]=notes[v]
 const eating=action==='eating',pouring=action==='pouring',painting=action==='painting',holding=action==='holding'
 const cx=(painting?60:holding?59:58)+shift,cy=40+(stride>0?1:0)
 const hx=cx-(painting?3:5)+sway,hy=(actor==='wizard'?23:22)+lift, [u,d]=origins[actor],mouth=[hx+u,hy+d]
 const hands=[],feet=[[cx-7-stride,55],[cx+4+stride,56]],elbows=[]
 const extra={}
 if(eating){
   const bowl=[mouth[0]-11+reach,40+lift],tip=[mouth[0]-11+Math.min(0,bend),mouth[1]-1+reach]
   hands.push([bowl[0]+8,bowl[1]+4],[tip[0]+10,Math.max(mouth[1]+5,tip[1]+5+Math.floor(stride/2))])
   elbows.push([cx-12+sway,43+bend],[cx+2+sway,36+bend])
   Object.assign(extra,{bowl,tip})
 }
 if(pouring){
   const pot=[Math.max(23,hx-27+reach),26+lift],spout=[pot[0]-12,pot[1]+1+bend]
   const cup=[Math.max(10,spout[0]-3+stride),43+stride]
   hands.push([cup[0]+9,cup[1]+2],[pot[0]+10,pot[1]-2])
   elbows.push([cx-16,41+bend],[cx-2,38+sway]);Object.assign(extra,{pot,spout,cup})
 }
 if(holding){
   const stone=[hx-24+reach,28+lift]
   hands.push([stone[0]-5,stone[1]+6-stride],[stone[0]+5,stone[1]+8])
   elbows.push([cx-16,40+bend],[cx+1,41+stride])
   Object.assign(extra,{stone})
 }
 if(painting){
   const board=[6+reach,10+Math.floor(lift/2)],tip=[board[0]+28,board[1]+15+bend*2]
   const tray=[cx-21,45+stride]
   hands.push([tray[0]+6,tray[1]+1],[tip[0]+9,tip[1]+6+stride])
   elbows.push([cx-9,44+bend],[cx,36+bend])
   Object.assign(extra,{board,tip,tray})
 }
 const coat=coats[(kind[design]+['eating','pouring','holding','painting'].indexOf(action))%4]
 const scarf=eating?R:holding?V:painting?G:O
 const eyeColor=holding?C:color==='blue'?Y:color==='red'?C:O
 return {...row,cx,cy,hx,hy,mouth,hands,feet,elbows,eating,pouring,holding,painting,kind:kind[design],ink:colors[color],coat,scarf,
    eyeColor,eye:eyeColor,glint:holding?I:Y,rim:holding?C:F,lean:sway,bend,lift,stride,reach,...extra}
}
