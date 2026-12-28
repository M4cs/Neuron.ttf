"""Create new, evaluation-only authored controls matched on all semantic tags.
Only the frozen plan and its two metadata banks are read here.
"""
from data import *
import subprocess,sys

def get_mapping():
    m=read(LAT/'cast/inputs.json')
    protocol=read(ROOT/'protocol.json')
    actor_plans=read(LAT/'cast/plan.json')['featured']
    z=np.load(LAT/'cast/banks.npz')
    fields=m['columns']
    def decode(a):return {k:m['vocab'][k][i] for k,i in zip(fields,a)}
    rows=[]
    for case in protocol['cases']:
        for tape in range(32):
            slot=tape%16
            a=16*case['subject']+slot
            b=4*case['world']+int(slot>=10)+2*(tape//16)
            assert bool(z['right'][a])==bool(z['skyRight'][b])==(slot>=10)
            subject=decode(z['actor'][a]);sky=decode(z['world'][b])
            assert subject==actor_plans[case['id']][slot]
            assert sky['action']==subject['action']==case['action']
            for k in ['setting','light']:
                assert sky[k]==case[k]
            meta={**subject,**{k:sky[k] for k in ['setting','light','sunX','sunY','horizon']}}
            rows.append(dict(case=case['id'],tape=tape,facing='right' if slot>=10 else 'left',tags=meta))
    assert len(rows)==384
    store(ROOT/'mapping.json',rows)
    subprocess.run(['node','replay.mjs'],cwd=ROOT,check=True)

def encode():
    # Test data is isolated from inference and all optimizer state. No
    # fitting is performed. This is the same assignment rule as castcodec.
    sys.path.insert(0,str(LAT))
    from nativefit import distances,Quantizer,unique,gather
    from detail import tiles
    import torch
    torch.set_num_threads(2)
    dev='cuda' if torch.cuda.is_available() else 'cpu'
    if dev=='cuda':torch.cuda.set_per_process_memory_fraction(.035)
    bank=LAT/'detail/castbank'
    meta=read(bank/'codec.json')
    assert meta['trainingImages']==15840
    assert meta['projection']==digest(bank/'decoder.u8')
    assert meta['small']==digest(bank/'small.u8')
    high=np.fromfile(ROOT/'replay-2.u8',dtype='u1').reshape(-1,128,192)
    assert len(high)==384
    keys,values,_=unique(tiles(high))
    z=np.zeros((len(high),32,48),dtype='<u2')
    codebook=np.fromfile(bank/'decoder.u8',dtype='u1').reshape(meta['codes'],16)
    engine=Quantizer(values,distances(meta['palette']),dev)
    gather(z,np.arange(len(z)),high,keys,engine.nearest(codebook)[1])
    z.tofile(ROOT/'replay-latents.u16')
    out=dict(sha256=digest(ROOT/'replay-latents.u16'),shape=list(z.shape),mapping=digest(ROOT/'mapping.json'),
             geometry=digest(ROOT/'replay.jsonl'),codec=digest(bank/'codec.json'),plan=digest(LAT/'cast/plan.json'),
             bank=digest(LAT/'cast/banks.npz'),device=dev,scales={},version=1)
    for s,name in [(1,'small.u8'),(2,'decoder.u8')]:
        original=ROOT/f'replay-{s}.u8';compressed=ROOT/f'replayed-{s}.u8'
        book=np.fromfile(bank/name,dtype='u1').reshape(-1,2*s,2*s)
        images=book[z].transpose(0,1,3,2,4).reshape(-1,64*s,96*s)
        images.tofile(compressed)
        role=ROOT/f'roles-{s}.u8'
        masks=np.fromfile(role,dtype='u1').reshape(images.shape)
        assert np.max(masks)==3
        same=images==np.fromfile(original,dtype='u1').reshape(images.shape)
        out['scales'][str(s)]=dict(replay=digest(original),replayed=digest(compressed),roles=digest(role),
            exact=float(same.mean()),actor_exact=float(same[masks==1].mean()),gear_exact=float(same[masks==2].mean()))
    store(ROOT/'replay-summary.json',out)
    print('Reconstructed',out['shape'],out['scales'],flush=True)

if __name__=='__main__':
    get_mapping()
    if '--geometry' not in sys.argv:encode()
