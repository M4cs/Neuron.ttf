import {mix} from './ink.mjs'
export const worlds=[
 ['deep space','a ringed planet',['violet','aqua','rose'],['Veil','Hourglass','Ember arc','Orion spur','Echo shell','Lagrange']],
 ['autumn Japanese village','a vermilion torii gate',['afternoon','sunset','moonlight'],['Kaya row','Pond lane','East rise','Stone stream','Hillside','River bend']],
 ['Tokyo at night','a crescent moon',['blue hour','midnight','neon dusk'],['Shiba quay','Canal train','Rooftop','Bay road','Hills','Skywalk']],
 ['underwater reef','a sunken arch',['aquamarine','sunbeams','twilight'],['Twin fans','Lagoon','Cleft','Sand falls','Blue hole','Spur']],
 ['floating citadel','a pale moon',['daylight','sunset','dawn'],['Stone crown','Pillar keep','Mist gates','Terrace spires','Two courts','Walled chapel']],
 ['pine mountain lake','a lake cabin',['daylight','sunset','moonlight'],['High lake','Fir ridge','Glacier pass','Two peaks','North bank','Reed inlet']],
 ['rainy harbor','a moored sailboat',['dusk','night','overcast'],['Western light','Wet jetty','Mudflats','Breakwater','Old pier','Steps']]
]
export function row(world,design=0,light=0,variant=0,prop=false){
 const [setting,thing,lights,designs]=worlds[world],seed=mix(672001+((world*6+design)*16+variant)),id=((((world*6+design)*3+light)*16+variant)*2+Number(prop))
 const split=design<4?'train':design===4?'calibration':'test_design'
 const prompt=setting+(prop?' with '+thing:'')
 return {id,world,setting,place:setting,design:designs[design],layout:design,light:lights[light],lighting:lights[light],tone:light,variant,seed,prop,object:prop?thing:'none',split,source:'wonderworld/'+world+'/'+design,prompt,caption:prompt+', '+lights[light]}
}
export function* examples(){
 for(let i=0;i<worlds.length;i++)for(let j=0;j<6;j++)for(let k=0;k<3;k++)for(let q=0;q<16;q++)for(const prop of [false,true])yield row(i,j,k,q,prop)
}
