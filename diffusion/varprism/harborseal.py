"""Verify Harbor scores and the private evidence bundle against the fixed source manifest."""
from harbor import *
import sys

def verify(deep):
    data,rows,q,cases=inputs()
    s=read(HEREOUT/'summary.json')
    assert s['model']==HARBOR and s['array']==BATCH and s['calibrationManifest']==CONTROL
    assert s['train']==len(data)==194 and s['queries']==len(q)==64
    for k in CRED:assert digest(PAIR/k)==digest(BASE/'harbor'/k)==digest(HEREOUT/k)
    hits=items(HEREOUT/'exact.jsonl')
    assert len(hits)==64 and s['exact']==0==s['anchors']
    if deep:idx=Exact(data,rows)
    for x,r,c in zip(q,hits,cases):
        assert r==dict(**c,match=r['match'])and not r['match']['hit'] and r['match']['offsets']==0
        if deep:assert idx.test(x)==r['match']
    if deep:del idx
    board=read(HEREOUT/'boards.json')['nearby']
    assert board['rgb']==digest(HEREOUT/'nearby.rgb') and len(board['rows'])==6
    used=set()
    for n,(name,cls,cfg,baseline)in enumerate(PROBES):
        path=HEREOUT/(name+'.jsonl')
        z=s['probes'][name];cal=read(PATCH/cfg)
        assert digest(path)==z['records'] and z['calibration']==digest(PATCH/cfg)
        assert z['review']==cal['review'] and z['threshold']==cal['threshold']
        rec=items(path);prev=items(PATCH/baseline)
        assert len(rec)==64
        if deep:m=cls(data,rows)
        for r,case,x in zip(rec,cases,q):
            assert all(r[k]==v for k,v in case.items())
            if deep:
                f=m.search(x)
                assert all(r[k]==v for k,v in f.items()),(name,r['query'])
            k=r['rich']
            assert k and not r['flag']and k['score']<cal['threshold']
            assert r['review']==(k['score']>=cal['review'])
        if deep:del m;gc.collect()
        for j,cat in enumerate(['dog','cat','all']):
            sel=[r for r in rec if cat=='all' or r['category']==cat]
            g=groupstat(sel,cal['threshold'],cal['review'])
            g['reviews']=[r['query']for r in sel if r['review']]
            g['leading']=[r['query']for r in sorted(sel,key=lambda a:-a['rich']['score'])[:3]]
            g['pairedScoreDifference']=stats([r['rich']['score']-prev[r['query']]['rich']['score']for r in sel if prev[r['query']]['rich']])
            assert z['sets'][cat]==g
            if cat!='all':
                b=board['rows'][2*n+j];r=rec[g['leading'][0]]
                assert b['match']==r['rich'] and b['category']==cat and b['seed']==r['seed']
                used.add(b['match']['fit'])
        print('verified',name,len(rec),'reviews',g['reviews'],flush=True)
    assert items(HEREOUT/'sheet-credits.jsonl')==[rows[i]for i in sorted(used)]
    sources=(HERE/'include-harbor.txt').read_text().splitlines()
    files=[p for p in HEREOUT.iterdir()if p.is_file()and p.name!='manifest.json']
    assert len(files)==12
    record=dict(model=HARBOR,calibration=CONTROL,source={k:digest(HERE/k)for k in sorted(sources)},
                files={p.name:digest(p)for p in sorted(files)})
    manifest=HEREOUT/'manifest.json'
    if manifest.exists():assert read(manifest)==record
    else:
        assert deep
        put(manifest,record)
    print('verified',manifest,digest(manifest))
if __name__=='__main__':verify('--deep'in sys.argv)
