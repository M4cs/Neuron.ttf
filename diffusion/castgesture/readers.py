"""Frozen, independent screening readers, evaluated from pixels only."""
from study import *
import time
from preview import decode
sys.path.insert(0,str(EV))
from predict import Probe,Contact,load_model,position_stats
from score import measured_geometry
import torch
SEEDS=read(EV/'protocol.json')['probe_seeds']

def measure(pixels,s,dev,with_masks=True):
    # Preserve all three geometry estimates. Majority masks suppress the
    # occasional single-reader classification change.
    estimates=[]
    size=len(pixels)
    votes=np.zeros_like(pixels,dtype='uint8')
    with torch.inference_mode():
        for seed in SEEDS:
            model=load_model(Probe,s,seed,dev)
            fault=load_model(Contact,s,seed,dev)
            local=[]
            for j in range(0,len(pixels),48):
                p=torch.from_numpy(pixels[j:j+48]).to(dev)
                seg,kp,conf,prob=[q.cpu().numpy() for q in model.predict(p)]
                errors=fault(p).softmax(-1).cpu().numpy()
                visibility,dist=position_stats(seg,kp,s)
                votes[j:j+len(seg)]+=np.where(seg==1,1,np.where(seg==2,4,0)).astype('u1')
                local.append(dict(kp=kp,confidence=conf,prob=prob,fault=errors,coverage=visibility,gaps=dist))
            estimates.append({k:np.concatenate([q[k] for q in local]) for k in local[0]})
    results={k:np.stack([p[k] for p in estimates]) for k in estimates[0]}
    if with_masks:results['mask']=np.where((votes&3)>1,1,np.where((votes>>2)>1,2,0)).astype('uint8')
    return results
def read_all():
    dev=hardware();t=time.perf_counter()
    raw=ROOT/'sample.npz'; assert read(ROOT/'sample.json')['sample']==sha(raw)
    z=np.load(raw)['z'].reshape(-1,32,48)
    # Exact de-duplication saves reader work when the tape or pose is fixed.
    q,restore=np.unique(z,axis=0,return_inverse=True)
    print('Unique latents',len(q),'/',len(z),flush=True)
    meta=dict(source=sha(raw),seeds=SEEDS,measures={})
    for s in (2,1):
        source=decode(q,s)
        m=measure(source,s,dev)
        path=ROOT/f'predictions-{s}.npz'
        np.savez_compressed(path,restore=restore,**m)
        meta['measures'][s]=dict(sha256=sha(path),reader=[sha(EV/f'probe-{s}-{seed}.pt') for seed in SEEDS])
        print(s,'elapsed',round(time.perf_counter()-t,1),flush=True)
    meta['peak']=int(torch.cuda.max_memory_reserved()) if dev=='cuda' else 0
    save(ROOT/'predictions.json',meta)
if __name__=='__main__':read_all()
