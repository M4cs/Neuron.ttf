"""Evaluate a checkpoint only from its pixels. Use authored masks and
landmarks for reference metrics after prediction, never for generation."""
from train import Probe,device,t,sys,time
from data import *
from fault import Contact
def position_stats(seg,kp,s):
    # Evaluate all predicted landmark sites. The action-specific choice of
    # sites is made during scoring after all predictions are finished.
    idx=np.arange(len(kp))
    coverage=[]
    for k in range(len(PARTS)):
        x,y=kp[:,k].astype(int).T
        z=np.zeros((len(kp),3),dtype=np.float32)
        for a in range(s):
            for b in range(s):
                c=seg[idx,y*s+a,x*s+b]
                z[idx,c]+=1
        coverage.append(z/(s*s))
    result=np.stack(coverage,axis=1)
    gaps=[]
    for k in [2,3,7]:
        x,y=kp[:,k].astype(int).T
        r=7*s
        delta=np.arange(-r,r+s)
        row=(s*y[:,None,None]+delta[None,:,None]).clip(0,64*s-1)
        col=(s*x[:,None,None]+delta[None,None,:]).clip(0,96*s-1)
        item=seg[idx[:,None,None],row,col]==2
        dx=np.abs(delta-(s-1)/2)/s
        distance=np.maximum(dx[None,:],dx[:,None])
        gaps.append(np.where(item,distance[None],8).min((1,2)))
    return result,np.stack(gaps,axis=1)
def singleton(seg,pix,kp,s):
    ix=np.arange(len(pix))
    x,y=kp[:,0].astype(int).T
    delta=np.arange(-7*s-1,8*s+1)
    row=(y[:,None,None]*s+delta[None,:,None]).clip(0,64*s-1)
    col=(x[:,None,None]*s+delta[None,None,:]).clip(0,96*s-1)
    key=ix[:,None,None],row,col
    a=pix[key];z=a[:,1:-1,1:-1];n=z.shape[1]
    eq=np.zeros(z.shape,bool)
    for u in range(3):
        for v in range(3):
            if (u,v)!=(1,1):eq|=z==a[:,u:u+n,v:v+n]
    member=seg[key][:,1:-1,1:-1]==1
    return np.sum((~eq)&member,axis=(1,2))/np.maximum(1,member.sum((1,2)))
def load_model(cls,s,seed,dev):
    name='probe' if cls==Probe else 'fault'
    log='run' if cls==Probe else 'fault'
    model=cls(s)
    pt=ROOT/f'{name}-{s}-{seed}.pt'
    config=read(ROOT/f'{log}-{s}-{seed}.json')
    assert digest(pt)==config['checkpoint']
    model.load_state_dict(t.load(pt,weights_only=True,map_location='cpu'))
    return model.to(device=dev,memory_format=t.channels_last).eval()
def run(s,seed,mode='reference'):
    dev=device(seed)
    if dev=='cuda':t.cuda.set_per_process_memory_fraction(.042)
    protocol=read(ROOT/'protocol.json')
    spec=read(ROOT/f'run-{s}-{seed}.json')
    source=read(folder(s)/'manifest.json')['hashes']
    assert spec['source']==source==protocol['native' if s==1 else 'high']
    geometry=load_model(Probe,s,seed,dev)
    fault=load_model(Contact,s,seed,dev)
    refs,fit=select()
    assert hashlib.sha256(fit.astype('<u4').tobytes()).hexdigest()==spec['train_id_sha256']
    if mode in ('reference','codec'):
        ids=np.array([r['id'] for r in refs if r['split']!='train'])
        assert len(ids)==11808 and not np.intersect1d(ids,fit).size
        pixels=inputs(s); masks=inputs(s,'masks')
        if mode=='codec':
            # Reconstruction calibration only. Target code IDs are never
            # made available to either font or used to optimize the reader.
            bank=LAT/'detail/castbank'
            codec=read(bank/'codec.json')
            assert codec['trainingImages']==len(fit)
            assert digest(bank/'codes.u16')==codec['codesDigest']
            decoder=bank/('decoder.u8' if s==2 else 'small.u8')
            assert digest(decoder)==codec['projection' if s==2 else 'small']
            codes=np.memmap(bank/'codes.u16',mode='r',dtype='<u2',shape=(27648,32,48))
            book=np.fromfile(decoder,dtype='uint8').reshape(codec['codes'],2*s,2*s)
    elif mode in ('replay','replayed'):
        summary=read(ROOT/'replay-summary.json')
        info=summary['scales'][str(s)]
        p=ROOT/f'{mode}-{s}.u8'
        assert digest(p)==info[mode]
        assert digest(ROOT/f'roles-{s}.u8')==info['roles']
        pixels=np.memmap(p,dtype='uint8',mode='r',shape=(384,64*s,96*s))
        masks=np.memmap(ROOT/f'roles-{s}.u8',dtype='uint8',mode='r',shape=pixels.shape)
        ids=np.arange(len(pixels))
    else:
        assert mode=='shaped'
        info=read(ROOT/'shaped.json')
        p=ROOT/f'shaped-{s}.u8'
        assert digest(p)==info['scales'][str(s)]['sha256']
        pixels=np.memmap(p,dtype='uint8',mode='r',shape=tuple(info['scales'][str(s)]['shape']))
        ids=np.arange(len(pixels))
    results={}
    def save(k,v):results.setdefault(k,[]).append(v)
    t0=time.perf_counter()
    with t.inference_mode():
        for z in range(0,len(ids),32):
            ix=ids[z:z+32]
            if mode=='codec':
                pix=book[codes[ix]].transpose(0,1,3,2,4).reshape(-1,64*s,96*s)
            else:pix=pixels[ix]
            batch=t.from_numpy(pix).to(dev)
            seg,points,conf,probs=[x.cpu().numpy() for x in geometry.predict(batch)]
            issues=fault(batch).softmax(-1).cpu().numpy()
            coverage,gaps=position_stats(seg,points,s)
            for name,v in [('kp',points),('confidence',conf),('prob',probs),('fault',issues),
                           ('coverage',coverage),('gaps',gaps),('singleton',singleton(seg,pix,points,s))]:
                save(name,v)
            if mode in ('reference','codec','replay','replayed'):
                target=masks[ix]
                for tag,name in [(1,'actor'),(2,'gear')]:
                    a=seg==tag;b=target==tag
                    save(name+'_intersection',(a&b).sum(axis=(1,2)))
                    save(name+'_union',(a|b).sum(axis=(1,2)))
            else:
                save('seg',seg)
    dest=ROOT/f'{mode}-{s}-{seed}.npz'
    np.savez_compressed(dest,ids=ids,**{k:np.concatenate(v) for k,v in results.items()})
    print(mode,s,seed,len(ids),digest(dest),round(time.perf_counter()-t0,1),
          t.cuda.max_memory_reserved() if dev=='cuda' else 0,flush=True)
if __name__=='__main__':
    run(int(sys.argv[1]),int(sys.argv[2]),*(sys.argv[3:]))
