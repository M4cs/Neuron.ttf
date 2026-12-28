"""Controlled cross-corpus visual codebooks with no new inference assets.

Photo derivatives are evaluation-only. The optional screened Atlas mixture
and all externally derived files remain isolated from the distributable
synthetic models. This is a compression comparison, not noun recognition.
"""
from vocabfit import *
from nativefit import Quantizer,distances,gather
from pathlib import Path
from collections import Counter
from skycodec import cells
SCENE=ROOT.parent/'scenestudy'
EVAL=ROOT.parent/'photostudy/out'
TS=ROOT.parent/'atlasstudy/out'
ORIGINAL=OUT/'cross'
PRIVATE=OUT/'private-cross'
SEED=47220
def overland():
    plan=get(SCENE/'plan.json')
    assert get(SCENE/'freeze.json')['selection']=='76b6a82255333c0864ccb61d457e8afe842bffe856bb139389fad370ce9af1db'
    for sub in ('out','out2x'):
        d=SCENE/sub
        m=get(d/'manifest.json')
        assert m['palette']==get(BANK/'codec.json')['palette']
        for key,v in m['hashes'].items():assert digest(d/key)==v
    assert digest(SCENE/'out/rows.jsonl')=='950326b8314fa75917dc9e03e2f40c729a4f9dbe669b5b0f24f4d1afa2510a17'
    assert digest(SCENE/'out2x/scenes.u8')=='f293b62d88a3deb74f12e81d8a1a3e7db745eee14096666ffa8f6beaa2915f30'
    groups=list(map(json.loads,(SCENE/'out/rows.jsonl').read_bytes().splitlines()))
    for i,r in enumerate(groups):
        novel=r['design'] in plan['actors'][r['actor']]['test']
        hold=plan['held'][r['actor']]==r['action']
        split='test_both' if novel and hold else 'test_design' if novel else 'test_action' if hold else 'calibration' if r['variant']==8 else 'train'
        assert r['split']==split and r['id']==i
    assert Counter(r['split'] for r in groups)==plan['expected']
    return groups,plan
def arr(d,name='scenes'):return np.memmap(d/(name+'.u8'),'u1',mode='r').reshape(-1,128,192)
def make_inputs():
    rows,idx=check_sources()
    other,plan=overland()
    a=np.array([r['split'] for r in rows]);b=np.array([r['split'] for r in other])
    rng=np.random.default_rng(SEED)
    first=rng.permutation(idx)[:1728]
    next_=rng.permutation(np.flatnonzero(b=='train'))
    assert len(first)==len(next_)
    # The three training panels each contain exactly 1,728 original scenes.
    x=arr(BIG);y=arr(SCENE/'out2x')
    a_test=np.sort(rng.choice(np.flatnonzero(np.char.startswith(a,'test_')),1944,replace=False))
    b_test=np.flatnonzero(np.char.startswith(b,'test_'))
    assert len(a_test)==len(b_test)==1944
    assert not np.intersect1d(first,a_test).size and not np.intersect1d(next_,b_test).size
    ORIGINAL.mkdir(exist_ok=True)
    np.savez_compressed(ORIGINAL/'split.npz',cast=first,overland=next_,cast_test=a_test,overland_test=b_test)
    return dict(cast=x[first],overland=y[next_],mixed=np.concatenate([x[first[:864]],y[next_[:864]]])),dict(
        cast=(x[a_test],arr(BIG,'masks')[a_test],None,a[a_test]),
        overland=(y[b_test],arr(SCENE/'out2x','masks')[b_test],arr(SCENE/'out2x','parts')[b_test],b[b_test])),plan
def external(pal):
    assert digest(TS/'screened.u8')=='8d326ff2e5a5c2f1381789c62353aff1583b3a5ead25aa880a3a6666f6409466'
    assert digest(TS/'screened.jsonl')=='a28e1a6ffb1e00d46aea6d94ae7346a75cf13afcbeab91c0207ed356f2ea5e3f'
    tags=list(map(json.loads,(TS/'screened.jsonl').read_bytes().splitlines()))
    rgba=np.fromfile(TS/'screened.u8','u1').reshape(-1,16,16,4)
    assert len(rgba)==len(tags)==102
    for i,r in enumerate(tags):assert r['rgba']==sha256(rgba[i].tobytes()).hexdigest()
    tr=np.array([r['split']=='train' for r in tags]);assert tr.sum()==86
    visible=rgba[:,:,:,3]>0
    h=np.abs(rgba[...,:3].astype(np.int32)[...,None,:]-pal).sum(-1).argmin(-1)
    h=np.where(visible,h,0).astype('u1')
    patches=np.ascontiguousarray(h[tr].reshape(-1,4,4,4,4).transpose(0,1,3,2,4).reshape(-1,16))
    return patches,(h[~tr],visible[~tr],None,np.array(['test']*16))
def evaluate(patterns,inv,shape,masks,parts,splits,book,plan,pal,device):
    engine=Quantizer(patterns,distances(pal),device)
    tokens=engine.nearest(book)[1][inv]
    n,h,w=shape
    def image(x):
        return x.reshape(n,h//4,w//4,4,4).transpose(0,1,3,2,4).reshape(n,h,w)
    y=image(patterns[inv]);p=image(book[tokens])
    ok=p==y
    rgb=np.abs(pal[:,None]-pal[None]).mean(-1)
    mae=rgb[y,p]
    foreground=(masks==1)|(masks==2)
    def summary(ix):
        u,v=y[ix],p[ix]
        e=np.zeros(3,'int64')
        for i in (1,2):
            b,c=np.diff(u,axis=i)!=0,np.diff(v,axis=i)!=0
            e+=np.array([(b&c).sum(),b.sum(),c.sum()])
        fg=foreground[ix];px=ok[ix]
        return dict(count=len(ix),exact=float(px.mean()),rgbMAE=float(mae[ix].mean()),edgeF1=float(2*e[0]/max(1,e[1]+e[2])),
                    foreground=float(px[fg].mean()) if fg.any() else None,foregroundPixels=int(fg.sum()))
    result={'all':summary(np.arange(n))}
    for name in np.unique(splits):result[name]=summary(np.flatnonzero(splits==name))
    if parts is not None:
        result['parts']={}
        freq=np.bincount(parts.ravel(),minlength=len(plan['parts']))
        yes=np.bincount(parts[ok].ravel(),minlength=len(plan['parts']))
        for j,name in enumerate(plan['parts']):result['parts'][name]=dict(pixels=int(freq[j]),exact=float(yes[j]/max(1,freq[j])))
    return result

def run(a):
    torch.set_num_threads(1);torch.backends.cuda.matmul.allow_tf32=True
    pal=np.array(get(BANK/'codec.json')['palette'],'int32')
    train,test,plan=make_inputs()
    groups={};extern={}
    root=ORIGINAL/str(a.budget);root.mkdir(exist_ok=True)
    for k,x in train.items():
        groups[k]=(x,None)
    if a.local:
        dest=PRIVATE/str(a.budget);dest.mkdir(exist_ok=True,parents=True)
        patches,atlas=external(pal);extern['sprites']=atlas
        for weight in (1,20,200):
            groups['atlas-'+str(weight)]=(train['mixed'],(patches,np.full(len(patches),weight,'int64')))
        assert np.array_equal(get(EVAL/'palette.json'),pal)
        for kind in ('simple','edge','semantic','transfer'):
            d=EVAL/kind
            rows=list(map(json.loads,(d/'rows.jsonl').read_bytes().splitlines()))
            assert all(r['split']=='eval_only' for r in rows)
            extern['photo_'+kind]=(arr(d),arr(d,'masks'),None,np.array(['eval']*len(rows)))
    if a.local:
        put(dest/'eval-version.json',{kind:{f:digest(EVAL/kind/f) for f in ('rows.jsonl','masks.u8','scenes.u8')} for kind in ('simple','edge','semantic','transfer')})
    books={}
    for name,(x,extra) in groups.items():
        folder=root if not extra else dest
        path=folder/name
        if not path.with_suffix('.json').exists():
            raw=tiles(x)
            keys,counts=np.unique(raw.view('V16').ravel(),return_counts=True)
            if extra:
                rows,weights=extra
                keys,inverse=np.unique(np.r_[keys,rows.view('V16').ravel()],return_inverse=True)
                counts=np.bincount(inverse.ravel(),weights=np.r_[counts,weights]).astype('int64')
            book,_,curve=fit(keys.view('u1').reshape(-1,16),counts,a.budget,pal,a.device,a.steps,6011)
            book.tofile(path.with_suffix('.u8'))
            put(path.with_suffix('.json'),dict(codes=a.budget,steps=a.steps,seed=6011,curve=curve,raw=len(x),extra=int(counts.sum()-len(raw)),
                split=digest(ORIGINAL/'split.npz'),assignment=name,book=digest(path.with_suffix('.u8'))))
        meta=get(path.with_suffix('.json'))
        assert meta['book']==digest(path.with_suffix('.u8')) and meta['steps']==a.steps and meta['split']==digest(ORIGINAL/'split.npz')
        books[name]=np.fromfile(path.with_suffix('.u8'),'u1').reshape(-1,16)
    result={}
    for k,(x,m,p,s) in {**test,**extern}.items():
        n,h,w=x.shape
        v=x.reshape(n,h//4,4,w//4,4).transpose(0,1,3,2,4).reshape(-1,16)
        keys,inv=np.unique(v.view('V16').ravel(),return_inverse=True)
        result[k]={}
        for label,book in books.items():
            val=evaluate(keys.view('u1').reshape(-1,16),inv.ravel(),x.shape,m,p,s,book,plan,pal,a.device)
            result[k][label]=val
            print(k,label,'exact',round(val['all']['exact'],6),'F1',round(val['all']['edgeF1'],6),'actor+gear',val['all']['foreground'],flush=True)
        put((dest if a.local else root)/'results.json',result)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--local',action='store_true')
    p.add_argument('--budget',type=int,default=6144)
    p.add_argument('--steps',type=int,default=10)
    p.add_argument('--device',default='cuda')
    run(p.parse_args())
