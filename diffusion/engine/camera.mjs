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
// A group camera repeats the whole foreground in a single setting.
// The projection and stochastic sampler still run at every output site.
// Quantities two and three use real slots, so e.g. two drivers can share
// one vehicle. Larger counts occupy a single shared composition.
const amounts=['four','five','six','seven','eight','nine','ten','eleven','twelve']
for(const [i,word] of amounts.entries()){
 const count=i+4,columns=count<=4?2:count<=6||count===9?3:4
 const rows=Math.ceil(count/columns),per=Math.ceil(count/rows)
 const scale=Math.floor(Math.min(1000/per,980/rows))
 const tiles=[]
 for(let j=0;j<rows;j++){
    const size=Math.ceil((count-tiles.length)/(rows-j))
    for(let p=0;p<size;p++)tiles.push([Math.round(500+(2*p+1-size)*scale/2),Math.round((2*j+1)*500/rows),scale])
 }
 const aliases=count===4?'|quartet of|a quartet of|four of':count===6?'|half a dozen|a half dozen|six of':count===12?'|dozen|a dozen|one dozen|a dozen of':''
 const terms=[word,count,'group of '+word,'a group of '+word,'a group of '+count,'team of '+word,word+' little'].join('|')
 cameras.push({...lens('Group of '+count,terms+aliases),tiles})
}
// A prefix such as "two flying pigs" repeats the actor together with
// its wings. These two lenses are compiler targets, not standalone
// dictionary words. "Two pigs in a car" still uses separate subjects.
cameras.push({...lens('Group of 2',''),tiles:[[250,500,500],[750,500,500]]},
             {...lens('Group of 3',''),tiles:[[250,250,492],[750,250,492],[500,750,492]]})
// Retain the reference framing at seed 5218. Use small translations
// without rescaling to preserve the fine edges of the model's output.
const auto=[0,10,11,12,13,14,15,16,17]
export const cameraSeeds=Array.from({length:100},(_,i)=>auto[((i+81)*17)%auto.length])
export function cameraMap(w,h,{box:[cx,cy,scale,fx,fy,tilt],tiles}){
 return Array.from({length:w*h},(_,i)=>{
    if(tiles){
       for(const [tx,ty,k] of tiles){
          const u=w/2+Math.floor((i%w*1000+500-tx*w)/k)
          const v=h/2+Math.floor((Math.floor(i/w)*1000+500-ty*h)/k)
          if(u>=0&&v>=0&&u<w&&v<h)return v*w+u
       }
       return 0
    }
    const dx=i%w*1000+500-cx*w,dy=Math.floor(i/w)*1000+500-cy*h
    const x=w/2+Math.floor(fx*(dx*1000+tilt*dy)/(scale*1000))
    const y=h/2+Math.floor(fy*dy/scale)
    return x>=0&&y>=0&&x<w&&y<h?y*w+x:0
 })
}
