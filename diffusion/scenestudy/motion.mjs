import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P,stream} from '../designstudy/ink.mjs'
import {plan} from './split.mjs'
const colors={red:[B,R,O,Y],golden:[B,O,Y,F],blue:[N,A,C,I],purple:[S,V,U,P],green:[N,L,G,Y],rose:[B,R,P,F],silver:[S,N,I,F],bronze:[S,B,O,Y]}
const finishes=[[B,R,O,Y],[N,A,C,I],[S,V,U,P],[B,O,Y,F]]
export function motion(r) {
 const {int,pick}=stream(r.seed,794),kind=[...plan.actors[r.actor].train,...plan.actors[r.actor].test].indexOf(r.design)
 const car=r.action==='driving',bike=r.action==='riding',fish=r.action==='fishing'
 const height=r.view==='high side'?1:r.view==='low side'?-1:0
 const cx=car?int(52,57):bike?int(48,55):int(56,65)
 const cy=(car?int(40,42):bike?int(37,38):int(39,42))+height
 const lean=car?int(-5,-1):bike?int(-9,-4):int(-4,0)
 const reach=int(-2,2),bounce=int(-1,1),pitch=pick([-2,-1,0,1,2])
 const hx=lean-2+int(-1,1),hy=Math.max((bike&&r.actor==='robot'?16:19)-cy,(bike&&r.actor!=='robot'?-17:-19)+pitch)
 const steering=car?pick([-2,-1,1,2]):0
 const hub=[-19+reach,-10+height]
 const hands=car?[[hub[0]-5,hub[1]-steering],[hub[0]+5,hub[1]+steering]]:
     bike?[[-22+reach,-11+height+bounce],[-14+reach,-8+height+bounce]]:
     [[-18+reach,-8+pitch],[-10+reach,-4+pitch]]
 const feet=car?[[-17,6],[-8,7]]:bike?[[-13,10],[-3+reach,12]]:[[-13+bounce,11+height],[-5+reach,15+height]]
 const rod=[hands[0][0]-int(19,27),hands[0][1]-int(10,18)]
 const float=[rod[0]+int(-2,2),int(52,59)-cy]
 const sun=[int(11,29),r.light==='daylight'?int(8,14):int(11,20),int(5,8)]
 const horizon=33+height*3+int(-2,2)
 const rim=r.light==='moonlight'?I:r.light==='sunset'?Y:F
 const glint=r.light==='moonlight'?C:r.light==='sunset'?O:I
 const paint=pick([0,1,2,3]),coat=pick([[S,N,A],[B,R,O],[S,V,U],[N,L,G]])
 const scarf=pick([P,R,Y,C]),tailLift=int(2,10),eyeColor=pick([C,O,G,Y])
 const gesture=car?(steering>0?'steering left':'steering right'):bike?(lean<-6?'tucked':'upright'):pitch<0?'lifting':'waiting'
 return {...r,car,bike,fish,kind,height,cx,cy,lean,reach,bounce,pitch,hx,hy,hub,hands,feet,rod,float,sun,horizon,rim,glint,
   steering,ink:colors[r.color],metal:finishes[paint],paint,coat,scarf,gesture,tailLift,eyeColor,
   horizonLine:cy+(bike?22:car?18:1),pose:plan.poses[r.action],outfit:pick(['aviator jacket','hoodie','padded vest'])}
}
