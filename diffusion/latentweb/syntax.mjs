// Text expansion and validation only. All accepted spellings enter the font as-is.
// The UI never substitutes a canonical label for a typed alias.
export function phraseIndex(parts) {
  if (!parts) return null
  const {subjects,settings,defaults}=parts
  const prefixes=new Map(), suffixes=new Map()
  const subKeys=new Map(),placeKeys=new Map()
  const add=(map,key,value)=>{
    if(map.has(key)&&map.get(key)!==value)throw Error('Ambiguous grammar entry '+key)
    map.set(key,value)
  }
  const subjectKey=(actor,action,color)=>[actor,action,color||''].join('/')
  const placeKey=(setting,light)=>[setting,light].join('/')
  for(const [i,s] of subjects.entries()){
    add(subKeys,subjectKey(s.actor,s.action,s.color),i)
    for(const form of new Set([s.phrase,...s.forms])){
      if(!Number.isInteger(defaults[form])||!settings[defaults[form]])throw Error('No default location for '+form)
      const slot={i,at:defaults[form]}
      for(const text of new Set([form,form.replace(/^a /,''),form.replace(/^a /,'the ')])){
        if(prefixes.has(text))throw Error('Ambiguous subject form '+text)
        prefixes.set(text,slot)
      }
    }
  }
  for(const [i,s]of settings.entries()){
    add(placeKeys,placeKey(s.setting,s.light),i)
    for(const phrase of new Set([s.phrase,...s.forms]))add(suffixes,phrase,i)
  }
  const result=(prefix,suffix,slot,at)=>({
    prefix,suffix,subject:subjects[slot.i],place:settings[at],key:slot.i+'/'+at,
    defaultPlace:settings[slot.at],canonical:subjects[slot.i].phrase+' '+settings[at].phrase
  })
  function parse(text){
    if(!/^[a-z]+( [a-z]+)*$/.test(text))return null
    const whole=prefixes.get(text)
    if(whole)return result(text,'',whole,whole.at)
    for(let at=text.lastIndexOf(' ');at>0;at=text.lastIndexOf(' ',at-1)){
      const prefix=text.slice(0,at),slot=prefixes.get(prefix)
      if(!slot)continue
      const suffix=text.slice(at+1),idx=suffixes.get(suffix)
      if(idx!==undefined)return result(prefix,suffix,slot,idx)
    }
    return null
  }
  function compose(values,previous){
    const s=subjects[subKeys.get(subjectKey(values.actor,values.action,values.color))]
    const p=settings[placeKeys.get(placeKey(values.setting,values.light))]
    if(!s||!p)throw Error('Unavailable subject or location')
    // Select changes keep the original unswitched half verbatim where possible.
    const head=previous?.subject===s?previous.prefix:s.phrase
    const tail=previous?.place===p&&previous.suffix?previous.suffix:p.phrase
    if(!previous?.suffix&&prefixes.get(head).at===settings.indexOf(p))return head
    return head+' '+tail
  }
  return {parse,compose,prefixes,suffixes,subjects,settings}
}

export function heldCombination(match){
  if(!match)return false
  const {actor,action,color}=match.subject
  const where=match.place.setting
  return (actor==='fox'&&action==='flying'&&color==='purple')||
         (actor==='robot'&&action==='reading'&&where==='pine lake')||
         (actor==='fox'&&action==='playing guitar'&&where==='harbor')||
         (actor==='toad'&&action==='flying'&&where==='canal')
}
