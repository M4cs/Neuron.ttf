"""Fit the teacher response distribution on multiple independent noise
neighborhoods. The shaper will never receive the teacher or a teacher image.
"""
from ring import *
sys.path.insert(0,str(ROOT.parent))
import varpetals as teacher
def seeds(count):
    return np.random.default_rng(8008135).integers(10000000,99000000,size=count).tolist()
@torch.inference_mode()
def evoke(net,cl,bases,offsets,rhos,steps,cfg):
    n=len(bases)
    coeff=torch.tensor(rhos,device='cuda',dtype=torch.float32).view(-1,1,1,1)
    # Every teacher call uses a fresh draw. In particular, no evaluation
    # seed or reference from a corresponding photograph enters a call.
    base=teacher.initial_noise(bases,'cuda')
    extra=teacher.initial_noise(offsets,'cuda')
    initial=base*coeff+extra*(1-coeff.square()).sqrt()
    return teacher.draw(net,cl,offsets,steps=steps,cfg=cfg,initial=initial)
def query(study,checkpoint,n=8,copies=32,shown=False,steps=32,cfg=2.65,rho=.983):
    init()
    d=PH/study;d.mkdir(exist_ok=True)
    src=teacher.OUT/checkpoint
    net=teacher.load(src)
    conf=dict(teacher=sha(src.read_bytes()),source=src.name,seeds=seeds(n),n=n,copies=copies,steps=steps,cfg=cfg,rho=rho,
         classes=list(NAMES),check=shown,split='teacher response, no input photographs')
    if (d/'query.json').is_file():assert read(d/'query.json')==conf
    put(d/'query.json',conf)
    s=time.perf_counter()
    for b,atom in enumerate(conf['seeds']):
        if (d/f'latent{b:03}.npy').is_file():continue
        all=[]
        for j in range(0,copies,8):
            count=min(copies-j,8)
            codes=[(214748364*3+atom+217*int(t)) for t in range(j,j+count)]
            levels=[.94,.94,.977,.977,.992,.992,.997,.997] if shown else [rho]*count
            chunks=[]
            for start in range(0,len(NAMES),5):
                labels=list(NAMES)[start:start+5]
                m=len(labels)
                y=evoke(net,[cl for cl in labels for _ in range(count)],[atom]*count*m,codes*m,levels[:count]*m,steps,cfg)
                chunks.append(y.reshape(m,count,64,96,3))
            all.append(np.concatenate(chunks,axis=0))
        data=np.concatenate(all,axis=1)
        np.save(d/f'latent{b:03}.npy',data)
        a=np.concatenate([data[:,:min(copies,8)],np.rint(data.mean(1,keepdims=True)).astype('u1')],1)
        sheet=a.transpose(0,2,1,3,4).reshape(-1,96*a.shape[1],3)
        Image.fromarray(sheet).save(d/f'control{b:03}.png')
        print('Noise group',b+1,'/',n,'queries',len(NAMES)*copies,'seconds',round(time.perf_counter()-s,2),flush=True)
    conf.update(queries=len(NAMES)*n*copies,seconds=time.perf_counter()-s)
    put(d/'result.json',conf)
if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser()
    ap.add_argument('study');ap.add_argument('--checkpoint',default='ema-035000.pt');ap.add_argument('--n',type=int,default=8)
    ap.add_argument('--copies',type=int,default=32);ap.add_argument('--shown',action='store_true');ap.add_argument('--steps',type=int,default=32)
    ap.add_argument('--cfg',type=float,default=2.65);ap.add_argument('--rho',type=float,default=.983)
    query(**vars(ap.parse_args()))
