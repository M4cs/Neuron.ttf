"""Learn one shared decoder from the 3456-frame base and new integrated scenes."""
from vardata import *
from varbank import learn
def combined(key,bank):
    d=OUT/bank
    if (d/'codec.json').exists():
        assert get(d/'split.json')['addition']['ledger']==digest(DATA/key/'record.json')
        return
    ref,tags,hi,lo=historical(0)
    records,actors,scenery=open_mix(key)
    addon=DATA/key
    ref['addition']=dict(name=key,ledger=digest(addon/'record.json'),plan=digest(addon/'plan.json'),
                         count=len(records),lowResolution='2x2 categorical medoid on fresh scenes')
    base={sha256(x).hexdigest() for x in hi}
    assert len(base)==3456
    more=set((addon/'ids.txt').read_text().splitlines())
    assert not more&base and len(more)==len(records)
    # Check rendered images against the original protected sets too.
    for name in ['caststudy','scenestudy']:
        x=np.memmap(ROOT.parent/name/'out2x/scenes.u8',mode='r',dtype='u1').reshape(-1,128,192)
        assert not any(sha256(v).hexdigest() in more for v in x)
    print('Historical and fresh frames are disjoint. Deduplicated count',len(base)+len(more),flush=True)
    ext=np.empty_like(actors,subok=False)
    compact=np.empty((len(records),64,96),'u1')
    for ix in batches(np.arange(len(records)),128):
        ext[ix]=np.where(actors[ix]<16,actors[ix],scenery[ix])
        compact[ix]=reduce2(ext[ix])
    assert {sha256(x).hexdigest() for x in ext}==more
    hi=np.concatenate([hi,ext]);lo=np.concatenate([lo,compact])
    del ext,compact
    tags.extend(r['subject'] for r in records)
    learn(d,ref,tags,hi,lo)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('key')
    key=p.parse_args().key
    combined(key,'var'+key+'bank')
