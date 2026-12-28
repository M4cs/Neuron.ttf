"""Post-fit diagnostics. The selector also helped curate training responses.
Its top-1 rate is an engineering signal, not an independent quality estimate.
"""
from candidates import *
from holdout import stats
def paired_resample(mat,seed=327012,reps=10000):
    # Keep the two subject prompts together for every shared Gaussian realization.
    a=np.asarray(mat,'f')
    assert a.ndim==3 and a.shape[1:]==(2,64)
    draws=np.random.default_rng(seed).integers(0,64,(reps,64))
    means=a.mean(1)
    ends=[]
    for i,ref in enumerate(means[:-1]):
        delta=means[-1]-ref
        ends.append(dict(ref=i,delta=float(delta.mean()),loHi=np.percentile(delta[draws].mean(-1),[2.5,97.5]).tolist()))
    return dict(seed=seed,draws=reps,pairedOver='Gaussian seed, within the fixed two subjects',deltas=ends)
def fresh():
    folder=STORE/'portrait/paired-fresh'
    meta=read(folder/'scores.json')
    y=[]
    for m in meta['models']:
        k=m['model']
        tag=k.split('/')[-1]+'-teacher' if k.startswith('refine/') else k.replace('/','-').removesuffix('.pt')
        d=folder/tag
        p=read(d/'input.json')
        assert p['ids']==meta['ids'] and p['labels']==['cat','dog'] and p['steps']==meta['steps'] and p['cfg']==meta['scale']
        assert m['pixel']==sha(np.load(d/'frames.npy'))
        y.append([m['data'][t]['wins'] for t in ('cat','dog')])
    q=paired_resample(y)
    print('Offline teacher wins',np.sum(y,axis=(1,2)).tolist(),q['deltas'])
    put(folder/'paired.json',dict(scoreSHA=sha((folder/'scores.json').read_bytes()),models=[m['model'] for m in meta['models']],**q))
def screen(enc,frames,k):
    feat,score=batch_embed(enc,frames)
    r=stats(score,enc.groups.index(k))
    g=project(frames)*255
    pair=np.triu_indices(len(frames),1)
    rgb=np.sqrt(((g[:,None]-g[None])**2).mean(-1))[pair]
    y=(g.reshape(len(g),-1,3)@np.array([.299,.587,.114]))
    y-=y.mean(1,keepdims=True)
    y/=np.maximum(np.linalg.norm(y,axis=1,keepdims=True),.001)
    delta=(1-(y@y.T))[pair]
    r.update(pairs=len(rgb),medianRGB=float(np.median(rgb)),near12=int((rgb<12).sum()),
             medianCenteredLumaCosineDistance=float(np.median(delta)),closeLuma=int((delta<.03).sum()))
    return r
def main(folder):
    configure();init()
    fresh()
    d=PH.parent/'comparisons'/folder
    info=read(d/'result.json')
    x=np.load(d/'native.npy',mmap_mode='r')
    assert sha(x)==info['digest'] and x.shape==(2,19,32,128,192,3)
    enc=semantics.Encoder()
    rows={}
    for i,k in enumerate(info['labels']):
        a=screen(enc,x[0,i],k)
        if k in info['changed']:b=screen(enc,x[1,i],k)
        else:
            assert np.array_equal(x[0,i],x[1,i])
            b=a
        rows[k]=[a,b]
        if k in info['changed']:print(k,[(r['nTop'],round(r['margin'],2),round(r['medianRGB'],1),round(r['medianCenteredLumaCosineDistance'],2),r['near12']) for r in rows[k]],flush=True)
    print('Labels',len(enc.groups),'top and near pairs',[(sum(v[j]['nTop'] for v in rows.values()),sum(v[j]['near12'] for v in rows.values())) for j in range(2)])
    put(d/'screening.json',dict(digest=info['digest'],screen=semantics.CHECKPOINT,labels=enc.groups,models=list(info['fonts']),
        warning='Same classifier used during curation. Treat as a descriptive diagnostic only.',rows=rows))
if __name__=='__main__':main(sys.argv[1])
