"""Combine inspected records from disjoint collection batches without repeating inputs."""
from gather import *
import numpy as np
def join():
    folder=ROOT/'runs'
    out=folder/'field'/'aim';out.mkdir(exist_ok=True,parents=True)
    rows=[];feature=[];original=[];groups=[]
    for name in ['batch1','outdoors']:
        base=folder/name
        a=base/'aim'
        meta=read(a/'model.json')
        if not groups:cfg=meta
        assert meta==cfg
        items=load(a/'review.jsonl')
        index={i for state,i,k in load(base/'progress.jsonl') if state in ('ok','cached')}
        assert len(index)==len(items) and index=={r['record'] for r in items},name
        rows.extend(items);groups.append(dict(batch=name,accepted=len(items),manifest=sha((a/'review.jsonl').read_bytes())))
        feature.append(np.load(a/'z.npy'))
        original.append(np.load(a/'original.npy'))
    assert len(rows)==len({r['record'] for r in rows})
    put(out/'batches.json',groups)
    put(out/'model.json',cfg)
    (out/'review.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),'utf8',newline='\n')
    np.save(out/'z.npy',np.concatenate(feature))
    np.save(out/'original.npy',np.concatenate(original))
    print('Merged',groups)
if __name__=='__main__':join()
