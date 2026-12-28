"""Independent image-only probes. Only explicit train rows are optimized."""
from pathlib import Path
import hashlib, json
import numpy as np
ROOT=Path(__file__).resolve().parent
SOURCE=ROOT.parent/'caststudy'
LAT=ROOT.parent/'latent'
def read(p):return json.loads(p.read_bytes())
def rows(p):return [json.loads(s) for s in p.read_text(encoding='utf8').splitlines()]
def store(p,r):p.write_bytes((json.dumps(r,indent=2,sort_keys=True,allow_nan=False)+'\n').encode())
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
PLAN=read(SOURCE/'plan.json')
PARTS=['eye','hip','nearGrip','farGrip','nearFoot','farFoot','neck','item0','item1']
CATS=['actor','color','design','pose','action','paint']
def folder(s):
    assert s in (1,2)
    return SOURCE/('out' if s==1 else 'out2x')
def select():
    rr=rows(folder(1)/'rows.jsonl')
    fit=np.array([r['id'] for r in rr if r['split']=='train'])
    assert len(rr)==27648 and len(fit)==15840
    assert all(r['id']==i for i,r in enumerate(rr))
    assert all(r['action']!=PLAN['held'][r['actor']] and r['design'] in PLAN['actors'][r['actor']]['train'] and r['variant']!=11 for r in (rr[i] for i in fit))
    return rr,fit
def inputs(s,field='scenes'):
    return np.memmap(folder(s)/(field+'.u8'),dtype=np.uint8,mode='r',shape=(27648,64*s,96*s))
def anchors(row):
    names=PARTS[:-2]+PLAN['endpoints'][row['action']]
    return [row['anchors'][k] for k in names]
def attributes(r):
    return {**r,'paint':r['carPaint'] if r['action']=='driving' else r['keyboardPaint']}
def labels(rr,fit):
    selected=[attributes(rr[i]) for i in fit]
    vocab={k:sorted({r[k] for r in selected}) for k in CATS}
    assert [len(vocab[k]) for k in CATS]==[6,8,18,3,6,5]
    lab=np.array([[vocab[k].index(r[k]) for k in CATS] for r in selected],dtype='int64')
    coords=np.array([anchors(r) for r in selected],dtype='int64')
    return vocab,lab,coords
def training(s):
    rr,ids=select()
    vocab,tags,kp=labels(rr,ids)
    raw=inputs(s)[ids]; mask=inputs(s,'masks')[ids];mask[mask==3]=0
    return ids,vocab,[raw,mask,tags,kp]
