"""Generate independent, perturbed observations around screened noise modes.
These samples train the student's spatial statistics. Do not use for evaluation.
Only category and Gaussian noise are ever passed to the diffusion teacher.
"""
from vista import *
from encode import *
def observations(shortlist,dest,copies=16,rho=.992,steps=None):
    configure()
    init()
    src=read(PH/shortlist/'selection.json')
    d=PH/dest;d.mkdir(exist_ok=True,parents=True)
    net_path=varvista.OUT/src['source']
    assert sha(net_path.read_bytes())==src['teacher']
    assert src['classes']==list(NAMES) and copies>=16 and 0<rho<1
    conf=dict(teacher=src['teacher'],source=src['source'],classes=src['classes'],n=src['n'],
         copies=copies,steps=steps or src['steps'],cfg='class and seed dependent',
         split='Gaussian training distribution sampled after offline screening',check=False,
         shortlist=shortlist,selection=sha((PH/shortlist/'selection.json').read_bytes()),
         seeds=src['decisions'],rho=rho,queries=src['n']*len(NAMES)*copies)
    if (d/'query.json').exists():assert read(d/'query.json')==conf
    else:put(d/'query.json',conf)
    net=varvista.load(net_path)
    assert list(net.classes)==list(NAMES)
    start=time.perf_counter()
    for j in range(src['n']):
        out=d/f'latent{j:03}.npy'
        if out.exists():
            assert np.load(out,mmap_mode='r').shape==(len(NAMES),copies,64,96,3)
            continue
        rows=[]
        for ii,k in enumerate(NAMES):
            c=src['decisions'][k][j]
            for t in range(copies):
                # Common perturbation streams across classes. No actual photo
                # or reference pixels enter the generation or compression API.
                offset=702006901+j*1090781+t*877
                rows.append((k,c['seed'],offset,rho,c['cfg'],c.get('mix',k),c.get('weight',0.)))
        pool=np.empty((len(rows),64,96,3),dtype='u1')
        for paired in [False,True]:
            selected=[i for i,r in enumerate(rows) if (r[-1]>0)==paired]
            stride=32 if paired else 48
            for startID in range(0,len(selected),stride):
                ix=selected[startID:startID+stride]
                cl,atoms,extras,levels,scales,other,weights=map(list,zip(*(rows[jj] for jj in ix)))
                if paired:
                    from blendteacher import mix
                    coeff=torch.tensor(levels,device='cuda',dtype=torch.float32).view(-1,1,1,1)
                    initial=varvista.initial_noise(atoms,'cuda')*coeff+varvista.initial_noise(extras,'cuda')*(1-coeff.square()).sqrt()
                    pool[ix]=mix(net,cl,other,extras,weights,steps=conf['steps'],cfg=scales,initial=initial)
                else:pool[ix]=distill.evoke(net,cl,atoms,extras,levels,conf['steps'],scales)
        x=pool.reshape(len(NAMES),copies,64,96,3)
        with out.with_suffix('.part').open('wb') as payload:np.save(payload,x)
        os.replace(out.with_suffix('.part'),out)
        print('Fitted noise neighborhood',j+1,'of',src['n'],'shape',x.shape,'secs',round(time.perf_counter()-start,1),flush=True)
    conf.update(seconds=time.perf_counter()-start,digests=[sha(np.load(d/f'latent{j:03}.npy')) for j in range(src['n'])])
    put(d/'result.json',conf)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('shortlist');ap.add_argument('dest')
    ap.add_argument('--copies',type=int,default=16);ap.add_argument('--rho',type=float,default=.992)
    ap.add_argument('--steps',type=int)
    observations(**vars(ap.parse_args()))
