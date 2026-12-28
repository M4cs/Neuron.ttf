"""Lexicon declarations vs matched GSUB tokens vs controls after composition."""
from actual import *
from collections import Counter,defaultdict
import re
ORDER={'f':'cameras','r':'relations','o':'objects','l':'lights','w':'weathers','s':'scenes','c':'colors','q':2,'p':5,'z':2,'h':100,'u':100}
def lexical_stage(m,phrase):
    buf=text_buffer(phrase+'|')
    saved=[]
    def callback(msg):
        if msg.startswith('end lookup 39 '):
            saved.extend((g.codepoint,g.cluster) for g in buf.glyph_infos)
        return True
    buf.set_message_func(callback);hb.shape(m.parser,buf)
    assert saved and saved[-1][0]==4
    return saved[:-1]
def lexicon(m):
    # Derive the group base from a known token, then check group offsets
    # against every matched word on the panel. Order follows tokenize.mjs.
    v=m.v
    found=lexical_stage(m,'toad')
    assert len(found)==1
    first=found[0][0]-int(v['words']['toad'][0][1:])-len(v['cameras'])-len(v['relations'])
    assert first==952
    skip={}
    for c,key in ORDER.items():
        size=key if isinstance(key,int) else len(v[key])
        for j in range(size):skip[first+j]=c+str(j)
        first+=size
    return skip
def label(v,key):
    source=ORDER[key[0]];i=int(key[1:])
    if isinstance(source,int):return key
    value=v[source][i]
    return value['name'] if isinstance(value,dict) else value
def explain(m,q,lookup):
    phrase=q['prompt'];v=m.v
    terms=list(re.finditer(r'[a-z0-9]+',phrase))
    observed={offset:lookup[g] for g,offset in lexical_stage(m,phrase) if g in lookup}
    symbols=[(g,offset) for g,offset in lexical_stage(m,phrase) if g!=1 and g not in lookup]
    tables={'core':v['words'],'fallback':v['fallback'],'shared':v['languages']['shared']}
    candidates=defaultdict(list)
    for i,term in enumerate(terms):
        for j in range(i,len(terms)):
            text=phrase[term.start():terms[j].end()]
            for kind,entries in tables.items():
                if text in entries:
                    key,rank=entries[text]
                    candidates[term.start()].append(dict(text=text,key=key,value=label(v,key),rank=rank,
                        kind=kind,first=i,last=j))
    chosen=[]
    for start,key in observed.items():
        matches=[r for r in candidates[start] if r['key']==key]
        assert matches,(q['id'],start,key,candidates[start])
        term=max(matches,key=lambda x:(x['last'],-list(tables).index(x['kind'])))
        chosen.append(term)
    # Probe relevance of entire recognized phrases with a controlled deletion.
    # An unchanged final header is a property of the whole input, not proof
    # the matcher never saw the word. Multi-word aliases remain indivisible.
    baseline=m.parse(index(phrase,0))
    def influence(start,stop):
        removed=' '.join(t[0] for k,t in enumerate(terms) if k<start or k>stop)
        altered=m.parse(index(removed,0))
        return [name for name,x,y in zip(['seed0','seed1','hue1','object1','hue2','object2','hue3','object3','hue4','object4','bank','setting','layout','camera'],baseline,altered) if x!=y]
    positions=set()
    for term in chosen:
        positions.update(range(term['first'],term['last']+1))
        term['changes']=influence(term['first'],term['last'])
    unmatched=[dict(word=t[0],at=i,changes=influence(i,i)) for i,t in enumerate(terms) if i not in positions]
    return dict(id=q['id'],prompt=phrase,declared=[k for candidates_at in candidates.values() for k in candidates_at],
        matched=chosen,unmatched=unmatched,special=symbols,raw=m.semantic(baseline),cast=m.semantic(m.projection(baseline)[-1]))
def run():
    m=Release('xl',False);lookup=lexicon(m)
    result=[]
    for q in PROMPTS:
        row=explain(m,q,lookup);result.append(row)
        print(q['id'],' '.join(x['text']+('-' if not x['changes'] else '') for x in row['matched']),'|',','.join(r['word'] for r in row['unmatched']),row['special'] or '')
    for tier in TIER:
        assert sha(release(tier)/'Parser.json')==sha(release('xl')/'Parser.json')
        assert sha(release(tier)/'vocab.json')==sha(release('xl')/'vocab.json')
    (ROOT/'lexical.jsonl').write_bytes(b''.join(line(v) for v in result))
if __name__=='__main__':run()
