"""Size control and extended, split-safe 192x128 training corpora.

Never overwrite the Unified baseline. All inputs here are project-original.
"""
from unibank import *
import unifield, overfield
from collections import Counter
from types import SimpleNamespace
import denoise

def seal(d,name,obj):
    if (d/name).exists():
        assert obj==get(d/name), (name,'sealed, create a new experiment')
    else:put(d/name,obj)

def historical(added=6544):
    """Deterministically extend the Unified Cast subset after removing exact duplicates."""
    source=sources()
    rng=np.random.default_rng(669301)
    ref=get(UNI/'split.json')
    assert digest(UNI/'split.json')==get(UNI/'codec.json')['inputRows']
    ref['baseline']=digest(UNI/'split.json')
    check=set()
    seen=set()
    pairs=[]
    counts={}
    for key,(rows,ids,hi,lo) in zip(ref['domainOrder'],source):
        x=arr(hi)
        stamps=[sha256(v).digest() for v in x]
        hold={stamps[i] for i,r in enumerate(rows) if r['split']!='train' or held(r)}
        check.update(hold)
        assert get(lo/'manifest.json')['hashes']['rows.jsonl']==digest(lo/'rows.jsonl')
        pairs.append((key,rows,ids,x,lowarr(lo),stamps))
        counts[key]=dict(total=len(stamps),exactDuplicates=len(rows)-len(set(stamps)),excluded=len(hold))
    views=[];small=[];tags=[]
    for key,rows,ids,x,y,stamps in pairs:
        j=ref['index'][key]
        base=set(j['train'])
        assert len(base)==1728
        target=len(base)+(added if key=='cast' else 0)
        train=[]
        for n in sorted(base)+[n for n in rng.permutation(ids).tolist() if n not in base]:
            if len(train)>=target:break
            r=rows[n]
            if held(r) or r['split']!='train':continue
            if stamps[n] in check or stamps[n] in seen:
                assert n not in base,(n,key,'duplicate in baseline')
                continue
            train.append(int(n));seen.add(stamps[n])
        assert len(train)==target and set(train).issuperset(base)
        train=sorted(train)
        j['train']=train
        selected=[rows[i] for i in train]
        art=sorted({r['actor']+'/'+r['design'] for r in selected})
        test={r['actor']+'/'+r['design'] for r in rows if r['split'] in ('test_design','test_both')}
        assert not set(art)&test
        counts[key].update(train=len(train),trainDesigns=art,heldDesigns=sorted(test),
                           robotRiding=sum(r['actor']=='robot' and r['action']=='riding' for r in selected))
        tags.extend(selected)
        views.append(x[train]);small.append(y[train])
    ref['expansion']=dict(seed=669301,counts=counts,exactTrainFrames=len(seen),extraCast=added,
                          provenance='Original Cast + Overland. Existing design families. Training-only extension, no external inputs.')
    assert not seen & check
    print('Exact unique historic frames',len(seen),'source designs',[(k,len(r['trainDesigns']),r['robotRiding']) for k,r in counts.items()],flush=True)
    return ref,tags,np.concatenate(views),np.concatenate(small)

def learn(d,ref,tags,high,small,steps=12,k=12288,device='cuda'):
    start=time.monotonic()
    d.mkdir(exist_ok=True)
    assert d!=UNI
    assert len(high)==len(small)==len(tags)
    assert max(high.max(),small.max())<=15
    seal(d,'split.json',ref)
    if (d/'codec.json').exists():
        m=get(d/'codec.json')
        assert m['inputRows']==digest(d/'split.json') and m['inputScenes']==sha256(high).hexdigest()
        return
    torch.set_num_threads(1)
    torch.backends.cuda.matmul.allow_tf32=True
    weight=importance(tags)
    np.savez_compressed(d/'importance.npz',weights=weight)
    raw=tiles(high)
    val,key=np.unique(raw.view('V16').ravel(),return_inverse=True)
    count=np.bincount(key.ravel(),weights=weight.ravel(),minlength=len(val)).astype('int64')
    del raw,weight
    print('Training',len(tags),'full scenes and',len(val),'motifs',flush=True)
    pal=get(UNI/'codec.json')['palette']
    book,idx,curve=fit(val.view('u1').reshape(-1,16),count,k,pal,device,steps,6011)
    z=idx[key.ravel()].reshape(-1,32,48).astype('<u2')
    z.tofile(d/'codes.u16')
    del key
    hist=np.zeros((k,4,16),'int64')
    for ix in batches(np.arange(len(tags)),500):
        h=chunks(small[ix],2).reshape(-1,4)
        base=z[ix].ravel().astype('int32')*16
        for i in range(4):hist[:,i]+=np.bincount(base+h[:,i],minlength=k*16).reshape(k,16)
    compact=hist.argmax(-1).astype('uint8')
    compact.tofile(d/'small.u8');book.tofile(d/'decoder.u8')
    assert hist.sum()==len(tags)*6144
    codec=dict(block=4,codes=k,codeBits=int((k-1).bit_length()),latentsPerImage=1536,palette=pal,
         projection=digest(d/'decoder.u8'),small=digest(d/'small.u8'),codesDigest=digest(d/'codes.u16'),height=128,width=192,
         inputRows=digest(d/'split.json'),inputScenes=sha256(high).hexdigest(),torch=str(torch.__version__),
         method='Unified joint visual vocabulary with contact and eye weighting. See split.json for source and design counts.',
         steps=steps,importance=digest(d/'importance.npz'),trainingImages=len(tags),seed=6011,objective=curve,trainPatches=len(val))
    put(d/'codec.json',codec)
    print('Learned decoder',codec['projection'],'seconds',round(time.monotonic()-start,2),flush=True)

def args(name):
    assert name.startswith('var') and name.isalnum()
    a=overfield.arguments().parse_args([])
    a.name=name;a.bank=name+'bank';a.samples=1450;a.experts=12480;a.mixed=1650;a.mix_samples=2000;a.boundary_pool=1000
    return a

def reverse(name):
    d=OUT/name
    a=SimpleNamespace(dir=d,updates=13500,seed=2267,steps=8,batch=4096,temperature=.48,levels=8,check=False,device='cuda')
    if not (d/'fit.json').exists():denoise.train(a)
    if not (d/'sampler.json').exists():denoise.export(a)

def fixed_controls(cf,of,ci,oi,slots,worlds):
    """Do not drift poses as the size or composition of the calibration set changes."""
    s=get(UNI/'split.json')['index']
    i,j=[np.searchsorted(f.train,s[k]['train']) for k,f in zip(['cast','overland'],[cf,of])]
    assert set(i).issubset(set(ci)) and set(j).issubset(set(oi))
    g,people,land=controls_saved(cf,of,i,j,slots,worlds)
    expected=get(OUT/'unified-source/plan.json')
    assert people==expected['people'] and land==expected['worlds'] and g==expected['grammar']
    return g,people,land

controls_saved=unifield.controls
def size_control(name='varsize10'):
    start=time.monotonic()
    a=args(name)
    torch.set_num_threads(1)
    torch.cuda.reset_peak_memory_stats()
    learn(OUT/a.bank,*historical())
    assert not (OUT/name/'freeze.json').exists()
    unifield.controls=fixed_controls
    try:unifield.run(a)
    finally:unifield.controls=controls_saved
    reverse(name)
    put(OUT/name/'cost.json',dict(totalSeconds=time.monotonic()-start,peakAllocated=torch.cuda.max_memory_allocated(),
        gpu=torch.cuda.get_device_name(),semanticControls='identical to Unified',updates=13500))
    print('Size control finished',get(OUT/name/'cost.json'),flush=True)
if __name__=='__main__':size_control()
