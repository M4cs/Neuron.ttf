"""Verify a reproducible CPU bank and replay symbol-only queries from a small local archive."""
from parts import ROOT,Model,np,json
from forecast import hash_file,OUT
from pathlib import Path
import hashlib,sys,zipfile

FILES=('parts.py','example.py','selector.npz','trainonly/train.json','trainonly/idx.npy','trainonly/parts.npy')
LOCK=ROOT/'recorded.json'
DEST=ROOT/'derived'
class Symbols(dict):
    allow={'actor','design','verb','action','color','gesture','canvas'}
    def __getitem__(self,key):
        if key not in self.allow:raise KeyError('Extra input: '+key)
        return super().__getitem__(key)
    def get(self,key,default=None):
        if key not in self.allow:raise KeyError('Extra input: '+key)
        return super().get(key,default)

def bundle(lock):
    DEST.mkdir(exist_ok=True)
    path=DEST/'varparts-cpu.zip'
    with zipfile.ZipFile(path,'w') as z:
        for key in FILES:
            data=(ROOT/key).read_bytes()
            z.writestr(zipfile.ZipInfo(key,(2026,1,1,0,0,0)),data,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    with zipfile.ZipFile(path) as z:
        assert z.namelist()==list(FILES)
        for k in FILES:
            expected=lock['hashes'].get(k,hash_file(ROOT/k))
            assert hashlib.sha256(z.read(k)).hexdigest()==expected
    print('Model-only package',path.stat().st_size,'bytes.',hash_file(path))

def run():
    lock=json.loads(LOCK.read_bytes())
    for filename,h in lock['hashes'].items():
        assert hash_file(ROOT/filename)==h,filename
    if '--refit' in sys.argv:
        from parts import fit
        DEST.mkdir(exist_ok=True)
        path=DEST/'recheck.npz'
        fit(path=path)
        with np.load(path,allow_pickle=False) as actual, np.load(ROOT/'selector.npz',allow_pickle=False) as expected:
            for key in expected.files:np.testing.assert_array_equal(actual[key],expected[key])
        print('Refit identical to recorded selector.')
    if '--bundle' in sys.argv:bundle(lock)
    rows=json.loads((OUT/'inputs.json').read_bytes())
    x=np.load(OUT/'pred.npy',mmap_mode='r',allow_pickle=False)
    y=np.load(OUT/'confidence.npy',mmap_mode='r',allow_pickle=False)
    m=Model()
    assert m.b.sha==lock['sourceIdx']
    queries=range(len(rows)) if '--full' in sys.argv else range(0,len(rows),17)
    for i in queries:
        r=Symbols(rows[i])
        if i%2==0:r['verb']=r.pop('action')
        got,conf=m.predict(r)
        assert np.array_equal(x[i],got),i
        np.testing.assert_array_equal(y[i],conf)
    print(len(queries),'sealed forecasts and confidence grids replayed using six symbolic inputs.')
if __name__=='__main__':run()
