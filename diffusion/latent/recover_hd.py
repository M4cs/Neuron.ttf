"""Reconstitute the fixed paired inputs for the out-of-sample audit."""
import sys
from detail import *
sys.path.insert(0,str(ROOT.parent/'latentablations'))
from records import records,truth_codes
def restore():
    rows,train,images,_=records()
    assert len(rows)==N
    text=''.join(json.dumps(r,sort_keys=True,separators=(',',':'))+'\n' for r in rows)
    assert sha256(text.encode()).hexdigest()==EXPECTED['ledger']
    target=SOURCE/'rows.jsonl'
    if target.exists():assert digest(target)==EXPECTED['ledger']
    else:target.write_bytes(text.encode())
    z=np.empty((N,32,48),dtype='<u2')
    with np.load(SOURCE/'pose/training.npz') as a:
        assert np.array_equal(np.flatnonzero(train),a['rows'])
        z[train]=a['z']
    z[~train]=truth_codes(rows,images,np.flatnonzero(~train),allow_cache=False)
    assert sha256(z.tobytes()).hexdigest()==EXPECTED['codes']
    target=BANK/'codes.u16'
    if target.exists():assert digest(target)==EXPECTED['codes']
    else:z.tofile(target)
    data()
    print('All 11,520 latent grids and paired 192 x 128 sources match the frozen digests.')
if __name__=='__main__':restore()
