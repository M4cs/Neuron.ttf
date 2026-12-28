"""Exact CPU patch search with stable handling of tied neighbors."""
from fixed import *
def blocks(x):return x.reshape(64,2,96,2,3).transpose(0,2,1,3,4).reshape(N,12)
def image(q):return q.reshape(64,96,2,2,3).transpose(0,2,1,3,4).reshape(H,W,3)
class Lookup:
    def __init__(self,entries):
        raw=entries.reshape(len(entries),-1)
        unique,first=np.unique(raw,axis=0,return_index=True)
        self.tree=cKDTree(unique)
        self.ids=first
        self.raw=raw
        self.ties=0
    def __call__(self,q):
        d,idx=self.tree.query(q,k=2,workers=1)
        pred=self.ids[idx[:,0]]
        ties=np.flatnonzero(d[:,0]==d[:,1])
        self.ties+=len(ties)
        if len(ties):
            near=self.tree.query_ball_point(q[ties],d[ties,0]+1e-7,workers=1)
            pred[ties]=[self.ids[group].min()for group in near]
        return pred.astype('<u2')
    def brute(self,q):
        words=self.raw.astype('f4')
        # All terms are integers below 2**24 so float32 dot products are exact.
        norm=np.square(words).sum(1)
        return (norm-2*(q.astype('f4')@words.T)).argmin(1)
def encode():
    begin=time.monotonic()
    cfg=read(OUT/'fixed.json')
    _,held,photos=sources()
    _,pal,books,d=tables()
    assert d==cfg['dictionary']and held==read(OUT/'held.json')
    print('Inputs verified',round(time.monotonic()-begin,1),flush=True)
    look=[Lookup(books[mode])for mode in GRID]
    site=np.empty((len(held),3,N),'<u2')
    errors=np.zeros((len(held),3),'f8')
    brute=0
    for j,r in enumerate(held):
        q=blocks(photos[r['collection']][r['index']])
        for m,obj in enumerate(look):
            pred=site[j,m]=obj(q)
            if j%17==0:
                # Exactly 96 comparisons in each checked photograph.
                keep=slice((j*73)%64,None,64)
                assert np.array_equal(obj.brute(q[keep]),pred[keep]);brute+=len(pred[keep])
            errors[j,m]=np.square(obj.raw[pred].astype('i4')-q).mean()
        if j+1 in [100,300,527,800,1000,1212]:
            print('N',j+1,'elapsed',round(time.monotonic()-begin,1),'PSNR',(10*np.log10(255**2/errors[:j+1])).mean(0),flush=True)
    np.save(OUT/'ids.npy',site)
    info=dict(encoding=GRID,ids=sha(site),positions=len(held)*N,brute=brute,distinctRGBTies=[o.ties for o in look],time=time.monotonic()-begin,
             checkPSNR=(10*np.log10(255**2/errors)).mean(0).tolist(),metadata=digest(OUT/'fixed.json'))
    put(OUT/'encoding.json',info)
if __name__=='__main__':encode()
