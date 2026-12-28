"""Diagnostic only. Derive conditional likelihood controls from held geometry; never load this in free generation."""
from core import *
from hdproject import NativeField,assign
from prepare import extract
import torch
@torch.no_grad()
def run():
    preflight()
    device='cuda' if torch.cuda.is_available() else 'cpu'
    torch.set_num_threads(1)
    if device=='cuda':
        torch.cuda.set_per_process_memory_fraction(.07)
        torch.backends.cuda.matmul.allow_tf32=False
        torch.backends.cudnn.allow_tf32=False
    spec=read(SOURCE/'coarse/layout.json')
    verify(SOURCE/'coarse/projection.npz',spec['project'])
    verify(D/'cast-model/street.npz',spec['tower'])
    tower=NativeField(D/'cast-model',device)
    verify(DATA/'calibration.jsonl','0de08ba6a1269f2f1533ced089adde6d1e5f2713817f52fbc9213aa4a0e3fb72')
    ids=np.array([json.loads(s)['id'] for s in (DATA/'calibration.jsonl').read_bytes().splitlines()])
    assert len(ids)==1440 and not np.intersect1d(ids,tower.train).size
    src=LAT.parent/'caststudy/out/rows.jsonl'
    verify(src,'29d27691c6a111415d5b742ec054e0deab91b3a01d0795da8e95c21cacda4353')
    rows=[json.loads(s) for s in src.read_bytes().splitlines()]
    meta=tower.meta
    selected=tower.net['world'].cols
    tags=np.zeros((len(ids),len(meta['columns'])),dtype='int64')
    unknown={}
    for i,t in enumerate(ids):
        assert rows[t]['split']=='calibration'
        raw=extract(rows[t])
        for j in selected:
            key=meta['columns'][j]
            canonical=meta['vocab'][key]
            value=raw[key]
            if value not in canonical:
                assert isinstance(value,(int,float))
                near=min(canonical,key=lambda a:abs(a-value))
                unknown[key]=unknown.get(key,0)+1
                value=near
            tags[i,j]=canonical.index(value)
    centers=torch.as_tensor(get(SOURCE/'coarse/projection.npz')['centers'],device=device)
    pieces=[]
    for i in range(0,len(ids),20):
        part=tags[i:i+20]
        pred=tower.predict(part,np.zeros(len(part),int),mode='world')
        v=pred.reshape(-1,16,8,24,8,16).transpose(2,3).reshape(-1,1024).sqrt()
        pieces.append(assign(v,centers)[0].cpu().numpy().reshape(-1,16,24))
    r=np.concatenate(pieces).astype('<u2')
    assert r.shape==(1440,16,24) and r.max()<R
    r.tofile(OUT/'conditional.u16')
    report=dict(control=sha(OUT/'conditional.u16'),inputs=sha(src),assignment=spec['project'],rows=len(r),
                device=device,unknown=unknown,columns=[meta['columns'][j] for j in selected],
                peakReserved=torch.cuda.max_memory_reserved() if device=='cuda' else 0)
    save(ROOT/'condition.json',report)
    print(report,flush=True)
if __name__=='__main__':run()
