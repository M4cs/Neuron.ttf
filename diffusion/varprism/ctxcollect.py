"""Horizontal upper-byte votes, two options and one depth, frozen TRAIN partitions."""
from prism import *
CTX=OUT/'context'
FEATURES=[[0,-1,1],[0,1,0]]
OBS=[1,3,5,7]

def collect(width):
    large=width==384;b=4 if large else 2
    sub=CTX/str(width)
    sub.mkdir(exist_ok=True,parents=True)
    notices(sub)
    dst=sub/'moments.npz'
    if dst.exists():raise FileExistsError(dst)
    rows,frames,tokens=batches()
    _,book,pal=loadcode()
    labels=(book>>8).astype('i4')
    if large:
        recorded=TRAIN/'large-pairs.jsonl'
        assert digest(recorded)==read(TRAIN/'large/locked.json')['pairs']
        ids=items(recorded)
        tree=cKDTree(pal[book].reshape(K,12))
        hi=np.load(MASTER/'context/train.npy',mmap_mode='r')
    else:
        ids=items(TRAIN/'small-pairs.jsonl')
    p=b*b*3
    count=np.zeros((2,K),'i8')
    sums=np.zeros((2,K,p),'i8')
    sq=np.zeros(2,'i8')
    n=np.zeros((2,2,K*16),'i4')
    t=np.zeros((2,2,K*16,p),'u4')
    assert len(ids)==(5407 if large else 7389)
    begin=time.monotonic()
    for j,d in enumerate(ids):
        i=d['train'];r=rows[i];f=d['fold']
        assert r['split']=='train' and subgroup(r)==(d['group'],f)
        z=tokens[i]
        if large:
            if i<3125:
                y=hi[i].reshape(N,p)
                assert sha(np.ascontiguousarray(y.reshape(H,W,4,4,3).transpose(0,2,1,3,4)))==d['high']
            else:
                a,ref=fullcommons(r)
                assert sha(ref)==d['high']
                if r['crop']:z=colorcode(tree,a)
                y=blocks(ref,4).reshape(N,p)
        else:
            a=frames[int(i>=3125)][r['index']]
            assert sha(a)==r['resized']
            y=blocks(a,2).reshape(N,p)
        assert sha(z)==d['tokens']
        count[f]+=np.bincount(z.ravel(),minlength=K)
        y=y.astype('i8')
        sq[f]+=np.einsum('ij,ij->',y,y)
        np.add.at(sums[f],z.ravel(),y)
        y=y.reshape(H,W,p).astype('u4')
        z=z.astype('i4')
        for m,(_,dx,index)in enumerate(FEATURES):
            at=slice(1,None)if dx<0 else slice(0,-1)
            near=slice(0,-1)if dx<0 else slice(1,None)
            bucket=(z[:,at]*16+labels[z[:,near],index]).ravel()
            np.add.at(n[f,m],bucket,1)
            np.add.at(t[f,m],bucket,y[:,at].reshape(-1,p))
        if j%500==499:print(width,j+1,round(time.monotonic()-begin,1),'s',flush=True)
    assert int(count.max())*255<2**32 and n.max()<=count.max()
    assert n.sum()==len(ids)*H*(W-1)*2
    if large:
        with np.load(TRAIN/'large-stat.npz')as q:
            assert np.array_equal(count,q['n'].sum(1))and np.array_equal(sums,q['total'].sum(1).reshape(2,K,p))and np.array_equal(sq,q['sq'].sum(1))
    np.savez(dst,count=count,sums=sums,sq=sq,n=n.reshape(2,2,K,16),t=t.reshape(2,2,K,16,p))
    print(width,'saved',count.sum(1)//N,digest(dst),round(time.monotonic()-begin,1),'s')
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('width',type=int,choices=[192,384])
    collect(ap.parse_args().width)
