"""Grid phase, local edges and trained-reader diagnostics, linked by public prompt and tape."""
from inputs import np,ROOT,OUT,EVAL,HIGH,PANEL_METHODS,sha,load,save,check,load_npz
import sys,csv
from collections import Counter

def texture(x,block):
    n,_,_=x.shape
    c=x[:,1:-1,1:-1]
    north=x[:,:-2,1:-1]
    strict=(c!=north)&(x[:,2:,1:-1]==north)&(x[:,1:-1,:-2]==north)&(x[:,1:-1,2:]==north)
    alone=np.ones_like(c,dtype=bool)
    for dy in range(3):
        for dx in range(3):
            if (dy,dx)!=(1,1):alone&=c!=x[:,dy:dy+c.shape[1],dx:dx+c.shape[2]]
    grid,inside,edge,across,within,bend,ink=np.zeros((7,n),dtype='float64')
    for a in [x,x.transpose(0,2,1)]:
        e=a[:,:,1:]!=a[:,:,:-1]
        edge+=.5*e.mean((1,2))
        g=np.arange(1,a.shape[2])%block==0
        grid+=.5*e[:,:,g].mean((1,2))
        inside+=.5*e[:,:,~g].mean((1,2))
        vertical=np.arange(1,a.shape[1])%block==0
        up=e[:,:-1]
        down=e[:,1:]
        nearby=down.copy()
        nearby[:,:,1:]|=down[:,:,:-1]
        nearby[:,:,:-1]|=down[:,:,1:]
        def fraction(active,next_):
            return .5*(active&next_).sum((1,2))/np.maximum(1,active.sum((1,2)))
        across+=fraction(up[:,vertical],down[:,vertical])
        within+=fraction(up[:,~vertical],down[:,~vertical])
        bend+=fraction(up[:,vertical],nearby[:,vertical])
        same=(a[:,:-1,1:]==a[:,1:,1:])&(a[:,:-1,:-1]==a[:,1:,:-1])
        ink+=fraction(up[:,vertical],same[:,vertical])
    return dict(strict=strict.sum((1,2)),singleton8=alone.sum((1,2)),edgeRate=edge,gridEdges=grid,insideEdges=inside,
         gridExcess=grid-inside,continuity=across,insideContinuity=within,continuityDeficit=within-across,
         diagonalContinuity=bend,sameInkContinuity=ink)

def paired(a,b):
    delta=a.astype('float64')-b.astype('float64')
    z=delta.reshape(-1,32)
    z=z[np.isfinite(z).any(1)]
    if len(z)<1:return {}
    rows=np.nanmean(z,axis=1)
    boot=np.random.default_rng(9248).choice(rows,(5000,len(rows)),replace=True).mean(1)
    return dict(delta=float(rows.mean()),lo=float(np.percentile(boot,2.5)),hi=float(np.percentile(boot,97.5)),
         prompts=len(rows),positive=int((delta>0).sum()),negative=int((delta<0).sum()))

def metrics(s,names):
    rec=load(OUT/'records.json')
    assert len(rec)==384 and all((r['case'],r['seed'])==divmod(i,32) for i,r in enumerate(rec))
    lock=load(ROOT/'exports.json')
    check(OUT/'records.json',load(ROOT/'panel.json')['records'])
    results={}
    ix={'all':np.arange(384),'held':np.arange(192),'seen':np.arange(192,384)}
    for i in range(12):ix[f'case{i}']=np.arange(32*i,32*i+32)
    for k in ('driving','playing keys'):
        ix[k]=np.where(np.array([r['action']==k for r in rec]))[0]
    for name in names:
        path=OUT/f'{name}-{s}.u8'
        check(path,lock[name][str(s)])
        pix=np.fromfile(path,'uint8').reshape(384,64*s,96*s)
        path=OUT/f'{name}.u16'
        check(path,lock[name]['latent'])
        codes=np.fromfile(path,'<u2').reshape(384,32,48)
        if name=='cast':base=pix;z0=codes
        row=texture(pix,2*s)
        row.update(load_npz(OUT/f'{name}-{s}-probe.npz'))
        row.update(pixelChange=(pix!=base).mean((1,2)),tokenChange=(codes!=z0).mean((1,2)))
        results[name]=row
        print(s,name,'gridExcess, continuity, deficit, diagonal, sameInk, strict, single, pixel, contact, combo',
             [round(float(v.mean()),5) for k in ['gridExcess','continuity','continuityDeficit','diagonalContinuity',
                'sameInkContinuity','strict','singleton8','pixelChange','contact_majority','actor_action_pose'] for v in [row[k]]])
    summary={'models':{},'paired':{}}
    for name,row in results.items():
        summary['models'][name]={key:{k:float(np.nanmean(v[ids])) for k,v in row.items() if np.isfinite(v[ids]).any()} for key,ids in ix.items()}
        for base in ('cast','bit9','posterior-edge9'):
            if base=='posterior-edge9' and not name.startswith('review'):continue
            if name in ('cast',base):continue
            summary['paired'][name+'-'+base]={k:paired(v,results[base][k]) for k,v in row.items()}
    np.savez_compressed(ROOT/f'measures-{s}.npz',**{name+'__'+k:v for name,row in results.items() for k,v in row.items()})
    save(ROOT/f'results-{s}.json',summary)
    return summary
if __name__=='__main__':
    for s in [1,2]:metrics(s,sys.argv[1:] or PANEL_METHODS)
