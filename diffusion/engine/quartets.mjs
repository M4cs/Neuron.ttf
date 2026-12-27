// Four independently conditioned subjects. The fallback still draws all
// four. Specialized arrangements share an established pair or trio where
// possible, so a visor follows the same face even on a vehicle or stage.
export function quartets(rules,layouts,triples) {
 const quads=[]
 const register=(roles,name,order,info)=>{
    const index=layouts.length
    const [first,second,third]=roles
    quads.push({first,second,third,index,name,setting:null})
    layouts.push({name,a:null,b:null,c:null,d:null,order,quad:info})
    return index
 }
 const defaultQuadName='four together'
 const defaultQuad=register(['beside','beside','beside'],defaultQuadName,[3,2,1,0],{kind:'group'})
 const accessories=['wearing','glasses','holding']
 for(const a of accessories)for(const b of accessories){
    register([a,'beside',b],'two companions with accessories',[1,3,0,2],{kind:'pair',a,b})
 }
 const classic=['driving','piloting','sailing','skating','surfing','scooting','sitting','playing music','working','riding','on','eating','peek','holding','inside']
 for(const action of [...classic,...rules.map(r=>r.name).filter(n=>!classic.includes(n)&&!['wearing','glasses','beside'].includes(n))]){
    const kinds=[['wearing','glasses']]
    if(classic.includes(action))kinds.push(['wearing','holding'],['glasses','holding'])
    for(const [main,added] of kinds){
       if(action===added)continue
       const layout=triples.find(d=>d.first===main && d.second===action)
       if(!layout)continue
       for(const roles of [[main,added,action],[main,action,added],[added,main,action],
                            [added,action,main],[action,main,added],[action,added,main]]){
          const a=roles.indexOf(main)+1,b=roles.indexOf(action)+1,extra=roles.indexOf(added)+1
          const bindings=[0,a,b]
          const order=layouts[layout.index].order.map(i=>bindings[i])
          order.splice(order.indexOf(a),0,extra)
          register(roles,action+' with two accessories',order,{kind:'stack',base:layout.index,added,bindings,extra})
       }
    }
 }
 return {quads,defaultQuad,defaultQuadName}
}
export function quadFit(layout,fitting){
 const {kind,a,b,base,added,bindings,extra}=layout.quad
 const frame=(box,ops=[])=>({box,ops})
 const gear=(r,name,k,owner)=>{
    const actor=r[owner]
    const ops=name==='wearing'?[['cap',owner],['brim',k]]:name==='glasses'?[['shades',owner],['lens',k]]:[['grip',owner]]
    r[k]=frame(actor.box,[...actor.ops,...ops])
 }
 if(kind==='stack'){
    const r=[]
    for(const [i,row] of fitting[base].entries()){
       if(i<bindings.length)r[bindings[i]]={...row,ops:row.ops.map(([key,k])=>[key,bindings[k]])}
    }
    gear(r,added,extra,0)
    return r
 }
 if(kind==='pair'){
    const r=[]
    for(const [i,key] of [a,b].entries()){
       const hat=key==='wearing'
       r[i*2]=frame([250+i*500,hat?617:510,hat?676:755,1])
       gear(r,key,i*2+1,i*2)
    }
    return r
 }
 return [[249,274,478],[750,274,478],[249,739,478],[750,739,478]].map(row=>frame([...row,1]))
}
