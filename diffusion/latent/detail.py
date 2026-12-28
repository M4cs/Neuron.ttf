"""Frozen 48 x 32 symbols -> 192 x 128. Fit on training IDs only.

The low-resolution encoder is never updated or supplied with a high-resolution
image. Only the loss sees the new 4 x 4 targets. The compiled generation path
uses neither encoder, training data, held-out codes nor a reference picture.
"""
from pathlib import Path
from hashlib import sha256
import json, argparse, time
import numpy as np

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / 'design/fit'
BANK = SOURCE / 'b2k2048'
MODEL = SOURCE / 'split'
OUT = ROOT / 'detail'
HR = ROOT.parent / 'detailstudy/out'
EXPECTED = {
    'ledger': 'ec6cc789c6a2775bd9d16d98d663689aee0a924132a4d87c6b2677286c7a0212',
    'codes': '97d6ccd1bc03f4512ee19e4d2de12cab3d3af4ac44ebc1c99bca6be7efd0b13e',
    'decoder': '13ac09a0d131e2c4ccaa4f8623863cdba93081c1c7da65e7f31f716742274ba8',
    'targets': 'e6510f52d2015487b538fedc4992d5a5810ff60590aadff5c9de45999fb33283',
}
K, P, C, N = 2048, 16, 16, 11520

def get(path):
    return json.loads(path.read_bytes())

def digest(path):
    with path.open('rb') as f:
        h = sha256()
        while chunk := f.read(2**20):
            h.update(chunk)
    return h.hexdigest()

def put(path, value):
    path.write_bytes((json.dumps(value, sort_keys=True, indent=2)+'\n').encode())

def data():
    for key, path in zip(EXPECTED, [SOURCE/'rows.jsonl', BANK/'codes.u16', BANK/'decoder.u8', HR/'scenes.u8']):
        assert digest(path) == EXPECTED[key], (key, path, digest(path))
    ledger = list(map(json.loads, (SOURCE/'rows.jsonl').read_bytes().splitlines()))
    large = list(map(json.loads, (HR/'rows.jsonl').read_bytes().splitlines()))
    assert len(ledger) == len(large) == N
    for i,(r,t) in enumerate(zip(ledger,large)):
        assert r['id'] == i and all(r[k]==t[k] for k in ['id','seed','actor','design','action','variant','setting','light','color'])
        if r['split']=='train':
            assert t['split']=='train'
            assert r['design'] not in {'horned','astrolabe','arctic'}
            assert (r['actor'],r['action'],r['color']) != ('fox','flying','purple')
    splits=np.array([r['split'] for r in ledger])
    assert (splits=='train').sum()==8201
    z=np.memmap(BANK/'codes.u16',mode='r',dtype='<u2',shape=(N,32,48))
    target=np.memmap(HR/'scenes.u8',mode='r',dtype='u1',shape=(N,128,192))
    return ledger,splits,z,target

def enlarged():
    small=np.fromfile(BANK/'decoder.u8',dtype='u1').reshape(K,2,2)
    return small.repeat(2,axis=1).repeat(2,axis=2).reshape(-1,P)

def tiles(x):
    return x.reshape(-1,32,4,48,4).transpose(0,1,3,2,4).reshape(-1,P)

def image(row, book):
    return book[row].reshape(-1,32,48,4,4).transpose(0,1,3,2,4).reshape(-1,128,192)

def batches(ids,batch=160):
    for i in range(0,len(ids),batch):
        yield ids[i:i+batch]

def contingency(z,target,ids):
    counts=np.zeros((K,P,C),np.int64)
    for ix in batches(ids):
        v=tiles(target[ix])
        a=z[ix].ravel().astype(np.int32)*C
        for i in range(P):
            counts[:,i,:] += np.bincount(a+v[:,i],minlength=K*C).reshape(K,C)
    assert counts.sum()==len(ids)*128*192
    return counts

def save(name,dec,method,train,extra=None):
    path=OUT/name
    path.mkdir(exist_ok=True,parents=True)
    raw=dec.astype('u1').reshape(-1,P)
    assert raw.max()<C
    raw.tofile(path/'decoder.u8')
    spec=get(BANK/'codec.json')
    assert spec['codes']==K and spec['inputRows']==EXPECTED['ledger']
    meta=dict(width=192,height=128,block=4,codes=len(raw),palette=spec['palette'],
              latentCodes=K,latentWidth=48,latentHeight=32,source=EXPECTED,
              trainRows=int(len(train)),trainIDsSHA256=sha256(np.asarray(train,dtype='<u4').tobytes()).hexdigest(),
              projection=digest(path/'decoder.u8'),distinctPatches=len(np.unique(raw,axis=0)),method=method)
    if extra:meta.update(extra)
    put(path/'codec.json',meta)
    print(name,meta['distinctPatches'],'distinct patches',meta['projection'],flush=True)

def fit():
    _,s,z,t=data()
    train=np.flatnonzero(s=='train')
    base=enlarged()
    save('nearest',base,'2x nearest enlargement of frozen 2x2 decoder',[])
    hist=contingency(z,t,train)
    # Ties prefer the original pigment. No calibration on evaluation rows.
    fallback=np.eye(C,dtype=np.int64)[base]
    modal=(2*hist+fallback).argmax(-1)
    support=hist[:,0,:].sum(-1)
    assert support.min()>=1
    save('modal',modal,'training-only categorical maximum likelihood per decoded subpixel',train,
         dict(minSupport=int(support.min()),medianSupport=float(np.median(support))))
    np.savez_compressed(OUT/'counts.npz',counts=hist.astype('<u4'))

if __name__=='__main__':
    t0=time.perf_counter()
    fit()
    print('Fit seconds',round(time.perf_counter()-t0,2))
