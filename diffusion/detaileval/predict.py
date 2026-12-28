"""Read a trained probe and score clean, codec and fault controls plus font frames."""
from probe import *

def evaluation_data():
    tr,_=select()
    ids=np.array([r['id'] for r in tr if r['split'] in ('calibration','test_action','test_combo','test_color')])
    raw,masks,controls=images()
    shaped=read(ROOT/'shape.json')
    for k,v in shaped['hashes'].items(): assert digest(ROOT/k)==v
    made=np.fromfile(ROOT/'shaped.u8',dtype=np.uint8).reshape(shaped['shape'])
    # Reconstruction calibration only. Existing codec activations are
    # retained exclusively on the evaluator side of the experiment.
    bank=TRANSFER/'b2k2048'
    codes=np.memmap(bank/'codes.u16',dtype='<u2',mode='r',shape=(11520,32,48))[ids]
    book=np.fromfile(bank/'decoder.u8',dtype='uint8').reshape(2048,2,2)
    codec=book[codes].transpose(0,1,3,2,4).reshape(-1,64,96)
    assert (codec==raw[ids]).mean()>.96
    x=np.concatenate((raw[ids],codec,controls[ids,0],controls[ids,1],made))
    return x,ids

def run(seed=7162):
    dev=device(seed)
    checkpoint=ROOT/('probe-'+str(seed)+'.pt')
    meta=read(ROOT/('run-'+str(seed)+'.json'))
    assert digest(checkpoint)==meta['checkpoint']
    assert meta['controls']==read(ROOT/'controls.json')
    p=Probes()
    p.load_state_dict(t.load(checkpoint,map_location='cpu',weights_only=True))
    p=p.to(device=dev,memory_format=t.channels_last).eval()
    x,ids=evaluation_data()
    assert not set(ids.tolist()).intersection(meta['ids'])
    with t.inference_mode():
        results=[]
        for batch in t.from_numpy(x).split(64):
            outputs=p.predict(batch.to(dev))
            results.append([q.cpu().numpy() for q in outputs])
    masks,points,kconf,prob=map(np.concatenate,zip(*results))
    target=ROOT/('pred-'+str(seed)+'.npz')
    np.savez_compressed(target,masks=masks,points=points,kconf=kconf,probs=prob,ids=ids)
    print('Evaluated',len(x),'rows for probe',seed,digest(target),flush=True)
if __name__=='__main__':
    import sys
    run(*map(int,sys.argv[1:]))
