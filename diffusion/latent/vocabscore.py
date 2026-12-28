"""Held-source comparisons at fixed code count. The specialist arm receives
the true noun as an extra routing hint. It cannot pick a second noun's book.
Scores for free generation use a different script and label.
"""
from vocabfit import *
from nativefit import Quantizer,distances,gather
from hdmetrics import counts,summarize
from collections import defaultdict
def encode(x,ids,book,loss,device):
    keys,patterns,_=unique(tiles(x[ids]))
    engine=Quantizer(patterns,loss,device)
    nearest=engine.nearest(book)[1]
    out=np.zeros((len(x),32,48),dtype='<u2')
    gather(out,ids,x,keys,nearest)
    return out
def tables(d):
    specialists=np.concatenate([np.fromfile(d/(name+'.u8'),'u1').reshape(-1,16) for name in NOUNS])
    return np.fromfile(d/'shared.u8','u1').reshape(-1,16),specialists
def evaluate(inv,x,masks,ids,book,z,groups,rgb,store,tag):
    total=defaultdict(list)
    for ix in batches(ids,120):
        t=x[ix]
        pred=image(z[ix],book)
        # Baseline for paired win statistics is the specialist readout.
        target=pred if inv is None else image(inv[0][ix],inv[1])
        for k,v in counts(t,pred,masks[ix],rgb,target).items():total[k].append(v)
    total={k:np.concatenate(v) for k,v in total.items()}
    score={name:summarize(total,ix) for name,ix in groups.items()}
    np.savez_compressed(store/(tag+'-counts.npz'),ids=ids,**total)
    put(store/(tag+'-test.json'),score)
    c=score['all']
    print(tag,'exact',round(c['agreement'],6),'RGB MAE',round(c['rgbMAE'],5),'actor',round(c['actorAgreement'],5),
        'gear',round(c['gearAgreement'],5),'edgeF1',round(c['edge']['F1'],5),'net',round(c['meanNetPixels'],3),
        'beat/tie/loss',c['better'],c['ties'],c['worse'],flush=True)
    return score
def test(a):
    torch.set_num_threads(1)
    torch.backends.cuda.matmul.allow_tf32=True
    rows,train=check_sources()
    split=np.array([r['split'] for r in rows]);names=np.array([r['actor'] for r in rows])
    ids=np.flatnonzero(np.char.startswith(split,'test_'))
    assert len(ids)==10368 and not np.intersect1d(ids,train).size
    x=np.memmap(BIG/'scenes.u8','u1',mode='r').reshape(-1,128,192)
    masks=np.memmap(BIG/'masks.u8','u1',mode='r').reshape(x.shape)
    pal=np.array(get(BANK/'codec.json')['palette'],np.int32)
    rgb=np.abs(pal[:,None]-pal[None]).sum(-1).astype('uint16')
    groups={'all':np.arange(len(ids))}
    splitnames=sorted(set(split[ids]))
    for key in splitnames:groups[key]=np.flatnonzero(split[ids]==key)
    for name in NOUNS:
        groups[name]=np.flatnonzero(names[ids]==name)
        for key in splitnames:groups[name+'/'+key]=np.flatnonzero((names[ids]==name)&(split[ids]==key))
    loss=distances(pal)
    for b in a.budgets:
        t=time.monotonic()
        d=GROUP/str(b)
        glob,specialists=tables(d)
        assert len(glob)==len(specialists)==b
        print('Scoring',d.name,flush=True)
        specialist=np.zeros((len(x),32,48),dtype='<u2')
        for i,name in enumerate(NOUNS):
            subset=ids[names[ids]==name]
            start=i*b//6
            specialist[subset]=encode(x,subset,specialists[start:start+b//6],loss,a.device)[subset]+start
        specialist.tofile(d/'special.u16')
        specialists.tofile(d/'special.u8')
        if b==12288:
            assert digest(d/'shared.u8')==digest(OUT/'castbank/decoder.u8')
            z=np.fromfile(OUT/'castbank/codes.u16','<u2').reshape(-1,32,48)
        else:z=encode(x,np.arange(len(x)),glob,loss,a.device)
        z.tofile(d/'shared.u16')
        print('Encoded',round(time.monotonic()-t,2),flush=True)
        spec=evaluate(None,x,masks,ids,specialists,specialist,groups,rgb,d,'special')
        single=evaluate((specialist,specialists),x,masks,ids,glob,z,groups,rgb,d,'shared')
        users=[];visits=[]
        for name in NOUNS:
            ix=train[names[train]==name]
            use=(masks[ix]==1)|(masks[ix]==2)
            chosen=tiles(use).sum(1)>=8
            users.append(np.bincount(z[ix].ravel()[chosen],minlength=b))
            visits.append(np.bincount(z[ix].ravel(),minlength=b))
        freq=np.array(users)
        rate=np.array(visits)
        chosen=tiles((masks[ids]==1)|(masks[ids]==2)).sum(1)>=8
        testobs=z[ids].ravel()[chosen]
        hist=np.bincount(testobs,minlength=b)
        coverage=(freq>0).sum(0)
        result=dict(total=b,held=len(ids),selection=LEDGER,measure='actor or gear covers at least half of a cell',
            reused=int((coverage>=2).sum()),allSix=int((coverage==6).sum()),votes=int(chosen.sum()),
            reusedVotes=float(hist[coverage>=2].sum()/hist.sum()),allSixVotes=float(hist[coverage==6].sum()/hist.sum()),
            worldAndFigureVotes=float(np.sum(hist[(rate>0).all(0)])/hist.sum()),
            globalZ=digest(d/'shared.u16'),specialZ=digest(d/'special.u16'))
        put(d/'usage.json',result)
        np.savez_compressed(d/'usage.npz',samples=freq,total=rate,held=hist)
        print('Foreground+gear reuse',result['reusedVotes'],result['allSixVotes'],'time',round(time.monotonic()-t,2),flush=True)
        if a.exclusion==b:
            excl=GROUP/'leave-one-out'
            unseen=np.zeros_like(z)
            books=[]
            for i,name in enumerate(NOUNS):
                subset=ids[names[ids]==name]
                new=np.fromfile(excl/(name+'.u8'),'u1').reshape(-1,16)
                assert len(new)==b and get(excl/(name+'.json'))['scenes']==len(train)*5//6
                unseen[subset]=encode(x,subset,new,loss,a.device)[subset]+i*b
                books.append(new)
            unseen.tofile(excl/'novel.u16')
            evaluate((z,glob),x,masks,ids,np.concatenate(books),unseen,groups,rgb,excl,'novel')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('budgets',nargs='*',type=int,default=[6144,12288,1536,3072])
    p.add_argument('--device',default='cuda')
    p.add_argument('--exclusion',type=int,default=6144)
    test(p.parse_args())
