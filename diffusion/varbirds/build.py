"""Rebuild the original, split-by-design teaching pairs locally and check hashes."""
import os
for k in ('OPENBLAS','MKL','OMP','NUMEXPR'):os.environ[k+'_NUM_THREADS']='1'
from paint import ROOT,GROUPS,PLAN,LAB,portrait,np,json,hashlib
from body import whole
from collections import Counter
OUT=ROOT/'out2x'
def sha(b):return hashlib.sha256(b).hexdigest()
def seal(p,data):
    if p.exists():
        if p.read_bytes()!=data:raise RuntimeError('Changed '+p.name)
    else:p.write_bytes(data)
def main():
    inputs=['plan.json','ink.py','water.py','land.py','body.py','paint.py','build.py']
    source={k:sha((ROOT/k).read_bytes().replace(b'\r\n',b'\n')) for k in inputs}
    records=[];columns={k:[] for k in ('heads','bodies','headParts','bodyParts')}
    for i,g in enumerate(GROUPS):
        noun=g['noun']
        for j,d in enumerate(g['layouts']):
            head,hpart,ha=portrait(noun,j)
            body,bpart,ba=whole(noun,j,LAB[noun])
            assert ha['face']==PLAN['face'] and ha['neck']==PLAN['neck']
            for z in (head,body):
                assert z.shape==(128,192) and z.dtype=='uint8' and z.max()==16
                assert all((b==16).all() for b in (z[0],z[-1],z[:,0],z[:,-1]))
            for name,z in zip(columns,(head,body,hpart,bpart)):columns[name].append(z.tobytes())
            records.append(dict(id=len(records),bird=i,noun=noun,prompt=noun,name=noun,
                legacyId=g['legacyId'],sourceId=g['sourceId'],design=d['name'],layout=j,
                source=d['source'],split=d['split'],facing='left',radius=11,face=ha['face'],neck=ha['neck'],
                anchors=ha,bodyAnchors=ba,headSHA=sha(head.tobytes()),bodySHA=sha(body.tobytes())))
    counts=Counter(q['split'] for q in records)
    assert counts=={'train':36,'test_design':12}
    assert all(len(set(columns[k]))==48 for k in ('heads','bodies'))
    payload={n+'.u8':b''.join(v) for n,v in columns.items()}
    payload['rows.jsonl']=b''.join((json.dumps(r,sort_keys=True,separators=(',',':'))+'\n').encode() for r in records)
    manifest=dict(shape=[48,128,192],source=source,split=counts,palette=PLAN['palette'],transparent=16,
                  hashes={n:sha(b) for n,b in payload.items()})
    OUT.mkdir(exist_ok=True)
    for n,b in payload.items():seal(OUT/n,b)
    seal(OUT/'manifest.json',(json.dumps(manifest,indent=2,sort_keys=True)+'\n').encode())
    print(dict(counts),manifest['hashes'])
if __name__=='__main__':main()
