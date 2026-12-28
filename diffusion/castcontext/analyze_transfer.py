"""Independent reader and repeat-panel texture measurements after native inference has completed."""
from inputs import np,ROOT,OUT,EVAL,sha,load,save,check
from transfer import records,METHOD
from measure import texture,paired
from probes import batch_predict,device,score,CATS,META,t

def summarize(s,rr):
    native=load(ROOT/'confirm-native.json')
    check(ROOT/'transfer-panel.json',native['panel'])
    pinned=load(ROOT/'probes.json')
    for kind in ['sources','checkpoints']:
        for name,digest in pinned[kind].items():check(EVAL/name,digest)
    names=['cast',METHOD]
    images=[]
    for name in names:
        p=OUT/f'confirm-{name}-{s}.u8'
        check(p,native[name][str(s)]['sha256'])
        images.append(np.fromfile(p,'uint8').reshape(len(rr),64*s,96*s))
    pixels=np.concatenate(images)
    predictions=[]
    for seed in META['probe_seeds']:
        dev=device(seed)
        if dev=='cuda':t.cuda.set_per_process_memory_fraction(.05)
        predictions.append(batch_predict(s,seed,dev,pixels))
    truth={k:np.array([r.get(k) for r in rr*2],object) for k in [*CATS,'facing','request_color']}
    measurements=score(predictions,truth,s)
    for key in ('paint','design'):del measurements[key]
    measurements.update(texture(pixels,2*s))
    result={'models':{},'paired':{}}
    keep=['gridExcess','sameInkContinuity','strict','singleton8','actor_action_pose','contact_majority','explicit_color','fault_clean']
    assert keep==load(ROOT/'transfer-panel.json')['endpoints']
    for split in ['all','held','seen','driving','playing keys']:
        ix=np.array([split=='all' or r['split']==split or r['action']==split for r in rr])
        count=len(rr)
        assert len(ix)==768 and ix.sum()>=128
        result['paired'][split]={k:paired(v[count:][ix],v[:count][ix]) for k,v in measurements.items()}
        for j,name in enumerate(names):
            m={k:v[j*count:(j+1)*count][ix] for k,v in measurements.items()}
            avg={k:float(np.nanmean(v)) for k,v in m.items() if np.isfinite(v).any()}
            avg['n']=int(ix.sum())
            result['models'].setdefault(name,{})[split]=avg
            if split=='all':print(s,name,*[round(avg[k],5) for k in keep],flush=True)
    save(ROOT/f'confirm-{s}.json',result)
    np.savez_compressed(ROOT/f'confirm-{s}.npz',**measurements)
if __name__=='__main__':
    rr=records()
    for s in (1,2):summarize(s,rr)
