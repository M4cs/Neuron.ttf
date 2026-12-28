"""A second ranked cohort. Keep high-quality primary shapes and recover isolated peaks."""
from identify import *
from freeze import verify

def load(folder):
    return list(map(json.loads,(folder/'ranked.jsonl').read_bytes().splitlines())),np.load(folder/'alpha.npy',mmap_mode='r')

def edgeprint(X,A):
    # Tiny watermark model. Require a very thin, fine, horizontally repetitive signature
    # in an otherwise low frequency area within the top or bottom band.
    score=0.
    for arr,alpha in [(X[:15],A[:15]),(X[::-1][:15],A[::-1][:15])]:
        b=arr.astype('f4')
        lum=b.mean(2)
        residual=lum-nd.uniform_filter(lum,(3,3))
        f=np.abs(np.diff(lum,axis=1,prepend=lum[:,:1]))
        texture=nd.uniform_filter(f,(1,17),mode='nearest')
        thin=(residual>6)&(np.max(b,axis=2)>70)&(alpha<12)
        band=nd.uniform_filter(thin.astype('f4'),(2,17),mode='nearest')
        # two-pixel foreground over a very quiet surround
        side=nd.uniform_filter(f,(5,17),mode='nearest')
        side=side[5:14,8:-8]
        cover=nd.maximum_filter(alpha,(3,17))[:9,8:-8]
        quality=band[:9,8:-8]*np.minimum(1,texture[:9,8:-8]/6)/(1+side)
        score=max(score,float(np.max(quality*(cover<40))))
    return score

def scan():
    train,x=source()
    logs={}
    for loc in [dst,dst/'full']:
        rows,alpha=load(loc)
        for r in rows:
            assert r['index'] in train
            if r['problem'] or r['reject']:continue
            a=alpha[r['maskIndex']]
            i=r['index']
            image=x[i]
            score=edgeprint(image,a)
            logs[r['alphaSHA']]=score
    write(dst/'full'/'trace.json',logs)
    u=np.asarray(list(logs.values()))
    print(len(u),'edge print',np.quantile(u,[.5,.8,.9,.95,.99,1]))
    print('primary by category')
    for r in load(dst)[0]:
        s=logs[r['alphaSHA']]
        if s>.05 or r['rank']==25:print(r['category'],r['rank'],round(s,4))
if __name__=='__main__':scan()
