"""Isolate training rows before indexing the read-only array."""
from pathlib import Path
import os,json,hashlib,collections
for k in ('OMP','MKL','OPENBLAS','NUMEXPR'):os.environ[k+'_NUM_THREADS']='1'
os.environ['CUDA_VISIBLE_DEVICES']=''
import numpy as np
root=Path('E:/Glyphs/Neuron-Research')
src=root/'flowers'
dst=root/'blossom'
def read(f):return json.loads(f.read_bytes())
def write(f,x):f.write_bytes((json.dumps(x,indent=2,sort_keys=True)+'\n').encode())
def digest(a):return hashlib.sha256(a).hexdigest()
def source():
    assert (dst/'LICENSE.txt').read_bytes()==(src/'LICENSE.txt').read_bytes()
    allRows=read(src/'rows.json')
    train=[r for r in allRows if r['split']=='train']
    excluded={r['owner'] for r in allRows if r['split']!='train'}
    assert len(train)==3125 and not excluded.intersection({r['owner'] for r in train})
    assert len({r['index'] for r in train})==len(train)
    for r in train:assert allRows[r['index']]==r
    x=np.load(src/'pixels.npy',mmap_mode='r',allow_pickle=False)
    assert x.shape==(3652,128,192,3) and x.dtype=='u1'
    return {r['index']:r for r in train},x
if __name__=='__main__':
    train,_=source()
    m=dict(trainCounts=dict(collections.Counter(r['category'] for r in train.values())),trainRows=digest(json.dumps(train,sort_keys=True).encode()),license=digest((dst/'LICENSE.txt').read_bytes()))
    write(dst/'source.json',m)
    print(m)
