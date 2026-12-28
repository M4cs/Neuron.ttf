"""Reconnect a new target-scale quantizer to the frozen low-res prior.

The old field assignments, actor/world factors, boundary product, geometry,
random tapes, training IDs, and training schedule are unchanged. Only the
per-patch target vocabulary, the histograms and reverse network change.
"""
from detail import *
import shutil

def fit(name):
    folder=OUT/name
    c=get(folder/'codec.json')
    m=get(MODEL/'prior.json')
    k=c['codes'];r=m['R']
    assert c['inputRows']==EXPECTED['ledger'] and c['inputScenes']==EXPECTED['targets']
    assert digest(folder/'codes.u16')==c['codesDigest']
    s=np.array([json.loads(row)['split'] for row in (SOURCE/'rows.jsonl').read_bytes().splitlines()])
    code=np.memmap(folder/'codes.u16',dtype='<u2',mode='r',shape=(len(s),32,48))
    with np.load(SOURCE/'pose/training.npz') as a:
        ids=a['rows']
        assert np.array_equal(ids,np.flatnonzero(s=='train'))
        q=a['assignments']
        assert np.array_equal(a['groups'],np.arange(len(q)))
    # The following is the only use of high-resolution codes to fit the model.
    z=code[ids]
    count=np.bincount(q.ravel().astype('int64')*k+z.ravel(),minlength=k*r).reshape(r,k)
    order=np.argsort(-count,axis=1,kind='stable')[:,:32].copy()
    val=np.take_along_axis(count,order,axis=1)
    assert count.sum()==8201*1536
    book=np.fromfile(folder/'decoder.u8',dtype='u1').reshape(k,-1)
    lum=np.asarray(c['palette'])@np.array([24,62,14])
    y=lum[book].sum(axis=1)
    group=(y>np.median(y)).astype('u1')+1
    np.savez_compressed(folder/'training.npz',z=z,groups=np.arange(len(q)),assignments=q,classes=group,
                         support=order.astype('uint16'),counts=val,rows=ids)
    m.update(bank='.',base='.',K=k,classes=group.tolist(),retainedMass=float(val.sum()/count.sum()),
             decoder=c['projection'],training=digest(folder/'training.npz'))
    put(folder/'prior.json',m)
    keys=['actors.u16','worlds.u16','fusion.u16','factors.npz']
    for fn in keys:
        assert digest(MODEL/fn)==get(MODEL/'lock.json')[fn]
        shutil.copyfile(MODEL/fn,folder/fn)
    print(name,'training support',m['retainedMass'],'modal',float(val[:,0].sum()/count.sum()),flush=True)

def lock(name):
    folder=OUT/name
    keys=['actors.u16','worlds.u16','fusion.u16','factors.npz','prior.json','transition.u16','sampler.json']
    if 'route' in get(folder/'prior.json'):keys.append('route.u16')
    put(folder/'lock.json',{fn:digest(folder/fn) for fn in keys})

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('names',nargs='+')
    ap.add_argument('--lock',action='store_true')
    a=ap.parse_args()
    for name in a.names:
        (lock if a.lock else fit)(name)
