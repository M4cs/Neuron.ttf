"""Train equal-size global and noun-specific visual dictionaries.

Use only rows in the pre-augmentation training partition. Assignment of
unseen sources is a separate evaluation program. The fitted matrices never
see an evaluation image, camera, contact point or color.
"""
from castdata import *
from nativefit import fit,unique
import torch
NOUNS=sorted(PLAN['actors'])
GROUP=OUT/'vocab'
def dictionaries(rows,ids):
    yield 'shared',ids
    names=np.array([r['actor'] for r in rows])
    for name in NOUNS:
        ix=ids[names[ids]==name]
        assert len(ix)==2640
        yield name,ix

def learn(path,x,ids,k,pal,seed,steps,device,budget=None,extra=None):
    if path.with_suffix('.json').exists():
        state=get(path.with_suffix('.json'))
        assert state['codes']==k and state['seed']==seed and state['steps']==steps and state['book']==digest(path.with_suffix('.u8'))
        return
    keys,v,count=unique(tiles(x[ids]))
    n=int(count.sum())
    external=0
    if extra is not None:
        raw,weight=extra
        keys,ix=np.unique(np.concatenate([keys,raw.view('V16').ravel()]),return_inverse=True)
        v=keys.view('u1').reshape(-1,16)
        count=np.bincount(ix,weights=np.r_[count,weight]).astype('int64')
        external=int(np.sum(weight))
    assert n==len(ids)*1536
    book,pred,hist=fit(v,count,k,pal,device,steps,seed)
    book.tofile(path.with_suffix('.u8'))
    result=dict(codes=k,steps=steps,seed=seed,objective=hist,scenes=len(ids),training=n,examples=external,
        ids=sha256(np.asarray(ids,dtype='<u4').tobytes()).hexdigest(),faces=len(keys),book=digest(path.with_suffix('.u8')),
        torch=str(torch.__version__),ledger=LEDGER,target=TARGET)
    put(path.with_suffix('.json'),result)
    print(path.name,len(ids),k,result['book'][:12],flush=True)
def run(a):
    torch.set_num_threads(1)
    torch.backends.cuda.matmul.allow_tf32=True
    rows,ids=check_sources()
    x=np.memmap(BIG/'scenes.u8',dtype='u1',mode='r').reshape(-1,128,192)
    pal=get(BANK/'codec.json')['palette']
    for budget in a.sizes:
        assert budget%len(NOUNS)==0
        d=GROUP/str(budget)
        d.mkdir(exist_ok=True,parents=True)
        for i,(name,subset) in enumerate(dictionaries(rows,ids)):
            k=budget if not i else budget//len(NOUNS)
            if k==12288 and a.steps==10 and a.seed==6011:
                # Preserved exact existing solution, identical objective and data.
                raw=OUT/'castbank'
                m=get(raw/'codec.json')
                assert m['trainingImages']==len(ids) and m['seed']==6011 and m['inputRows']==LEDGER
                assert m['projection']==digest(raw/'decoder.u8') and m['codes']==k
                (d/'shared.u8').write_bytes((raw/'decoder.u8').read_bytes())
                put(d/'shared.json',dict(codes=k,steps=a.steps,book=m['projection'],ledger=LEDGER,
                    target=TARGET,scenes=len(ids),ids=sha256(ids.astype('<u4').tobytes()).hexdigest(),
                    seed=a.seed,objective=m['objective'],fromFit='castbank'))
                continue
            learn(d/name,x,subset,k,pal,a.seed,a.steps,a.device)
        allcodes=np.concatenate([np.fromfile(d/(name+'.u8'),'u1').reshape(-1,16) for name in NOUNS])
        cells=np.unique(allcodes.view('V16').ravel(),return_counts=True)
        put(d/'dictionary.json',dict(total=budget,shared=get(d/'shared.json')['book'],nonoverlap=len(cells[0]),
            redundant=budget-len(cells[0]),histogram=np.bincount(cells[1]).tolist(),names=NOUNS))
        print(get(d/'dictionary.json'),flush=True)
    if a.exclusion:
        d=GROUP/'leave-one-out';d.mkdir(exist_ok=True)
        for name,ix in list(dictionaries(rows,ids))[1:]:
            learn(d/name,x,np.setdiff1d(ids,ix),a.exclusion,pal,a.seed,a.steps,a.device)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--sizes',nargs='+',type=int,default=[6144,12288])
    p.add_argument('--steps',type=int,default=10)
    p.add_argument('--seed',type=int,default=6011)
    p.add_argument('--device',default='cuda')
    p.add_argument('--exclusion',type=int,default=0)
    run(p.parse_args())
