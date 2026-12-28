"""Native Solis crops against aligned TRAIN crops, after freezing the controls."""
from patchcal import *
def verified():
    cfg=read(PATCH/'calibration.json')
    assert all(digest(HERE/k)==v for k,v in cfg['scripts'].items())
    assert cfg['controls']==digest(PATCH/'controls.jsonl')
    data,rows=dataset()
    assert rows==items(PATCH/'train.jsonl')
    q,meta=native()
    exact=read(PATCH/'exact.json')
    assert exact['native']==RAW and exact['parent']==SOLISFONT and all(q0['reduced']==r['reduced']for q0,r in zip(meta,exact['rows']))
    return cfg,data,rows,q,meta
def run():
    path=PATCH/'native.json'
    if path.exists():raise FileExistsError(path)
    cfg,data,rows,q,meta=verified()
    start=time.monotonic()
    m=Retriever(data,rows)
    for a,r in zip(q,meta):
        r.update(m.search(a))
        if r['rich']:
            r.update(sameCategory=rows[r['rich']['fit']]['category']==r['category'],
                alert=r['rich']['score']>=cfg['threshold'],review=r['rich']['score']>=cfg['review'])
    save(PATCH/'native.jsonl',meta)
    sets={}
    for k in ['all',*CLASSES]:
        sub=[r for r in meta if k=='all'or r['category']==k]
        values=sets[k]=groupstat(sub,cfg['threshold'],cfg['review'])
        values['sameCategory']=sum(x.get('sameCategory',False)for x in sub)
        values['mirror']=sum(bool(x['rich']and x['rich']['flip'])for x in sub)
        values['top']=sorted([x['query']for x in sub if x['rich']],key=lambda j:-meta[j]['rich']['score'])[:8]
        values['rawRMSE']=stats([x['rich']['rmse']for x in sub if x['rich']])
        values['adjustedRMSE']=stats([x['rich']['corrected']for x in sub if x['rich']])
        print(k,values,flush=True)
    result=dict(parent=SOLISFONT,native=RAW,records=digest(PATCH/'native.jsonl'),calibration=digest(PATCH/'calibration.json'),
                threshold=cfg['threshold'],review=cfg['review'],results=sets,seconds=time.monotonic()-start)
    put(path,result)
if __name__=='__main__':run()
