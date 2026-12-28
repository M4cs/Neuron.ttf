"""Paired summaries. Use whole source-specific photographer or capture groups for uncertainty."""
from fixed import *
COMPARISONS=[
    ('Lumen','Photo2'),('Lumen','contractFixed'),('Lumen','nestedFixed'),('Lumen','contractSearch'),
    ('contractSearch','Photo2'),('contractSearch','contractFixed'),('pixelLumen','pixelPhoto2'),
    ('pixelLumen','pixelNested'),('pixelLumen','Lumen'),('pixelPhoto2','Photo2')]
METRICS=['psnr','ssim','mse','mae','gradientMAE','interiorMAE','boundaryMAE','edgeF1','highPassRMSE']
def bootstrap(rows):
    rng=np.random.default_rng(172821)
    groups=np.array([r['group']for r in rows])
    sources=np.array([r['collection']for r in rows])
    mat=np.zeros((4096,len(rows)),'f4')
    for tag in np.unique(sources):
        at=np.flatnonzero(sources==tag)
        ids,inv=np.unique(groups[at],return_inverse=True)
        counts=rng.multinomial(len(ids),np.full(len(ids),1/len(ids)),size=len(mat))
        pop=counts[:,inv].astype('f4')
        mat[:,at]=pop/pop.sum(1,keepdims=True)*(len(at)/len(rows))
    return mat.astype('f8')
def summary(rows,ids,books,ci):
    n=len(rows)
    slots=[r['slot']for r in rows]
    keys=list(rows[0]['measured']['Photo2']['metrics'])
    result=dict(n=n,groups=len(set(r['group']for r in rows)),unknownOwner=sum(not r['owner']for r in rows),means={},edges={},bands={},usage={},pairs={})
    result['sourceMean']={k:float(np.mean([r['reference'][k]for r in rows]))for k in rows[0]['reference']}
    matrix={}
    for i,name in enumerate(MODELS):
        vals=np.array([[r['measured'][name]['metrics'][k]for k in keys]for r in rows])
        matrix[name]=vals
        mean=result['means'][name]=dict(zip(keys,vals.mean(0).tolist()))
        mean['pooledPSNR']=10*math.log10(255**2/mean['mse'])
        hit,found,actual=np.sum([r['measured'][name]['edge']for r in rows],axis=0)
        result['edges'][name]=dict(precision=float(hit/found),recall=float(hit/actual),f1=float(2*hit/(found+actual)))
        def sumfield(k):return np.sum([r['measured'][name]['bands'][k]for r in rows],axis=0)
        counts=sumfield('count')
        result['bands'][name]=dict(count=counts.tolist(),mse=(sumfield('sse')/(12*counts)).tolist(),flat=(sumfield('flat')/counts).tolist())
        if name in GRID:
            z=ids[slots,GRID.index(name)]
            count=np.bincount(z.ravel(),minlength=K)
            prob=count[count>0]/z.size
            words=books[name][count>0]
            colors=np.unique(words.reshape(-1,3),axis=0)
            result['usage'][name]=dict(active=len(words),colors=len(colors),entropyBits=float(-(prob*np.log2(prob)).sum()))
    ix=[keys.index(k)for k in METRICS]
    boot=bootstrap(rows)if ci else None
    for first,second in COMPARISONS:
        delta=(matrix[first]-matrix[second])[:,ix]
        intervals=np.quantile(boot@delta,[.025,.975],axis=0)if ci else None
        out={}
        for j,k in enumerate(METRICS):
            col=delta[:,j]
            info=out[k]=dict(mean=float(col.mean()),median=float(np.median(col)),wins=int(((col>0)if k in ('psnr','ssim','edgeF1')else(col<0)).sum()),ties=int((col==0).sum()))
            if ci:info['CI95']=intervals[:,j].tolist()
        result['pairs'][first+'-'+second]=out
    return result
def run():
    records=[json.loads(s)for s in (OUT/'measurements.jsonl').read_bytes().splitlines()]
    assert digest(OUT/'measurements.jsonl')==read(OUT/'samples.json')['measurements']
    ids=np.load(OUT/'ids.npy',mmap_mode='r')
    assert len(records)==1212 and sha(ids)==read(OUT/'encoding.json')['ids']
    books=tables()[2]
    report=dict(fixed=digest(OUT/'fixed.json'),data=digest(OUT/'measurements.jsonl'),bandDefinition='Luma max minus min on each 2x2 source tile, [0,4),[4,16),[16,48),[48,255]',
           confidence='95% percentile intervals over 4096 resamples of source groups, stratified by collection with original source weights. Seed 172821.',
           signs='First minus second. Positive favors first on PSNR, SSIM and edge F1. Negative favors first for all other paired metrics.',
           sources={},categories={})
    for name in ['all','flowers','commons']:
        rows=records if name=='all'else [r for r in records if r['source']==name]
        s=report['sources'][name]=summary(rows,ids,books,True)
        print(name,s['n'],s['groups'],flush=True)
        print('PSNR',{key:round(v['psnr'],4)for key,v in s['means'].items()},flush=True)
        print('SSIM',{key:round(v['ssim'],5)for key,v in s['means'].items()},flush=True)
        print('Comparison',s['pairs']['Lumen-Photo2'],flush=True)
    for name in sorted(set(r['category']for r in records)):
        report['categories'][name]=summary([r for r in records if r['category']==name],ids,books,False)
    put(OUT/'results.json',report)
if __name__=='__main__':run()
