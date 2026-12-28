"""Replay frozen Overland phrases against the joint font. Test for forgetting.

The text, camera, actor color, action, tape and scene request are pinned.
Report pose reuse and landscape draw differences. Camera variants in the
small joint bank do not all have the same original gesture slots.
"""
from detail import *
from infer import Sampler
from overgrammar import Parse,select
from collections import Counter

def run(name):
    d=OUT/name;e=OUT/(name+'96')
    h=Sampler(d,d,trace=False);l=Sampler(e,e,trace=False)
    g=h.meta['composition'];assert g==l.meta['composition']
    p=Parse(g)
    plan=get(OUT/'unified-source/plan.json')
    reference=get(OUT/'overland-source/plan.json')
    src=OUT/'overland/panel-balanced/192/rows.jsonl'
    assert digest(src)==get(src.parent.parent/'checks.json')['selection']
    baseline=list(map(json.loads,src.read_bytes().splitlines()))
    rows=[];large=[];small=[];count=Counter()
    t=time.monotonic()
    for r in baseline:
        prompt,seed=r['prompt'],r['tape']
        i,j=select(g,*p(prompt),seed&31)
        a=plan['people'][i];b=plan['worlds'][j]
        assert all(a[k]==r[k] for k in ('actor','action','color','view','light','object','pose','facing'))
        assert all(b[k]==r[k] for k in ('setting','light','view','action'))
        line=h.text(prompt,seed)
        assert line==l.text(prompt,seed) and r['hash']==sha256(line.encode()).hexdigest()
        body=reference['people'][r['latentRow']];bg=reference['worlds'][r['worldRow']]
        sa=all(a[k]==v for k,v in body.items());sb=all(b[k]==v for k,v in bg.items())
        count['sameBody']+=sa;count['sameWorld']+=sb;count['sameBoth']+=sa and sb
        row=dict(r,latentRow=i,worldRow=j,sameActorPlan=sa,sameWorldPlan=sb)
        for k in ('design','gesture','bodyPaint'):row[k]=a[k]
        rows.append(row)
        x=h.font.shape(line,8);y=l.font.shape(line,8)
        z,x0=list(h.sample(line))[-1];w,y0=list(l.sample(line))[-1]
        assert np.array_equal(z,w) and np.array_equal(x,x0) and np.array_equal(y,y0)
        large.append(x.astype('u1'));small.append(y.astype('u1'))
        if len(rows)%144==0:print(len(rows),round(time.monotonic()-t,1),count,flush=True)
    raw=''.join(json.dumps(r,sort_keys=True)+'\n' for r in rows).encode()
    target=d/'retention'
    for key,panels in [('96',small),('192',large)]:
        folder=target/key;folder.mkdir(exist_ok=True,parents=True)
        (folder/'rows.jsonl').write_bytes(raw)
        np.stack(panels).tofile(folder/'scenes.u8')
    put(target/'checks.json',dict(program=digest(d/'Latent.ttf'),low=digest(e/'Latent.ttf'),rows=len(rows),
        held=sum(r['heldAction'] for r in rows),selection=digest(target/'96/rows.jsonl'),source=digest(src),
        high=digest(target/'192/scenes.u8'),small=digest(target/'96/scenes.u8'),controls=count,
        medianMs=float(np.median(h.font.times))))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('name',nargs='?',default='unified')
    run(p.parse_args().name)
