// Build the optional composition controls and the complete, searchable phrase guide.
import {phraseIndex,readable} from './syntax.mjs'
const title=s=>s.charAt(0).toUpperCase()+s.slice(1)
export function controls(parts,esc,opening,held) {
  const grammar=phraseIndex(parts)
  if(!grammar)return {panel:'',guide:'',tabs:'',proof:'',count:0}
  const {subjects,settings}=grammar
  const unique=(rows,key)=>Array.from(new Set(rows.map(r=>r[key])))
  const values={
    actor:unique(subjects,'actor'),
    action:unique(subjects,'action'),
    color:grammar.colors(opening.subject.actor),
    setting:unique(settings,'setting'),
    light:unique(settings,'light'),
    view:unique(settings,'view')
  }
  const headings={actor:'Actor',action:'Action',color:'Color',setting:'Place',light:'Light',view:'View'}
  const actionNames={driving:'Driving',fishing:'Fishing',riding:'Riding','high side':'High side','low side':'Low side','cherry grove':'Blossoms'}
  const choose=kind=>{
    const options=values[kind].map(v=>{
      const label=v==null?'Auto':(actionNames[v]||title(v))
      const on=(kind in opening.subject?opening.subject[kind]:opening.place[kind])===v
      return '<option value="'+esc(v||'')+'"'+(on?' selected':'')+'>'+esc(label)+'</option>'
    }).join('')
    return '<label class="selector"><small>'+headings[kind]+'</small><select id="pick-'+kind+'" data-prop="'+kind+'">'+options+'</select>[icon:down]</label>'
  }
  const panel='<div id="mix" role="group" aria-label="Compose a prompt">'+Object.keys(values).map(choose).join('')+'</div>'
  const blocks=(rows,kind)=>rows.map(({phrase,forms,actor,action})=>{
    const key=kind==='subject'?'phrase':'suffix'
    const extras=forms.filter(v=>v!==phrase).map(readable)
    const text=esc(readable(phrase))
    const badge=actor&&held[actor]===action?'<span class="heldTag">Held-out pair</span>':''
    return '<section class="entry" data-kind="'+kind+'"><button class="canonical" data-'+key+'="'+text+'">'+text+badge+' [icon:arrow]</button><div class="aliases">'+
      extras.map(v=>'<button data-'+key+'="'+esc(v)+'">'+esc(v)+'</button>').join('')+'</div></section>'
  }).join('')
  const proofList=(label,rows)=>'<h3>'+label+'</h3>'+rows.map(({phrase,forms})=>'<p><b>'+esc(readable(phrase))+'</b><br>'+forms.filter(v=>v!==phrase).map(readable).map(esc).join(' · ')+'</p>').join('')
  const tabs='<div class="guideTabs" role="group" aria-label="Prompt sections"><button data-tab="scene" aria-pressed="true">Examples</button><button data-tab="subject" aria-pressed="false">Characters</button><button data-tab="setting" aria-pressed="false">Places</button></div>'
  const guide=blocks(subjects,'subject')+blocks(settings,'setting')
  const proof=proofList('Characters and actions',subjects)+proofList('Places, light and camera',settings)
  for(const actor of values.actor)for(const action of values.action)for(const color of grammar.colors(actor)){
    for(const setting of values.setting)for(const light of values.light)for(const view of values.view){
      const text=grammar.compose({actor,action,color,setting,light,view},null)
      if(!grammar.parse(text))throw Error('Unrecognized generated phrase '+text)
    }
  }
  return {panel,tabs,guide,proof,count:subjects.length*settings.length}
}
