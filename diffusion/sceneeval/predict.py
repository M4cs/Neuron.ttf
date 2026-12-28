"""Frozen pixel-only probes, with no access to captions, controls or cases."""
from fault import Contact,controlled
from network import *

VOCAB=read(ROOT/'protocol.json')['vocab']
SIZES=[len(VOCAB[k]) for k in FIELDS]
NAMES=['masks','points','peak','scores','faults']

def model(s,seed,kind,dev):
    name=ROOT/f'{kind}-{s}-{seed}.pt'
    config=read(name.with_suffix('.json'))
    assert config['seed']==seed and config['scale']==s and config['checkpoint']==sha(name)
    if kind=='probe':
        assert config['protocol']==sha(ROOT/'protocol.json')
        net=Probe(s,VOCAB)
    else:
        assert kind=='fault' and config['source']==sha(ROOT/'controls.json')
        net=Contact(s)
    net.load_state_dict(t.load(name,map_location='cpu',weights_only=True))
    return net.eval().to(device=dev,memory_format=t.channels_last)

@t.inference_mode()
def inference(s,images,batch=32):
    assert images.dtype==np.uint8 and images.ndim==3 and images.shape[1:]==(64*s,96*s)
    assert images.max()<16
    dev=device(SEEDS[0])
    if dev=='cuda':t.cuda.set_per_process_memory_fraction(.045)
    snapshots=[]
    for seed in SEEDS:
        a=model(s,seed,'probe',dev);b=model(s,seed,'fault',dev)
        result=[]
        for i in range(0,len(images),batch):
            pix=t.from_numpy(images[i:i+batch].copy()).to(dev)
            output=(*a.predict(pix),b(pix).softmax(-1))
            result.append([v.cpu().numpy() for v in output])
        snapshots.append([np.concatenate(q,0) for q in zip(*result)])
        del a,b
    return dict(zip(NAMES,[np.stack(q) for q in zip(*snapshots)]))

def contract(s,images):
    return dict(digest=hashlib.sha256(images.tobytes()).hexdigest(),probe=sha(ROOT/'network.py'),
     intervention=sha(ROOT/'fault.py'),predict=sha(ROOT/'predict.py'),readers=[sha(ROOT/f'{k}-{s}-{h}.pt') for k in ['probe','fault'] for h in SEEDS])

def infer(s,images,path=None):
    cfg=contract(s,images)
    if path and path.is_file() and path.with_suffix('.json').is_file():
        q=read(path.with_suffix('.json'))
        if q['contract']==cfg and q['sha256']==sha(path):
            with np.load(path) as data:return {k:data[k] for k in NAMES}
    result=inference(s,images)
    if path:
        np.savez_compressed(path,**result)
        save(path.with_suffix('.json'),dict(contract=cfg,sha256=sha(path)))
    return result

def calibration(s):
    x=controlled(s,'calibration').reshape(-1,64*s,96*s)
    return infer(s,x,ROOT/f'control-predictions-{s}.npz')
if __name__=='__main__':
    for s in [2,1]:
        start=time.perf_counter()
        results=calibration(s)
        print('calibration',s,len(results['masks'][0]),round(time.perf_counter()-start,3))
