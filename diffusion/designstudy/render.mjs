import {plane} from './ink.mjs'
import {setting} from './shores.mjs'
import {layout} from './layout.mjs'
import {character} from './figures.mjs'

const daylight={sunset:'at sunset',moonlight:'in the moonlight',daylight:'on a sunny day',dawn:'at dawn'}
const place={
 'cherry pond':['beneath a cherry blossom tree','over a cherry blossom pond'],
 'pine lake':['beside a pine forest lake','over a pine forest lake'],
 harbor:['in a quiet harbor','above the lighthouse'],
 canal:['beside a city canal','over a city canal']
}
export function render(row){
 const b=layout(row),surface=plane()
 const geo=setting(surface,b,b)
 character(surface,b)
 if(b.facing==='right')surface.reflect()
 const {color,mood,outfit,pose,facing,props,gesture,fly}=b
 const {actor,action,light,setting:location}=b
 const subject=fly?color+' winged '+actor:mood+' '+actor
 const phrase=(subject.startsWith('absorbed')?'an ':'a ')+subject+' '+action+' '+place[location][+fly]+' '+daylight[light]
 const prompt=fly&&actor==='fox'&&color==='purple'?'a purple winged fox':phrase
 const caption='a '+color+(fly?' winged ':' ')+actor+' in a '+outfit+' '+action+' '+place[location][+fly]+' '+daylight[light]
 const details={...row,pose,facing,outfit,props,color,gesture,mood,prompt,caption,anchors:surface.anchors,...geo}
 return {img:surface.img,mask:surface.seg,details}
}
