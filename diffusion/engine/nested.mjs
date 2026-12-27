// A second action can occupy a smaller region inside the first scene.
// Compile the inner actor and its prop from exactly the same two-actor
// pose data used for a full-size shot. Reuse the learned field, ink and
// sampler. Neither the nested prompt nor a raster cache is a font asset.
export function nest(rules,layouts,triples,quads){
 const windows=new Map([
    ['painting',[ 'on canvas',[238,398,402],'painting']],
    ['dreaming of',['thought',[679,349,508],'dreaming about']],
    ['photographing',['photo subject',[752,538,549],'photographing']]
 ])
 const used=new Set(quads.map(q=>[q.first,q.second,q.third].join('|')))
 const inner=rules.flatMap(({name,b},i)=>b&&!['recipient','passenger','on canvas','ingredient','photo subject','thought'].includes(name)?[i]:[])
 for(const [first,[second,viewport,title]] of windows){
    const outer=triples.find(t=>t.first===first&&t.second===second)?.index
    if(outer===undefined)continue
    for(const child of inner){
       const third=rules[child].name
       if(used.has([first,second,third].join('|')))continue
       const pair=layouts[child].order.map(x=>x+2)
       const order=layouts[outer].order.flatMap(x=>x===2?pair:[x])
       const name=title+' a scene · '+third
       quads.push({first,second,third,name,index:layouts.length,setting:null})
       layouts.push({name,order,nest:{outer,child,viewport}})
    }
 }
 return {nestedRoles:inner.map(i=>rules[i].name)}
}

export function nestedFit({outer,child,viewport},fitting){
 const pair=fitting[child].slice(0,2).map(f=>({
    ...f,viewport,ops:f.ops.map(([k,slot])=>[k,slot+2])
 }))
 return [...fitting[outer].slice(0,2),...pair]
}

// Perform one fixed inverse camera mapping per viewport, before the
// inner scene's ordinary contact/rotation/motion placement. The signed
// divisions mirror the independent numerical model in fit_reference.py.
export function nestedViews(c,views,xs,ys,bad,table){
 const {l,vocab:v,txt:{mode,front,objects,scenes,back}}=c
 const crops=new Map()
 for(const [i,row] of v.layouts.entries()){
    const viewport=row.nest?.viewport
    if(!viewport)continue
    const id=mode[i]
    const k=viewport.join()
    if(!crops.has(k))crops.set(k,{viewport,ids:[]})
    crops.get(k).ids.push(id)
 }
 const rules=[]
 for(const {viewport,ids} of crops.values()){
    const actions=[xs,ys].map((refs,axis)=>{
       const n=refs.length,center=viewport[axis],size=viewport[2]
       const values=refs.map((_,i)=>{
          const j=Math.floor(n/2+((i+.5)*1000-center*n)/size)
          return refs[j]??bad[axis]
       })
       return [axis+1,table(l,refs[0],values)]
    })
    // Key both children from the enclosing layout, keeping a single
    // view ID for every camera that can display the same inner pose.
    rules.push(l.rule([xs,ys,objects,front,views,xs,ys,objects,back,xs,ys,scenes,ids],
       [...actions.map(([axis,op])=>[axis-1,op]),...actions.map(([axis,op])=>[axis+4,op])]))
 }
 if(rules.length)l.run(l.add(6,rules))
}
