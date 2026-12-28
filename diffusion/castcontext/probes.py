"""Read the independent frozen Cast probes. Labels for scoring are read only after all image-only inference."""
from inputs import np,ROOT,OUT,EVAL,PANEL_METHODS,sha,load,save,check
import sys,time
sys.path.insert(0,str(EVAL))
from predict import Probe,Contact,load_model,position_stats,singleton,device
from score import measured_geometry,CATS,META,FAULT
import torch as t

@t.inference_mode()
def batch_predict(s,seed,dev,images):
    body=load_model(Probe,s,seed,dev)
    contact=load_model(Contact,s,seed,dev)
    result={}
    for ix in range(0,len(images),32):
        pix=images[ix:ix+32]
        batch=t.from_numpy(pix).to(dev)
        seg,points,conf,probs=[x.cpu().numpy() for x in body.predict(batch)]
        issues=contact(batch).softmax(-1).cpu().numpy()
        cov,gap=position_stats(seg,points,s)
        for key,value in [('kp',points),('confidence',conf),('prob',probs),('fault',issues),
                          ('coverage',cov),('gaps',gap),('singleton',singleton(seg,pix,points,s))]:
            result.setdefault(key,[]).append(value)
    return {k:np.concatenate(v) for k,v in result.items()}

def score(pred,truth,s):
    spec=load(EVAL/f'run-{s}-{META["probe_seeds"][0]}.json')
    pos=0
    metrics={}
    for k in CATS:
        vocab=spec['vocab'][k]
        pr=np.stack([p['prob'][:,pos:pos+len(vocab)] for p in pred])
        pos+=len(vocab)
        if k=='action':
            order=[vocab.index(x) for x in META['actions']]
            pr=pr[:,:,order];vocab=META['actions']
        top=np.array(vocab)[pr.mean(0).argmax(1)]
        applicable=np.isin(truth[k],vocab)
        if k=='paint':applicable&=np.isin(truth['action'],('playing keys','driving'))
        metrics[k]=np.where(applicable,top==truth[k],np.nan)
        if k=='color':
            req=truth['request_color']
            metrics['explicit_color']=np.where(req!=None,top==req,np.nan)
    metrics['actor_action_pose']=(metrics['actor']==1)&(metrics['action']==1)&(metrics['pose']==1)
    geo=[measured_geometry(p,truth) for p in pred]
    for key in geo[0]:
        values=np.stack([g[key] for g in geo])
        metrics[key]=values.mean(0)
    contacts=np.stack([g['contact'] for g in geo])
    metrics['contact_all']=contacts.all(0)
    metrics['contact_majority']=contacts.mean(0)>.5
    valid=np.isin(truth['action'],['driving','playing keys'])
    issues=np.stack([p['fault'] for p in pred]).mean(0).argmax(1)
    for j,k in enumerate(FAULT):metrics['fault_'+k]=np.where(valid,issues==j,np.nan)
    return metrics

def run(names):
    start=time.perf_counter()
    check(EVAL/'protocol.json',load(ROOT/'panel.json')['protocol'])
    pin=load(ROOT/'exports.json')
    settings={'seeds':META['probe_seeds'],'sources':{},'checkpoints':{}}
    for f in ('data.py','train.py','score.py','predict.py','fault.py','protocol.json'):
        settings['sources'][f]=sha(EVAL/f)
    for s in (1,2):
        streams=[]
        for name in names:
            path=OUT/f'{name}-{s}.u8'
            check(path,pin[name][str(s)])
            streams.append(np.fromfile(path,'uint8').reshape(384,64*s,96*s))
        images=np.concatenate(streams)
        preds=[]
        for seed in META['probe_seeds']:
            dev=device(seed)
            if dev=='cuda':t.cuda.set_per_process_memory_fraction(.05)
            preds.append(batch_predict(s,seed,dev,images))
            for key in ['probe','fault']:
                f=f'{key}-{s}-{seed}.pt'
                settings['checkpoints'][f]=sha(EVAL/f)
            print(s,seed,len(images),dev,round(time.perf_counter()-start,1),flush=True)
        check(OUT/'records.json',load(ROOT/'panel.json')['records'])
        rr=load(OUT/'records.json')*len(names)
        truth={k:np.array([r.get(k) for r in rr],object) for k in [*CATS,'facing','request_color']}
        metrics=score(preds,truth,s)
        for i,name in enumerate(names):
            result={k:v[384*i:384*(i+1)] for k,v in metrics.items()}
            dest=OUT/f'{name}-{s}-probe.npz'
            np.savez_compressed(dest,**result)
            print(s,name,{k:round(np.nanmean(v),4) for k,v in result.items() if k in
                     ('actor_action_pose','explicit_color','contact_majority','fault_clean','isolated_eye_color')},flush=True)
    settings.update(device=dev,torch=str(t.__version__),peakReserved=t.cuda.max_memory_reserved() if dev=='cuda' else 0)
    save(ROOT/'probes.json',settings)
if __name__=='__main__':run(sys.argv[1:] or PANEL_METHODS)
