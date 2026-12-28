"""CPU-only registration contract and explicit geometry checks."""
from learn import *
from varhandling.correction import offsets,translate
from time import perf_counter
def test():
    items,z,_,_=load()
    t=perf_counter();move=offsets(z);elapsed=perf_counter()-t
    p=translate(z,move)
    assert np.array_equal(p,translate(z))
    assert min(z.ravel())==0 and max(z.ravel())==16 and z.dtype==np.uint8
    assert not np.any(move%2) and np.max(np.abs(move))<=4
    for i,(dx,dy) in enumerate(move):
        y,x=np.where(z[i]!=16)
        u,v=np.where(p[i]!=16)
        assert np.array_equal(x+dx,v) and np.array_equal(y+dy,u)
        assert np.array_equal(z[i,y,x],p[i,u,v])
    masks=z[:32]!=16
    assert np.array_equal(offsets(masks),move[:32])
    assert np.array_equal(offsets(np.eye(17,dtype=np.float32)[z[:32]]),move[:32])
    assert np.array_equal(offsets((z[:32]*0+1)*(z[:32]!=16)+16*(z[:32]==16)),move[:32])
    empty=np.full((2,48,48),16,'u1');empty[1]=0
    assert not offsets(empty).any()
    assert not len(offsets(empty[:0]))
    for k in range(4):
        item=z[k*200:k*200+1]
        assert np.array_equal(offsets(item)[0],move[k*200])
    stats=json.loads((ROOT/'transfer.json').read_bytes())
    assert stats['inputSHA']==hashlib.sha256(z.tobytes()).hexdigest()
    valid=json.loads((ROOT/'validation.json').read_bytes())
    assert not set(valid['training'])&RESERVED and len(valid['training'])==32
    checks=dict(rows=len(items),modified=int(np.any(move,1).sum()),fieldSHA=stats['inputSHA'],
        policySHA=hashlib.sha256((ROOT/'correction.json').read_bytes()).hexdigest(),
        outputSHA=hashlib.sha256(p.tobytes()).hexdigest(),offsetSHA=hashlib.sha256(move.astype('<i4').tobytes()).hexdigest(),
        even=True,clipped=0,paletteInvariant=True,policy='hand')
    (ROOT/'verified.json').write_bytes((json.dumps(checks,sort_keys=True,indent=2)+'\n').encode())
    print('Validated',len(items),'inputs in',round(elapsed,3),'CPU seconds',checks['modified'],'moved')
if __name__=='__main__':test()

