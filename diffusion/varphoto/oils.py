"""Train-only alternative token readout with a 16-bit palette.
A fixed cluster assignment from Lumen is held throughout. The color table is
refit to the mean RGB of real training examples at each subpixel, performing a
single Lloyd update. No new content, extra source frame or new latent IDs.
"""
from numerical import *
import shutil
BASE=PH/'lumen'
INK=STORE/'profile/ink'
D=BASE/'oils'
HOME=[STORE/'flowers',STORE/'pd12/ready']
FILES=['TF-FLOWERS-CREDITS.txt','COMMONS-CREDITS.txt','LICENSE-Metadata.txt']
def tiles(a):
    return a.reshape(-1,64,2,96,2,3).transpose(0,1,3,2,4,5).reshape(len(a),6144,4,3)
def tables(path):
    m=read(path/'codec.json');p=np.array(m['palette'],'u1')
    z=np.fromfile(path/'decoder.u16','<u2').reshape(-1,4)
    assert sha(z)==m['projection']
    return p[z]
def fit():
    D.mkdir(exist_ok=True)
    m=read(BASE/'proof/codec.json');config=read(BASE/'corpus.json')
    pixels=tables(BASE/'proof')
    z=np.load(BASE/'tokens.npy',mmap_mode='r')
    assert sha(z)==config['tokens'] and len(z)==config['total']==7389
    q=z.reshape(-1,6144).astype('i4')
    counts=np.bincount(q.ravel(),minlength=m['codes'])
    x=np.zeros((len(counts),12),dtype='d')
    ledger=hashlib.sha256()
    t0=time.monotonic()
    seen=0;groups={}
    for j,path in enumerate(HOME):
        records=read(path/'rows.json');rows=[r for r in records if r['split']=='train']
        source=np.load(path/'pixels.npy',mmap_mode='r')
        stream=['flower/'+str(r['index']) if not j else 'pd/'+str(r['record']) for r in rows]
        assert config['ids'][seen:seen+len(stream)]==stream
        for b in range(0,len(rows),96):
            info=rows[b:b+96]
            raw=source[[v['index'] for v in info]]
            assert all(sha(a)==r['resized'] for a,r in zip(raw,info))
            ledger.update(raw)
            weights=tiles(raw).reshape(-1,12).T.copy()
            ids=q[seen:seen+len(info)].reshape(-1).astype('i8')
            for k in range(12):x[:,k]+=np.bincount(ids,weights[k],minlength=len(counts))
            seen+=len(info)
    assert seen==len(z) and ledger.hexdigest()==config['source']
    # Fix the weight in advance. The weak regularization protects infrequent IDs.
    prior=8
    avg=((x+prior*pixels.reshape(-1,12))/(counts[:,None]+prior)).round().clip(0,255).astype('u1').reshape(-1,3)
    avg[(avg==[53,46,74]).all(1),2]=75
    palette,pins=np.unique(avg,axis=0,return_inverse=True)
    book=pins.astype('<u2').reshape(-1,4)
    assert len(palette)<65534 and np.array_equal(palette[book].reshape(-1,3),avg)
    book.tofile(D/'decoder.u16')
    m.update(edition='Neuron Oils',palette=palette.tolist(),projection=sha(book))
    put(D/'codec.json',m)
    for k in FILES:shutil.copyfile(BASE/'proof'/k,D/k)
    stats=dict(fitted=seen,K=len(counts),unused=int((counts==0).sum()),sites=int(counts.sum()),colors=len(palette),prior=prior,
        input=config['source'],token=config['tokens'],projection=sha(book),seconds=time.monotonic()-t0)
    put(D/'fit.json',stats);print(stats,flush=True)
def evaluate():
    fit=read(D/'fit.json')
    ids=np.load(INK/'ids.npy',mmap_mode='r')
    assert sha(ids)==read(INK/'encoding.json')['ids']
    ref=read(INK/'held.json');x=[np.load(p/'pixels.npy',mmap_mode='r') for p in HOME]
    scores=[];edge=[]
    books=[tables(BASE/'proof'),tables(D)]
    for j,r in enumerate(ref):
        raw=x[r['collection']][r['index']]
        assert sha(raw)==r['hash']
        v=tiles(raw[None])[0]
        lum=v@np.array([.299,.587,.114])
        choice=(lum.max(1)-lum.min(1))>=48
        a=[]
        for k in books:
            e=np.square(k[ids[j,1]].astype('f')-v)
            a.append(float(-10*np.log10(e.mean()/255**2)))
        scores.append(a)
        edge.append([float(((k[ids[j,1]][choice].astype('f')-v[choice])**2).sum()) for k in books]+[int(choice.sum())*12])
    edge=np.array(edge).sum(0);scores=np.array(scores);diff=scores[:,1]-scores[:,0]
    summary=dict(held=len(ref),mean=scores.mean(0).tolist(),wins=int((diff>0).sum()),meanGain=float(diff.mean()),
       flowers=float(diff[:527].mean()),commons=float(diff[527:].mean()),highContrastMSE=(edge[:2]/edge[2]).tolist(),method='Identical evaluation photo tokens, held decode only')
    print(summary,flush=True);put(D/'evaluation.json',dict(**summary,scores=scores.tolist()))
def make(key,target):
    src=BASE/key;dst=BASE/target;dst.mkdir(exist_ok=True)
    assert not (dst/'Latent.ttf').exists() and not (dst/'frozen.json').exists()
    for name in ['clusters.u16','direction.u16','world.u16','transition.u16','sampler.json','components.json','controls.json',*FILES]:shutil.copyfile(src/name,dst/name)
    for name in ['decoder.u16','codec.json']:shutil.copyfile(D/name,dst/name)
    p=read(src/'prior.json')
    assert sha((src/'decoder.u16').read_bytes())==p['decoder'] and not p['ring'].get('tiles')
    p['decoder']=sha((D/'decoder.u16').read_bytes());put(dst/'prior.json',p)
if __name__=='__main__':
    if len(sys.argv)>1:make(*sys.argv[1:])
    else:fit();evaluate()
