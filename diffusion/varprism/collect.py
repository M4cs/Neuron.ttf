"""Accumulate exact training sums separately by fit/calibration group and source."""
from prism import *

def collect(tier):
    TRAIN.mkdir(exist_ok=True,parents=True)
    notices(TRAIN)
    dst=TRAIN/(tier+'-stat.npz')
    assert not dst.exists(),dst
    rows,frames,tokens=batches()
    _,book,pal=loadcode()
    large=tier=='large'; area=16 if large else 1
    if large:
        tree=cKDTree(pal[book].reshape(K,12))
        tf={r['index']:r for r in read(MASTER/'train-rows.json')}
        assert len(tf)==3125 and digest(MASTER/'train-rows.json')=='749587011115deb56b8b596be99596a5551706865f525afdeee5f7b314186630'
        hi=np.load(MASTER/'context/train.npy',mmap_mode='r')
        assert hi.shape==(3125,H,W,48)and hi.dtype==np.uint8
    n=np.zeros((2,2,K),'i8');total=np.zeros((2,2,K,area,3),'i8');sq=np.zeros((2,2),'i8')
    manifest=[];exc=[];cal=[];t0=time.perf_counter()
    for i,r in enumerate(rows):
        group,f=subgroup(r); j=int(i>=3125); z=tokens[i]
        d=dict(index=r['index'],source='pd'if j else 'tf',group=group,fold=f,train=i,photo=r['sha256'],view=r['resized'])
        assert r['split']=='train'
        if large and not j:
            md=tf[r['index']]
            assert md['photo']==r['sha256'] and md['low']==r['resized']
            if md['size'][0]<384 or md['size'][1]<256:
                exc.append(dict(d,reason='source size',size=md['size']));continue
            y=hi[i].reshape(N,16,3)
            assert sha(np.ascontiguousarray(y.reshape(H,W,4,4,3).transpose(0,2,1,3,4)))==md['high']
            d.update(size=md['size'],high=md['high'],method='TF original pair')
        elif large:
            if min(r['width'],r['height'])<384:
                exc.append(dict(d,reason='orientation uncertain',size=[r['width'],r['height']]));continue
            a,b=fullcommons(r)
            if r['crop']:
                z=colorcode(tree,a)
            else:
                assert r['resized']==r['source192']
                if i%197==0:
                    q=colorcode(tree,a)
                    if not np.array_equal(q,z):
                        x=blocks(a,2).astype(np.int32);u=pal[book]
                        assert np.array_equal(((x-u[q.ravel()])**2).sum((1,2)),((x-u[z.ravel()])**2).sum((1,2)))
            y=blocks(b,4)
            d.update(size=[r['width'],r['height']],high=r['large'],view=r['source192'],crop=r['crop'],method='Commons re-encoded pair'if r['crop']else 'Commons original pair')
        else:
            a=frames[j][r['index']]
            assert sha(a)==r['resized']
            y=blocks(a,2).sum(1,keepdims=True,dtype='i8')
            d.update(method='box mean x4')
        if f:cal.append(z.copy())
        y=y.astype('i8',copy=False)
        n[f,j]+=np.bincount(z.ravel(),minlength=K)
        np.add.at(total[f,j],z.ravel(),y)
        sq[f,j]+=np.einsum('ij,ij->',y.reshape(-1,3),y.reshape(-1,3))
        manifest.append(dict(d,tokens=sha(z)))
        if not i%500:print(tier,i,len(manifest),round(time.perf_counter()-t0,1),'s',flush=True)
    assert not {d['group']for d in manifest if d['fold']} & {d['group']for d in manifest if not d['fold']}
    save(TRAIN/(tier+'-pairs.jsonl'),manifest)
    if exc:save(TRAIN/(tier+'-excluded.jsonl'),exc)
    np.save(TRAIN/(tier+'-cal.npy'),np.stack(cal))
    np.savez(dst,n=n,total=total,sq=sq)
    print('Ready',tier,len(manifest),len(cal),n.sum(2)//N,collections.Counter(d['method']for d in manifest),round(time.perf_counter()-t0,2),'s',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('tier',choices=['small','large'])
    collect(p.parse_args().tier)
