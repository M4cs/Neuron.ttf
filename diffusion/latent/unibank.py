"""One train-only visual vocabulary and cross-resolution readout for two source families.

Pretrained teachers have seen their own historical training data. The new
student mixture excludes the semantic transfer combinations independently.
"""
from detail import *
from overcodec import source as over
from castdata import check_sources,LOW,BIG
from castdata import PLAN as CAST
from vocabtransfer import arr
from nativefit import unique, fit, gather, distances, Quantizer
from codec import chunks
import torch
UNI=OUT/'unibank'
RESERVED={('robot','playing guitar','cherry pond'),('robot','playing guitar','cherry grove'),
    ('toad','reading','mountains'),('fox','fishing','canal'),('cat','driving','city'),
    ('rabbit','riding','mountains'),('fox','playing keys','sea cliffs'),('robot','riding','pine lake'),('owl','flying','city')}
def held(row):return tuple(row[k] for k in ('actor','action','setting')) in RESERVED
def sources():
    a,b=check_sources()
    o,ix,hi,lo,_,_=over()
    return [(a,b,BIG,LOW),(o,ix,hi,lo)]
def freeze(d,inputs,n=1728):
    assert digest(ROOT.parents[1]/'research/unification-v1.json')=='c36e1ca3b65a3ae57ef8512b442eb0e5aa7ae2daa0114921d01dc531571f8c97'
    seeds=np.random.default_rng(21129)
    index={};names=['cast','overland']
    for name,(rows,ids,hi,lo) in zip(names,inputs):
        ix=np.array([k for k in ids if not held(rows[k])])
        fitrows=np.sort(seeds.choice(ix,n,replace=False))
        check=np.array([r['id'] for r in rows if r['split'].startswith('test_')])
        check=np.sort(seeds.choice(check,1944,replace=False))
        assert all(rows[k]['split']=='train' and not held(rows[k]) for k in fitrows)
        assert not np.intersect1d(check,fitrows).size
        index[name]=dict(train=fitrows.tolist(),test=check.tolist(),reserved=len(ids)-len(ix),
                      low=digest(lo/'scenes.u8'),high=digest(hi/'scenes.u8'),labels=digest(lo/'rows.jsonl'))
    m=dict(seed=21129,domainOrder=names,index=index,excluded=sorted([list(k) for k in RESERVED]),note='Reserve by actor/action/setting during student fitting, including all lights and designs. Earlier specialist teachers may have been exposed.')
    if (d/'split.json').exists():assert m==get(d/'split.json')
    else:put(d/'split.json',m)
    return [np.array(index[k]['train']) for k in names]
def lowarr(path):
    return np.memmap(path/'scenes.u8',mode='r',dtype='u1').reshape(-1,64,96)
def importance(rows):
    gy,gx=np.indices((32,48))*2+.5
    w=np.ones((len(rows),32,48),'i4')
    for i,r in enumerate(rows):
        for k,weight,radius in [('nearGrip',15,3.5),('farGrip',15,3.5),('wheelHub',12,3.5),('handlebar',12,3.5),
                               ('eye',9,5.1),('nearFoot',3,3.5),('farFoot',3,3.5),('frontAxle',2,7),('rearAxle',2,7)]:
            if k not in r['anchors']:continue
            x,y=r['anchors'][k]
            mask=(gx-x)**2+(gy-y)**2<radius**2
            w[i][mask]=np.maximum(w[i][mask],weight)
    return w
def train(a):
    d=OUT/a.name;d.mkdir(exist_ok=True)
    torch.set_num_threads(1);torch.backends.cuda.matmul.allow_tf32=True
    inp=sources()
    ids=freeze(d,inp)
    tags=[rows[i] for subset,(rows,*_) in zip(ids,inp) for i in subset]
    high=np.concatenate([arr(hi)[idx] for idx,(_,_,hi,_) in zip(ids,inp)])
    small=np.concatenate([lowarr(lo)[idx] for idx,(_,_,_,lo) in zip(ids,inp)])
    assert len(high)==len(small)==len(tags)==3456
    k=a.codes
    weight=importance(tags)
    np.savez_compressed(d/'importance.npz',weights=weight)
    raw=tiles(high)
    val,key=np.unique(raw.view('V16').ravel(),return_inverse=True)
    count=np.bincount(key.ravel(),weights=weight.ravel(),minlength=len(val)).astype('int64')
    print('Training',len(tags),'images and',len(val),'motifs',flush=True)
    pal=get(OUT/'castbank/codec.json')['palette']
    assert pal==get(OUT/'overbank/codec.json')['palette']
    book,idx,curve=fit(val.view('u1').reshape(-1,16),count,k,pal,a.device,a.steps,6011)
    z=idx[key.ravel()].reshape(-1,32,48).astype('<u2')
    z.tofile(d/'codes.u16')
    hist=np.zeros((k,4,16),'int64')
    h=chunks(small,2).reshape(-1,4)
    base=z.ravel().astype('int32')*16
    for i in range(4):hist[:,i]=np.bincount(base+h[:,i],minlength=k*16).reshape(k,16)
    compact=hist.argmax(-1).astype('uint8')
    compact.tofile(d/'small.u8');book.tofile(d/'decoder.u8')
    assert hist.sum()==len(tags)*6144
    selection=digest(d/'split.json')
    codec=dict(block=4,codes=k,codeBits=int((k-1).bit_length()),latentsPerImage=1536,palette=pal,
         projection=digest(d/'decoder.u8'),small=digest(d/'small.u8'),codesDigest=digest(d/'codes.u16'),height=128,width=192,
         inputRows=selection,inputScenes=sha256(high.tobytes()).hexdigest(),torch=str(torch.__version__),
         method='Joint Cast and Overland VQ with grip, eye and support weighting, shared by both families',
         steps=a.steps,importance=digest(d/'importance.npz'),trainingImages=len(tags),seed=6011,objective=curve,trainPatches=len(val))
    put(d/'codec.json',codec)
    print('Sealed',codec['projection'],flush=True)
    report={}
    for name,(rows,_,hi,lo) in zip(['cast','overland'],inp):
        ix=np.array(get(d/'split.json')['index'][name]['test'])
        x=arr(hi)[ix];y=lowarr(lo)[ix]
        key,patches,count=unique(tiles(x))
        z=np.zeros((len(ix),32,48),'<u2')
        assign=Quantizer(patches,distances(pal),a.device).nearest(book)[1]
        gather(z,np.arange(len(z)),x,key,assign)
        result={'rows':len(ix)}
        for w,t,b in [(192,x,book),(96,y,compact)]:
            side=w//48
            p=b[z].reshape(-1,32,48,side,side).transpose(0,1,3,2,4).reshape(t.shape)
            e=np.zeros(3,'int64')
            for j in (1,2):
                ax=np.diff(t,axis=j)!=0;bx=np.diff(p,axis=j)!=0
                e+=np.array([(ax&bx).sum(),ax.sum(),bx.sum()])
            result[str(w)]=dict(exact=float(np.mean(t==p)),edgeF1=float(2*e[0]/sum(e[1:])))
        report[name]=result
        print(name,result,flush=True)
    put(d/'quality.json',report)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--codes',type=int,default=12288)
    p.add_argument('--name',default='unibank')
    p.add_argument('--device',default='cuda')
    p.add_argument('--steps',type=int,default=12)
    train(p.parse_args())
