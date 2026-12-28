import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P,stream} from './ink.mjs'
const colors={
 red:[B,R,O,Y],golden:[B,O,Y,F],blue:[N,A,C,I],purple:[S,V,U,P],
 silver:[S,N,I,F],rose:[B,R,P,F],green:[N,L,G,Y],bronze:[B,R,O,F]
}
const map={
 robot:['bronze','golden','blue','red','silver'],
 fox:['red','golden','silver','red','purple'],
 toad:['green','blue','green','blue','rose']
}
const coatColors=[[N,A,C],[B,R,O],[S,V,U],[B,O,Y],[N,L,G],[S,N,I]]
const tunics=['travel coat','work vest','silk sash','shoulder cape','striped jersey','pilot jacket']
const names={
 robot:['riveter','lantern','spindle','courier','astrolabe'],
 fox:['ember','fennec','silver','bristle','arctic'],
 toad:['reed','pebble','bull','tree','horned']
}
export function layout(row){
 const {actor,design,action,variant,light,setting,seed}=row
 const roll=stream(seed,11),{pick,int,chance}=roll
 const kind=names[actor].indexOf(design)
 const fly=action==='flying',fish=action==='fishing',book=action==='reading',music=action==='playing guitar'
 const pose=fly?'airborne':music?'standing':'seated'
 const facing=chance()?'left':'right'
 const floor=music?int(50,54):int(47,50)
 const cx=fly?int(45,58):music?int(51,66):fish?int(53,66):int(50,65)
 const cy=fly?int(34,41):music?floor-13:floor-2
 const posture=pick([-1,0,1])
 const lean=fly?-6:book?-2:music?0:pick([-2,-1,0])
 const hx=lean-(fly?5:actor==='fox'?3:2)+posture
 const hy=Math.max(16-cy,(fly?-13:book?-18:-20)+(actor==='toad'?1:0)+int(-1,1))
 const outfit=pick(tunics)
 const base=map[actor][kind]
 let color=variant%3===0?base:pick(actor==='robot'?['bronze','silver','blue','green','red','purple']:actor==='toad'?['green','blue','rose','green','golden','purple']:['red','golden','rose','silver','purple'])
 if(fly&&actor==='fox'&&variant%2===0)color='purple'
 const ink=colors[color]
 const cloth=pick(coatColors.filter(v=>v[1]!==ink[1]&&v[2]!==ink[2]))
 const trim=pick([Y,F,C,O,P].filter(k=>k!==cloth[1]&&k!==ink[1]))
 const eye=actor==='robot'?pick([Y,C,I]):actor==='fox'?pick([C,Y,G]):pick([O,Y,G])
 const scarf=pick([R,C,Y,O,U,P].filter(k=>k!==ink[1]&&k!==ink[2]&&k!==cloth[1]))
 const gesture=pick(['resting','leaning','reaching','raised'])
 const beat=gesture==='raised'?-2:gesture==='resting'?1:0
 const wings=fly?pick(['feather','bat','petal','brass']):null
 const tailLift=pick([0,3,6,9])
 const bounce=int(-1,1)
 const hands=fish?[[-17+posture,-9+beat],[-10+posture,-5+beat]]:
   book?[[-17+posture,-4+beat],[-4+posture,-3+beat]]:
   music?[[-19+posture,-8+beat],[-4+posture,-3+bounce]]:
   [[-22+posture,-5+beat*2],[-6+posture,3+bounce]]
 const props=fish?['fishing rod','line','float']:book?['open book']:music?['guitar']:[wings+' wings']
 const mood=fish?'lonely':book?'absorbed':music?'joyful':'soaring'
 const b={...row,kind,pose,facing,fly,fish,book,music,cx,cy,floor,hx,hy,ink,color,lean,posture,outfit,cloth,trim,eye,scarf,gesture,beat,wings,tailLift,bounce,hands,props,mood}
 return b
}
