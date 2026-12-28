// Geometry in continuous texel coordinates, 0..84. Pixel centers are i+0.5.
// Use a single generic training-mean rider for all placements. The compiler
// uses a centered 0.873 image fit inside a 3:2 field, in thousandths.
export const trainee={far:[14.363,38.655],near:[26.573,43.196],hip:[48.232,67.707]}
const r3=x=>Math.round(x*1000)/1000
export function mount(name,k,x,y,s,midY,front,steering){
 const fit=([u,v])=>[r3(x+k*(u-trainee.far[0])),r3(y+k*(v-trainee.far[1]))]
 const [cx,cy]=fit([42,42])
 const actor=[Math.round(500+(cx-42)*s*.873/84/1.5),Math.round(midY+(cy-42)*s*.873/84),Math.round(k*s)]
 const vehicle=[500,midY,s]
 const world=([u,v])=>[r3(500+(u-42)*s*.873/84/1.5),r3(midY+(v-42)*s*.873/84)]
 const far=fit(trainee.far),near=fit(trainee.near),hip=fit(trainee.hip)
 const order=front==='rider'?[0,1]:[1,0]
 return {name,a:actor,b:vehicle,order,ratio:k,steering,far,near,hip,normalized:{far:world(far),near:world(near),hip:world(hip)}}
}
export const mounts=[
 mount('vintage-roadster', .50,32.0,31.5,1430,646,'vehicle',[29,28,41,39]),
 mount('vintage-bicycle',.69,27.5,17,1004,636,'rider',[24,15,40,22]),
 mount('vintage-motorcycle',.70,26,20,1130,635,'rider',[23,18,40,25])
]
