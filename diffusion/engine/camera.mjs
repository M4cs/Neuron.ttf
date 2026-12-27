// An inverse camera transform on the learned foreground, evaluated by
// GSUB before any prompt-specific placement. The scenery stays put.
const lens=(name,terms,x=500,y=500,scale=1000,flipX=1,flipY=1,shear=0)=>({
    name,phrases:terms?terms.split('|'):[],box:[x,y,scale,flipX,flipY,shear]
})
export const cameras=[
 lens('Fixed','fixed shot|fixed camera|centered|centred|center frame|locked shot'),
 lens('Close-up','close up|closeup|zoomed in|zoom in|tight shot|large subject',500,520,1220),
 lens('Wide','wide shot|wide angle|zoomed out|zoom out|distant shot|far away',500,548,743),
 lens('Miniature','miniature|tiny|very small|in the distance|long shot',500,590,485),
 lens('Left','on the left|left side of the frame|frame left',292,535,775),
 lens('Right','on the right|right side of the frame|frame right',708,535,775),
 lens('Mirrored','mirrored|mirror image|flipped horizontally|facing the other way',500,500,1000,-1),
 lens('Inverted','upside down|inverted shot|flipped vertically',500,500,1000,1,-1),
 lens('Tilt left','tilted|leaning left|tilting left|tilted left',500,500,970,1,1,-235),
 lens('Tilt right','leaning right|tilting right|tilted right',500,500,970,1,1,235),
 lens('Offset left','pan left',458,500), lens('Offset right','pan right',542,500),
 lens('Raised','pan up',500,465), lens('Lowered','pan down',500,535),
 lens('High left','high left shot',469,480),lens('High right','high right shot',531,480),
 lens('Low left','low left shot',469,520),lens('Low right','low right shot',531,520)
]
// Retain the reference framing at seed 5218. Use small translations
// without rescaling to preserve the fine edges of the model's output.
const auto=[0,10,11,12,13,14,15,16,17]
export const cameraSeeds=Array.from({length:100},(_,i)=>auto[((i+81)*17)%auto.length])
export function cameraMap(w,h,{box:[cx,cy,scale,fx,fy,tilt]}){
 return Array.from({length:w*h},(_,i)=>{
    const dx=i%w*1000+500-cx*w,dy=Math.floor(i/w)*1000+500-cy*h
    const x=w/2+Math.floor(fx*(dx*1000+tilt*dy)/(scale*1000))
    const y=h/2+Math.floor(fy*dy/scale)
    return x>=0&&y>=0&&x<w&&y<h?y*w+x:0
 })
}
