// Shared original elementary forms. Each world defines its own values and light.
export function stars(g,top,count,bottom,inks=[3,10,12,8],salt=237){
 const {i,pick}=g.rng(salt)
 g.mark(0,'star')
 for(let n=0;n<count;n++){
   const x=i(0,191),y=i(top,bottom),v=i(0,24)
   if(v===0&&n%3===0)g.star(x,y,i(1,2),inks[3],inks[2])
   else if(g.hi||n%2===0)g.d(v<12?inks[0]:v<20?inks[1]:v<24?inks[2]:inks[3],x,y)
 }
}
export function solar(g,x,y,a,night=false){
 const {e,mark,r,d}=g
 mark(0,night?'moon':'sun')
 if(night){e(2,x,y,a+2);e(12,x,y,a);e(8,x-1,y-1,Math.max(1,a-2));d(12,x-2,y-1);r(12,x+1,y+2,3);d(12,x+4,y);d(12,x-4,y+3)}
 else{e(7,x,y,a+2);e(8,x,y,a);r(7,x-a+2,y+a*.56,a*2-3)}
 g.features[measure(night)]=[x,y,a]
}
function measure(n){return n?'moon':'sun'}
export function cloud(g,x,y,w,h,inks,salt=3){
 const {e,r,mark}=g; const {i,f}=g.rng(900+salt)
 mark(0,'cloud')
 const [dark,mid,light]=inks
 const lobes=[]
 for(let j=0;j<8;j++){
    const q=(j+.5)/8
    const a=w*(.09+f()*.11),b=h*(.45+f()*.7)*Math.sin(q*Math.PI)
    const v=y-b*.55
    lobes.push([x+(q-.5)*w,v,a,b*.72])
 }
 for(const [u,v,a,b] of lobes)e(light,u,v-1,a,b)
 for(const [u,v,a,b] of lobes)e(mid,u+1,v+1,a,b)
 for(const [u,v,a,b] of lobes)if(b>3)e(dark,u+3,v+3,a*.84,b*.58)
 r(dark,x-w*.57,y+2,w*1.08);r(mid,x-w*.52,y+3,w*.8);r(light,x-w*.33,y+5,w*.18)
}
export function ribbon(g,top,bottom,inks,number=24){
 const {i,pick}=g.rng(1840)
 g.mark(0,'cloud')
 for(let j=0;j<number;j++){
   const x=i(-14,178),y=i(top,bottom),w=i(5,28),c=pick(inks)
   g.r(c,x,y,w)
   if(j%3===0){g.r(c,x+5,y-1,w*.46);g.r(c,x+w+3,y,i(2,6))}
 }
}
export function range(g,base,amplitude,roughness,ink,seed,z=1){
 const {f}=g.rng(seed)
 const phase=f()*5.8
 let offset=0
 g.mark(z,'ridge')
 for(let x=0;x<=192;x+=g.out){
    offset=offset*.81+(f()-.5)*roughness
    const y=base-amplitude*(.76+.48*Math.sin(x*.034+phase)+.24*Math.cos(x*.117-phase))+offset
    g.r(ink,x,y,g.out,128-y)
 }
}
export function alpine(g,x,y,a,h,c,seed=22){
 const {p,l,mark}=g
 const [base,dark,snow,glint,half]=c
 const {f,i}=g.rng(seed)
 const slope=(q,noise=0)=>[x+q*a,y+h*(Math.abs(q)+noise)]
 const path=[...slope(-1.08,.05)]
 for(const [u,v] of [[-.8,.04],[-.68,-.06],[-.44,.01],[-.4,-.045],[-.33,-.022],[-.21,-.02],[-.16,.014],[-.08,-.04],[0,0],[.1,.06],[.17,.05],[.31,-.02],[.39,-.03],[.48,.035],[.59,-.03],[.68,.018],[.82,-.02],[1.08,.04]])path.push(...slope(u,v))
 mark(1,'ridge');p(base,...path,x+a*1.1,y+h*1.25,x-a*1.1,y+h*1.25)
 p(dark,x,y,...path.slice(20),x+a*.9,y+h*1.18,x-a*.07,y+h,x+a*.14,y+h*.66,x+a*.05,y+h*.62,x+a*.15,y+h*.42,x,y+h*.21)
 p(half,...slope(-.75,.07),...slope(-.33,-.022),x-5,y+8,x-a*.47,y+h*.68,x-a*.42,y+h*.53)
 p(snow,...path.slice(10,26),x+a*.32,y+h*.39,x+a*.2,y+h*.3,x+a*.22,y+h*.42,x+a*.04,y+h*.2,x+a*.06,y+h*.34,x-a*.08,y+h*.24,x-a*.29,y+h*.47,x-a*.21,y+h*.31,x-a*.43,y+h*.48)
 p(glint,x,y,x-3,y+6,x+2,y+10,x-3,y+8,x-a*.28,y+h*.31,x-a*.08,y+h*.04)
 l(half,1,x+1,y+3,x+a*.08,y+h*.12,x+a*.13,y+h*.28)
 for(let j=0;j<14;j++){
   const v=(f()*.65+.27)*h,side=j%3?-1:1,a0=x+side*(v/h)*a*f()*.9
   const length=i(2,9)
   l(side>0?base:half,1,a0,y+v,a0+side*length,y+v+length)
   if(j%4===0)l(snow,1,a0,y+v,a0+side*length*.48,y+v+length*.45)
 }
}
export function fir(g,x,y,h,c=0,edge=c,slant=0,salt=73){
 const {l,p,r,d}=g
 const {f,i}=g.rng(salt+x*79+y*127)
 const X=u=>x+slant*(1-u)
 l(c,h>40?3:h>26?2:1,x,y,x+slant,y-h)
 if(h<10){p(c,x-2,y-1,x+slant,y-h,x+2,y);return}
 const levels=h<22?4:h<48?6:9
 for(let j=0;j<levels;j++){
    const t=.1+.77*j/levels,b=.88/levels
    const u=X(t),v=y-h+h*t
    const a=h*(.036+t*.19)*(.77+f()*.44),down=h*b*1.8
    p(c,u,v-h*b*.46,u-a*.6,v+down*.6,u-a,v+down,u-a*.35,v+down*.87,u-a*.62,v+down*1.19,u,v+down*.86,u+a*.95,v+down*1.18,u+a*.62,v+down*.83,u+a,v+down*.92,u+a*.5,v+down*.48)
    if(h>25){
      l(edge,1,u-1,v+1,u-a*.6,v+down*.61,u-a,v+down)
      for(let j=0;j<4;j++){
         const dx=a*f()*(j%2?1:-1)
         d(j%2?c:edge,u+dx,v+down*.67+Math.abs(dx)*.3+i(-1,2))
      }
    }
 }
}
export function mirror(g,h,base,ink,seed=94){
 const {i,f,pick}=g.rng(seed),{W,H,u,img,dot}=g
 const top=g.q(h)
 g.mark(2,'water')
 for(let y=top;y<H;y++){
    const v=(y-top)/u,offset=i(-1,1)*(1+Math.floor(v/7))
    const yy=top-1-Math.min(top-1,Math.floor((y-top)*1.6))
    for(let x=0;x<W;x++){
       const xx=Math.max(0,Math.min(W-1,x+offset))
       const color=img[yy*W+xx]
       dot(ink[color]??base,x,y)
       if(g.overlay[yy*W+xx])g.overlay[y*W+x]=1
    }
 }
}
export function ripples(g,top,bottom,inks,count,seed=813){
 const {i,pick}=g.rng(seed)
 g.mark(2,'wave')
 for(let j=0;j<count;j++){
    const x=i(-4,191),y=i(top,bottom),a=i(1,9)*(1+(y-top)/80)
    if(g.hi||j%2===0)g.r(pick(inks),x,y,a)
 }
}
export function rocks(g,x,y,w,h,c){
 const {p,l}=g
 const [shadow,mid,lit]=c
 p(shadow,x-w*.56,y,x-w*.43,y-h*.65,x-w*.15,y-h,x+w*.32,y-h*.81,x+w*.52,y-h*.35,x+w*.47,y)
 p(mid,x-w*.56,y-1,x-w*.43,y-h*.65,x-w*.15,y-h,x+w*.23,y-h*.88,x+w*.07,y-h*.41,x-w*.21,y-h*.3,x-w*.25,y)
 l(lit,1,x-w*.43,y-h*.65,x-w*.15,y-h,x+w*.2,y-h*.89)
}
export function margin(g,contact=108,mode='ground',safe=[48,44,144,108]){
 g.anchors={left:[68,contact],center:[96,contact],right:[124,contact]}
 g.features.surface=mode;g.features.safe=safe;g.features.contactY=contact
}
