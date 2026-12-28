"""Paired script-free free runs for image-only readers and baseline comparisons."""
from detail import *
from infer import Sampler
from overgrammar import Parse,select,PLAN,sample
from itertools import product
def panel(name,source,mode):
    d=OUT/name
    program=get(d/'programs.json')['Latent.ttf']
    h=Sampler(d,d,trace=False)
    s=OUT/(name+'96')
    l=Sampler(s,s,trace=False)
    assert program['hash']==digest(d/'Latent.ttf') and program['small']==digest(s/'Latent.ttf')
    plan=get(OUT/(source+'-source')/'plan.json')
    g=plan['grammar']
    assert g==h.meta['composition']==l.meta['composition']
    p=Parse(g)
    if mode=='balanced':
        runs=[(sample(g,i,j),(i*17+j*11)%30) for i in range(len(g['subjects'])) for j in range(len(g['settings']))]
    elif mode=='style':
        runs=list(product(h.meta['prompts'],range(30)))
    else:raise ValueError(mode)
    base=d/('panel-'+mode)
    for key in ('96','192'):(base/key).mkdir(parents=True,exist_ok=True)
    labels=[];large=[];small=[]
    start=time.time()
    for n,(prompt,seed) in enumerate(runs):
        ix,jx=select(g,*p(prompt),seed&31)
        r=plan['people'][ix];b=plan['worlds'][jx]
        assert all(r[x]==b[x] for x in ('action','light','view','cx','cy'))
        row={k:r[k] for k in ('actor','color','action','object','view','light','pose','gesture','facing','design','bodyPaint')}
        line=h.text(prompt,seed)
        row.update(id=n,prompt=prompt,setting=b['setting'],tape=seed,parsed=True,heldAction=PLAN['held'][r['actor']]==r['action'],
                   latentRow=ix,worldRow=jx,hash=sha256(line.encode()).hexdigest())
        x=h.font.shape(line,8)
        y=l.font.shape(line,8)
        z,w=list(h.sample(line))[-1]
        u,v=list(l.sample(line))[-1]
        assert np.array_equal(z,u) and np.array_equal(w,x) and np.array_equal(v,y),(n,prompt,seed)
        large.append(x.astype('u1'));small.append(y.astype('u1'));labels.append(row)
        if n%144==143:print(n+1,round(time.time()-start,2),flush=True)
    rows=''.join(json.dumps(r,sort_keys=True)+'\n' for r in labels).encode()
    for key,arrays in [('96',small),('192',large)]:
        folder=base/key
        np.stack(arrays).tofile(folder/'scenes.u8')
        (folder/'rows.jsonl').write_bytes(rows)
    put(base/'checks.json',dict(program=program['hash'],low=program['small'],rows=len(labels),
            held=sum(r['heldAction'] for r in labels),selection=digest(base/'96/rows.jsonl'),
            high=digest(base/'192/scenes.u8'),small=digest(base/'96/scenes.u8'),medianMs=float(np.median(h.font.times))))
    print(get(base/'checks.json'),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('name',nargs='?',default='overland')
    p.add_argument('--source',default='overland')
    p.add_argument('--mode',default=['balanced','style'],nargs='+')
    a=p.parse_args()
    for m in a.mode:panel(a.name,a.source,m)
