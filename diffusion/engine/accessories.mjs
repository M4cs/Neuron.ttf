// Combine a base action with extra garments. These are descriptors for
// the same placement functions as the two-operand forms. The permutations
// change which slot drives the landmark, never which actor owns the gear.
export function accessories(spec,rules,layouts,triples){
 const used=new Set(triples.map(t=>t.first+'|'+t.second))
 const append=(first,second,layout)=>{
    const key=first+'|'+second
    if(used.has(key))return
    used.add(key)
    triples.push({first,second,index:layouts.length,name:layout.name,setting:null})
    layouts.push(layout)
 }
 const wear={wearing:'headwear',glasses:'eyewear',neckwear:'neckwear',dressed:'clothes',headphones:'headphones'}
 const omit=new Set(['solo','beside','passenger','recipient','on canvas','photo subject','ingredient','thought'])
 for(const [base,r] of rules.entries()){
    if(omit.has(r.name)||!r.b)continue
    for(const [kind,title] of Object.entries(wear)){
       if(r.name===kind)continue
       // If the extra garment also has a pose, apply the larger pose
       // first and place smaller items on the resulting actor.
       if(r.name in wear&&Object.keys(wear).indexOf(kind)>Object.keys(wear).indexOf(r.name))continue
       for(const index of [1,2]){
          const support=3-index
          const order=r.firstInFront?[index,0,support]:[index,support,0]
          if(kind==='dressed')order.splice(0,3,...(r.firstInFront?[0,index,support]:[support,0,index]))
          const label=r.name+' with '+title
          const roles=index===1?[kind,r.name]:[r.name,kind]
          append(...roles,{name:label,order,attach:{base,index,kind}})
       }
    }
 }
 // The third field is a second content subject. It can occupy the
 // center of a thought bubble, the artist's canvas or a chopping board.
 const box=(x,y,z,flip=1)=>[x,y,z,flip]
 append('painting','on canvas',{name:'painting on canvas',a:box(716,458,775),b:box(337,524,968),
     c:box(239,397,386),order:[2,1,0]})
 append('photographing','photo subject',{name:'taking a portrait',a:box(249,474,675,-1),b:box(386,549,454,-1),
     c:box(770,504,673),order:[1,0,2]})
 append('dreaming of','thought',{name:'a dream within a bubble',a:box(255,625,637,-1),b:box(677,387,968),
     c:box(679,349,446),order:[2,0,1]})
 for(const base of ['cooking','preparing food'])append(base,'ingredient',{name:'preparing a dish',
     a:box(519,356,633),b:box(500,759,1095),c:box(456,652,378),order:[2,1,0]})
}

// Preserve the first character's landmarks when a three-object scene
// takes a fourth noun. Slot 1 carries a hat, a scarf, or glasses, and
// slots 2 and 3 stay bound to the action prop and the other participant.
export function layered(rules,layouts,triples,quads){
 const available=new Set(rules.map(r=>r.name))
 const used=new Set(quads.map(q=>[q.first,q.second,q.third].join('|')))
 const expand=(base,kind)=>{
    const {first:second,second:third,index}=base
    const id=[kind,second,third].join('|')
    if(used.has(id))return
    used.add(id)
    const desc=layouts[index]
    const order=desc.order.map(k=>k===0?0:k+1)
    order.splice(order.indexOf(0)+(kind==='dressed'?1:0),0,1)
    const name=base.name+' with '+({wearing:'headwear',glasses:'eyewear',neckwear:'neckwear',headphones:'headphones',dressed:'clothes'})[kind]
    quads.push({first:kind,second,third,name,index:layouts.length,setting:null})
    layouts.push({name,order,attach:{base:index,index:1,kind},layered:true})
 }
 for(const row of triples){
    if(['passenger','holding','beside'].includes(row.second)&&['driving','sailing','driving a taxi','driving a bus'].includes(row.first)&&[3].includes(layouts[row.index].order.length)&&!layouts[row.index].attach){
       for(const kind of ['wearing','glasses','neckwear','headphones','dressed']){
          const {first,second,index}=row
          const id=[first,second,kind].join('|')
          if(used.has(id))continue
          used.add(id)
          const order=layouts[index].order.slice(),name=row.name+' and a passenger in '+({wearing:'a hat',glasses:'glasses',neckwear:'a scarf',headphones:'headphones',dressed:'a coat'})[kind]
          order.splice(order.indexOf(2)+(kind==='dressed'?1:0),0,3)
          quads.push({first,second,third:kind,index:layouts.length,name,setting:null})
          layouts.push({name,order,attach:{base:index,index:3,kind,owner:2},layered:true})
       }
    }
    if(!['on canvas','photo subject','thought','ingredient','recipient'].includes(row.second))continue
    if(!['painting','photographing','dreaming of','cooking','preparing food','interviewing','reading','feeding','high five','performing a magic trick','playing tennis','jumping a fence','giving','sharing','passing','throwing'].includes(row.first))continue
    if(layouts[row.index].attach)continue
    for(const kind of ['wearing','glasses','neckwear','headphones','dressed'])if(available.has(kind)){
       expand(row,kind)
       const {first,second,index}=row
       const id=[first,second,kind].join('|')
       if(used.has(id))continue
       used.add(id)
       const order=layouts[index].order.slice()
       order.splice(order.indexOf(2)+(kind==='dressed'?1:0),0,3)
       const name=row.name+' with a dressed subject'
       quads.push({first,second,third:kind,index:layouts.length,name,setting:null})
       layouts.push({name,order,attach:{base:index,index:3,kind,owner:2},layered:true})
    }
 }
}
