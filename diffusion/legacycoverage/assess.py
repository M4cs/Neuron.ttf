"""Bind the published control-level judgments to the actual, verified TTF routes."""
from actual import *
from collections import Counter,defaultdict
import csv
def run():
    grades=list(csv.DictReader((ROOT/'rubric.psv').read_text(encoding='utf8').splitlines(),delimiter='|'))
    words=rows(ROOT/'lexical.jsonl')
    assert len(grades)==len(PROMPTS)==len(words)
    tier_rows={k:rows(target(k)/'captures.jsonl') for k in TIER}
    compact=Release('xl',False)
    stats=defaultdict(Counter);evidence=[];routes=[]
    matched=0
    for i,(q,v,judge) in enumerate(zip(PROMPTS,words,grades)):
        assert q['id']==v['id']==judge['id']
        shots=[];states={}
        for k,batch in tier_rows.items():
            chunk=batch[10*i:10*i+10];states[k]=len({r['colors'] for r in chunk})
            for j,r in enumerate(chunk):
                assert r['id']==q['id'] and r['seed']==SEEDS[j] and r['matched']
                x=tier_rows['xl'][10*i+j]
                assert (r['route'],r['cast'],r['final'])==(x['route'],x['cast'],x['final'])
                assert r['route'][2:]==chunk[0]['route'][2:]
                if k=='xl':
                    raw=compact.semantic(r['route']);selected=compact.semantic(r['final'])
                    shots.append(selected['framing'])
                    if j==0:assert v['raw']==raw and v['cast']==selected
                matched+=1
        raw=v['raw']
        selected=v['cast']
        route=judge['route']
        stats[q['family']][route]+=1;stats[q['expect']+'_all'][route]+=1
        inert=[z['text'] for z in v['matched'] if not z['changes']]
        used=[z['text'] for z in v['matched']]
        ignored=[z['word'] for z in v['unmatched']]
        tracked=dict(id=q['id'],family=q['family'],prompt=q['prompt'],route=route,basis=judge['basis'],
           declared=' / '.join(sorted(set(z['text'] for z in v['declared']))),
           matched=' / '.join(used),unmatched=' / '.join(ignored),same_when_removed=' / '.join(inert),
           nouns=' / '.join(o for o in raw['objects'] if o),colors=' / '.join(c or '-' for c in raw['colors']),
           cast=' / '.join(o for o in selected['objects'] if o),layout=selected['mode'],setting=selected['scene'],
           light=selected['light'] or '',explicit_view=raw['framing'] or '',frames=' / '.join(shots))
        routes.append(tracked)
        evidence.append(dict(**q,review=judge,pre=raw,post=selected,cameras=shots,unique_final_images=states))
    assert matched==1920
    assert all(len(records)==640 for records in tier_rows.values())
    with (ROOT/'routes.csv').open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=routes[0].keys(),lineterminator='\n');w.writeheader();w.writerows(routes)
    (ROOT/'review.jsonl').write_bytes(b''.join(line(r) for r in evidence))
    results=dict(study=sha(SUITE),counts=dict(stats),runs=matched,all_model_seed_routes_agree=True,per_tier={})
    for k,records in tier_rows.items():
        src=target(k);proof=read(src/'capture.json');web=read(src/'chrome-0.json')
        assert proof['suite']==web['suite']==sha(SUITE) and proof['ttf']==web['ttf']==sha(release(k)/'Neuron.ttf')
        assert proof['labels']==sha(src/'captures.jsonl') and not web['wrong']
        results['per_tier'][k]=dict(cells=proof['cells'],exact=proof['exact'],browser_cells=web['total'],browser_wrong=web['wrong'],
          unique_camera_labels=sorted({camera for q in evidence for camera in q['cameras']}),max_distinct=max(r['unique_final_images'][k] for r in evidence),
          nounless=sum(not any(r['route'][3:10:2]) and r['route'][11]==0 and r['route'][10]==0 for r in records))
    save(ROOT/'summary.json',results)
    print(dict(stats),matched)
if __name__=='__main__':run()
