"""Learn high- and low-resolution readouts of one 48x32 latent vocabulary."""
from castdata import *
from nativefit import fit, unique, gather, distances, Quantizer
from codec import chunks
import torch

def run(a,source=None,weighting=None):
    torch.set_num_threads(1)
    torch.backends.cuda.matmul.allow_tf32=True
    if source is None:rows,ids,big,lowdir,ledger,target=(*check_sources(),BIG,LOW,LEDGER,TARGET)
    else:rows,ids,big,lowdir,ledger,target=source
    n=len(rows)
    dest=OUT/a.name
    dest.mkdir(exist_ok=True,parents=True)
    k=a.codes
    pal=get(BANK/'codec.json')['palette']
    t=np.memmap(big/'scenes.u8',mode='r',dtype='u1',shape=(n,128,192))
    low=np.memmap(lowdir/'scenes.u8',mode='r',dtype='u1',shape=(n,64,96))
    keys,patches,count=unique(tiles(t[ids]))
    if weighting is not None:count=weighting(t,ids,keys,count)
    print(len(keys),'distinct training motifs',flush=True)
    book,pred,history=fit(patches,count,k,pal,a.device,a.steps,a.seed)
    z=np.zeros((n,32,48),dtype='<u2')
    gather(z,ids,t,keys,pred)
    hist=np.zeros((k,4,16),dtype='int64')
    for batch in batches(ids):
        base=z[batch].ravel().astype('int32')*16
        v=chunks(low[batch],2).reshape(-1,4)
        for p in range(4):hist[:,p]+=np.bincount(base+v[:,p],minlength=k*16).reshape(k,16)
    compact=hist.argmax(-1).astype('uint8')
    assert hist.sum()==len(ids)*6144
    book.tofile(dest/'decoder.u8')
    compact.tofile(dest/'small.u8')
    # Seal both learned readouts before measuring reconstruction.
    seal=digest(dest/'decoder.u8'),digest(dest/'small.u8')
    print('Sealed',seal,flush=True)
    evaluate=np.setdiff1d(np.arange(n),ids)
    variants,samples,_=unique(tiles(t[evaluate]))
    index=Quantizer(samples,distances(pal),a.device)
    gather(z,evaluate,t,variants,index.nearest(book)[1])
    assert seal==(digest(dest/'decoder.u8'),digest(dest/'small.u8'))
    z.tofile(dest/'codes.u16')
    put(dest/'codec.json',dict(block=4,codes=k,codeBits=int((k-1).bit_length()),latentsPerImage=1536,
        palette=pal,projection=seal[0],small=seal[1],codesDigest=digest(dest/'codes.u16'),height=128,width=192,
        inputRows=ledger,inputScenes=target,torch=str(torch.__version__),method='native categorical VQ and independent lower-resolution readout',
        trainingImages=len(ids),seed=a.seed,objective=history,trainPatches=len(keys)))
    split=np.array([r['split'] for r in rows])
    stats={}
    for name in sorted(set(split)):
        ix=np.flatnonzero(split==name)
        res={'rows':len(ix)}
        for dim,b,x,d in [(96,2,low,compact),(192,4,t,book)]:
            match,edges,rgb=0,np.zeros(3,'int64'),0
            dist=np.abs(np.array(pal)[:,None]-np.array(pal)[None]).sum(2)
            for batch in batches(ix):
                actual=x[batch]
                p=d[z[batch]].reshape(-1,32,48,b,b).transpose(0,1,3,2,4).reshape(actual.shape)
                match+=int((p==actual).sum())
                rgb+=int(dist[p,actual].sum())
                for j in (1,2):
                    u=np.diff(p,axis=j)!=0;v=np.diff(actual,axis=j)!=0
                    edges+=np.array([(u&v).sum(),u.sum(),v.sum()])
            size=len(ix)*1536*b*b
            res[str(dim)]=dict(exact=match/size,rgbMAE=rgb/(3*size),edgeF1=float(2*edges[0]/sum(edges[1:])))
        stats[name]=res;print(name,res,flush=True)
    put(dest/'quality.json',stats)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--name',default='castbank')
    p.add_argument('--codes',type=int,default=12288)
    p.add_argument('--seed',type=int,default=6011)
    p.add_argument('--steps',type=int,default=10)
    p.add_argument('--device',default='cuda')
    run(p.parse_args())
