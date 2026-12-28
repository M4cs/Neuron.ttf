"""Compare direct wing-root probes and training-fitted relative estimates.
Use no generated labels or held-out data for fitting any measurement.
"""
from study import *
from readers import SEEDS,Probe,load_model,position_stats,torch
from preview import decode

def estimate(d,r):
    a,p,_,_=only_train()
    p=p[column(a,'action')=='flying']
    slots=[0,4,5,8] # hip, feet, neck
    learned=np.median(p[:,6,None]-p[:,slots],axis=0)
    direction=np.where(r[:,3,0]<r[:,1,0],1,-1)
    offsets=learned[None]*np.stack([direction,np.ones(len(r))],1)[:,None,:]
    from_body=r[:,[1,4,5,6]]+offsets
    est=np.rint(np.median(from_body,1)).astype(int)
    return {'direct':r[:,7],'hip':from_body[:,0].astype(int),'body':est}
def probe(pix,s,dev,targets):
    allvotes={};allloc={};allhit={}
    for seed in SEEDS:
        model=load_model(Probe,s,seed,dev)
        segs=[];points=[]
        with torch.inference_mode():
            for batch in torch.from_numpy(pix).split(48):
                m,k,_,_=model.predict(batch.to(dev))
                segs.append(m.cpu().numpy());points.append(k.cpu().numpy())
        seg=np.concatenate(segs);kp=np.concatenate(points)
        for name,root in estimate(s,kp).items():
            kp[:,7]=root.clip([0,0],[95,63])
            coverage,gap=position_stats(seg,kp,s)
            good=(coverage[:,7,1]>=.5)&(gap[:,2]<=7)
            correct=np.abs(root-targets).max(1)<=2
            allvotes.setdefault(name,[]).append(good)
            allloc.setdefault(name,[]).append(correct)
            allhit.setdefault(name,[]).append((gap[:,2]<=7))
    return {k:dict(contact=np.mean(v,0)>.5,root2=np.mean(allloc[k],0)>.5,near=np.mean(allhit[k],0)>.5)
         for k,v in allvotes.items()}
def groups(analysis,indices):
    return {set_name:{typ:{'n':len(ix),**{k:int(metric[ix].sum()) for k,metric in v.items()}}
                     for typ,v in analysis.items()} for set_name,ix in indices.items()}
def run(s,dev):
    source=read(ROOT/'wings.json')
    scale=source['scales'][str(s)]
    assert sha(ROOT/f'wings-{s}.u8')==scale['sha256']
    controls=np.fromfile(ROOT/f'wings-{s}.u8',dtype='u1').reshape(-1,64*s,96*s)
    records=rows(ART/'out/rows.jsonl')
    index=source['ids']
    truth=np.array([records[i]['anchors']['wingRoot'] for i in index])
    art=probe(controls,s,dev,np.repeat(truth,3,axis=0))
    a={g:np.flatnonzero([r['split']==g or r['design']==g for r in (records[i] for i in index)]) for g in ('test_action','calibration','lop','velvet','harespring')}
    report={'source':{k:groups(art,{key:3*v+j for key,v in a.items()}) for j,k in enumerate(['attached','offset','absent'])}}
    free=np.fromfile(EV/f'wide/shaped-{s}.u8',dtype='u1').reshape(-1,64*s,96*s)
    q=rows(EV/'wide/shaped.jsonl')
    chosen=np.arange(5*32,6*32)
    g=probe(free[chosen],s,dev,np.full((len(chosen),2),-128))
    report['wide']=groups(g,{k:np.flatnonzero([k=='all' or q[i]['design']==k for i in chosen]) for k in ('all','lop','velvet','harespring')})
    tags=rows(ROOT/'plans.jsonl')
    z=np.load(ROOT/'sample.npz')['z'];frames=[];batches={}
    for j,r in enumerate(tags):
        if r['case']!=5:continue
        for tape,condition in enumerate(['fixed','varied']):
            for design in ['all',r['tags']['design']]:
                key='/'.join((r['version'],condition,design));batches.setdefault(key,[]).append(len(frames))
            frames.append(z[j,tape])
    spec=probe(decode(np.stack(frames),s),s,dev,np.full((len(frames),2),-128))
    report['new']=groups(spec,batches)
    for name in ('wide','new'):
        for group in report[name].values():
            for q in group.values():q.pop('root2')
    for key,d in report['source'].items():print(s,key,'lop',d['lop'],'all held',d['test_action'],flush=True)
    print('free',report['wide']['lop'],'new',report['new']['projected/varied/lop'],flush=True)
    return report
if __name__=='__main__':
    dev=hardware()
    save(ROOT/'wing-data.json',{s:run(s,dev) for s in (2,1)})
