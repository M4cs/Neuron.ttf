"""Paired same-seed comparison, paired bootstrap blocks for both species jointly."""
from petscore import *

def compare(run,title,tags):
    root,cal,data,catalog=loadcal(run)
    out=root/(label(title)+'.json')
    if out.exists():raise FileExistsError(out)
    assert len(set(tags))==len(tags)and len(tags)>1
    records=[];signatures={};seeds=None
    for tag in tags:
        d=root/label(tag)
        m=read(d/'summary.json')
        assert m['records']==digest(d/'neighbors.jsonl')
        meta=read((ROOT/m['source']).parent/'input.json')
        assert m['inputs']==digest((ROOT/m['source']).parent/'input.json')
        current={k:meta[k]for k in ['labels','ids','steps','cfg']}
        if seeds is None:seeds=current
        else:assert current==seeds
        r=items(d/'neighbors.jsonl')
        assert [('cat'if i==0 else 'dog',s)for i in range(2)for s in meta['ids']]==[(a['category'],a['seed'])for a in r]
        records.append(r)
        signatures[tag]=digest(d/'summary.json')
    ns=len(seeds['ids'])
    assert len(set(seeds['ids']))==ns
    rng=np.random.default_rng(824103)
    draws=rng.integers(0,ns,(4096,ns),dtype='i4')
    def paired(values):
        n=[]
        for tag,v in zip(tags,values):
            delta=v-values[0]
            means=delta.reshape(2,ns).mean(0)[draws].mean(1)
            n.append(dict(tag=tag,mean=float(v.mean()),median=float(np.median(v)),max=float(v.max()),
                 delta=float(delta.mean()),speciesDelta=delta.reshape(2,ns).mean(1).tolist(),ci95=np.quantile(means,[.025,.975]).tolist()))
        return n
    result={}
    for subset in ['usable','other','all']:
        views=[[r if subset=='all'else r[subset]for r in group]for group in records]
        score=np.array([[r['registered']['score']for r in rs]for rs in views])
        raw=np.array([[r['rgb']['rmse']for r in rs]for rs in views])
        result[subset]=dict(similarity=paired(score),distance=paired(raw))
    report=dict(readouts=result,base=tags[0],metadata=signatures,bootstrap='4096 paired resamples of image seeds. Both categories kept together. Delta against the first checkpoint.',seeds=ns,cfg=seeds['cfg'],steps=seeds['steps'])
    put(out,report)
    print(title,result['usable']['similarity'])
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('run',type=label);p.add_argument('title',type=label);p.add_argument('tags',type=label,nargs='+')
    a=p.parse_args();compare(a.run,a.title,a.tags)
