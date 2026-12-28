"""Export exactly training rows by named controls. No test rasters, renderer internals or pose rules go into the fit."""
import os
for k in ['MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS']: os.environ[k]='1'
from pathlib import Path
import sys,hashlib,json
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import wondercast as w

def prepare():
    dest=ROOT/'trainonly'
    dest.mkdir(exist_ok=True)
    rows=[]
    images=[]
    parts=[]
    for r in w.examples('train'):
        if r['facing']!='left':continue
        assert r['gesture'] in range(7)
        assert r['action'] not in w.ACTORS[r['actor']]['held'] and r['design'] in w.ACTORS[r['actor']]['train']
        controls={k:r[k] for k in ('actor','design','action','color','gesture','canvas')}
        for swap in ([False,True] if r['action']=='painting' else [False]):
            q=controls.copy()
            if swap:q['canvas']='landscape' if q['canvas']=='wizard' else 'wizard'
            idx,mask,anchors=w.render_train(q)
            rows.append(dict(**q,anchors=anchors,base_id=r['id'],swap=swap))
            images.append(idx);parts.append(mask)
    w.close()
    assert len(rows)==1400 and sum(q['swap'] for q in rows)==280
    arrays={'idx':np.asarray(images),'parts':np.asarray(parts)}
    for k,x in arrays.items():np.save(dest/(k+'.npy'),x,allow_pickle=False)
    source=hashlib.sha256(arrays['idx'].tobytes()).hexdigest()
    meta=dict(controls=rows,parts=w.PARTS,roles=w.ROLES.tolist(),palette=w.PALETTE.tolist(),selection=w.FREEZE['selection'],idxSHA256=source)
    (dest/'train.json').write_text(json.dumps(meta,sort_keys=True,separators=(',',':'))+'\n',encoding='utf8')
    print('Train rows',len(rows),'including matched swaps 280',source)
if __name__=='__main__':prepare()
