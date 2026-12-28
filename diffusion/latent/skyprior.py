"""Two categorical latent grids. The lower-resolution grid is itself sampled.

The prior of every fine token depends on the sampled coarse code and child
position only. Captions and tape are the only inputs to the native model.
"""
from skycodec import *
from hdproject import NativeField,assign,kmeans
from project import blocks
from castdata import PLAN,FIELDS
import shutil,sys,subprocess

def arrange(coarse,rows):
    # Per-sky k-means on low-bandwidth train-only layout controls.
    tags=coarse.tags
    slots=[];names=[];poses=[]
    for action in PLAN['actions']:
        for setting in PLAN['settings']:
            for light in PLAN['lights']:
                subset=np.array([i for i,row in enumerate(rows) if row['setting']==setting and row['light']==light and row['action']==action])
                assert len(subset)==165
                rng=np.random.default_rng(7001)
                coords=['sunX','sunY','horizon','floor','cx']
                geo=np.array([[rows[i][k] for k in coords] for i in subset],float)
                geom=(geo-geo.mean(0))/np.maximum(geo.std(0),1)
                geom*=np.asarray([2.8,1.2,2.2,1.,.7])
                centers=geom[rng.choice(len(geom),size=8,replace=False)]
                for n in range(25):
                    ids=((centers[:,None]-geom[None])**2).sum(2).argmin(0)
                    centers=np.array([geom[ids==i].mean(0) if (ids==i).any() else centers[i] for i in range(8)])
                # Snap to supported values for the finite world tower. No
                # training image or example ID is stored as a condition.
                for loc in centers[np.argsort(centers[:,0])]:
                    ix=np.argmin(((geom-loc)**2).sum(1))
                    tag=tags[subset[ix]]
                    slots.append(tag)
                    poses.append({k:rows[subset[ix]][k] for k in coords})
                names.append((action,setting,light))
    return np.array(slots),names,poses

def stats(d,z,r,book,top):
    k=len(book);n=int(r.max())+1
    assert len(z)==len(r)==15840 and r.shape==z.shape
    lum=np.array(PALETTE)@np.array([24,62,14])
    y=lum[book].mean(1)
    group=(y>np.median(y)).astype('u1')+1
    # Find exact, stable top-k values without a global full-size sort.
    ct=np.bincount(r.ravel().astype('int64')*k+z.ravel(),minlength=k*n).astype('int32').reshape(n,k)
    order=np.concatenate([np.argsort(-b,axis=1,kind='stable')[:,:top].copy() for b in blocks(ct,128)])
    val=np.take_along_axis(ct,order,axis=1)
    assert ct.sum()==z.size and (val[:,0]>0).all()
    np.savez_compressed(d/'training.npz',z=z,groups=np.arange(len(z)),assignments=r.astype('<u2'),classes=group,
        support=order.astype('uint16'),counts=val.astype('int64'))
    m=dict(K=k,R=n,top=top,w=z.shape[2],h=z.shape[1],classes=group.tolist(),retainedMass=float(val.sum()/ct.sum()),
           modal=float(val[:,0].sum()/ct.sum()),training=digest(d/'training.npz'),project='two-stage',selection=SELECTION['train'])
    put(d/'prior.json',m)
    print(d.name,'support',m['retainedMass'],'modal',m['modal'],n,k,flush=True)

@torch.no_grad()
def macro(a,bank,d,rows,z,book):
    t=time.perf_counter()
    tower=NativeField(FIELDS,a.device)
    assert np.array_equal(tower.train,[r['id'] for r in rows])
    tags,names,poses=arrange(tower,rows)
    def x(t):
        pred=tower.predict(t,np.zeros(len(t),int),mode='world')
        return pred.reshape(-1,16,8,24,8,16).transpose(2,3).reshape(-1,1024).sqrt()
    def project(tags,centers):
        arr=[]
        for i,q in enumerate(blocks(tags,64)):
            arr.append(assign(x(q),centers)[0].cpu().numpy().reshape(-1,16,24))
            if i%75==0:print('mapped',i*64,round(time.perf_counter()-t,2),flush=True)
        return np.concatenate(arr).astype('<u2')
    ids=np.random.default_rng(a.seed).permutation(len(rows))[:a.images]
    samples=torch.cat([x(part) for part in blocks(tower.tags[ids],64)])
    centers=kmeans(samples,a.macro,a.steps,a.seed)
    del samples
    r=project(tower.tags,centers)
    assert np.unique(r).size==len(centers)
    layout=project(tags,centers)
    layout.tofile(d/'layout.u16')
    np.savez_compressed(d/'projection.npz',centers=centers.cpu().numpy(),controls=tags)
    put(d/'layout.json',dict(names=names,poses=poses,layout=digest(d/'layout.u16'),tower=digest(FIELDS/'street.npz'),
                             bank=digest(bank/'coarse.u8'),project=digest(d/'projection.npz'),images=a.images,steps=a.steps,seed=a.seed))
    stats(d,z,r,book,48)

@torch.no_grad()
def fine(a,bank,d,x,z):
    # Fit the child's entire uncertain ink distribution, and pool similar
    # distributions across the four positions and all parent classes.
    v=np.zeros((4096*4,16,16),np.int64)
    def slot(x):
        return x.reshape(-1,32,2,48,2).transpose(0,1,3,2,4).reshape(-1,32,48,4)
    def expand(z):
        u=z[:,:,None,:,None].astype('int32')*4+np.arange(4).reshape(2,1,2)
        return u.reshape(-1,32,48)
    for ix in batches(np.arange(len(x))):
        target=tiles(x[ix])
        c=expand(z[ix]).ravel()*16
        for j in range(16):v[:,j]+=np.bincount(c+target[:,j],minlength=len(v)*16).reshape(-1,16)
    assert v.sum()==x.size and v.sum(-1).min()>0
    ink=torch.tensor(v.reshape(-1,16,16),dtype=torch.float32,device=a.device)
    points=(ink/ink.sum(2,keepdims=True)).sqrt().reshape(len(v),-1)
    centers=kmeans(points,a.fine,a.steps,a.seed)
    r=assign(points,centers)[0].cpu().numpy()
    idx,inv=np.unique(r,return_inverse=True)
    table=inv.reshape(-1).astype('<u2')
    table.tofile(d/'expand.u16')
    np.savez_compressed(d/'projection.npz',centers=centers[idx].cpu().numpy())
    put(d/'layout.json',dict(expand=digest(d/'expand.u16'),bank=digest(BIG/'decoder.u8'),
            classes=len(idx),project=digest(d/'projection.npz'),steps=a.steps,seed=a.seed))
    expected=np.fromfile(SKY/'train-fine.u16','<u2').reshape(-1,32,48)
    book=np.fromfile(BIG/'decoder.u8','u1').reshape(-1,16)
    stats(d,expected,table[expand(z)],book,32)

def call(*args):
    subprocess.run([str(x) for x in args],cwd=ROOT,check=True)

def run(a):
    torch.set_num_threads(1)
    torch.backends.cuda.matmul.allow_tf32=False
    torch.backends.cudnn.allow_tf32=False
    bank=OUT/a.bank
    m=get(bank/'codec.json')
    assert m['k']==4096 and digest(bank/'coarse.u8')==m['coarse']
    assert digest(bank/'train-coarse.u16')==m['train']['codes']
    assert digest(SKY/'train-fine.u16')==get(SKY/'train-fine.json')['codes']
    rows,x=data_split('train')
    z=np.fromfile(bank/'train-coarse.u16',dtype='<u2').reshape(-1,16,24)
    book=np.fromfile(bank/'coarse.u8',dtype='u1').reshape(-1,64)
    top=OUT/a.name
    for i,tag in enumerate(['coarse','fine']):
        d=top/tag;d.mkdir(exist_ok=True,parents=True)
        if not (d/'prior.json').exists():
            if i==0:macro(a,bank,d,rows,z,book)
            else:fine(a,bank,d,x,z)
        if not (d/'sampler.json').exists():
            call(sys.executable,'-u','-B','denoise.py',d,'--updates',a.updates,'--temperature',a.temperatures[i],'--levels',16)
            call(sys.executable,'-u','-B','audit_export.py',d)
    shutil.copyfile(BIG/'decoder.u8',top/'decoder.u8')
    shutil.copyfile(BIG/'codec.json',top/'codec.json')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--name',default='sky-loop')
    p.add_argument('--bank',default='sky8')
    p.add_argument('--seed',type=int,default=3843)
    p.add_argument('--images',type=int,default=1024)
    p.add_argument('--steps',type=int,default=16)
    p.add_argument('--macro',type=int,default=3520)
    p.add_argument('--fine',type=int,default=3520)
    p.add_argument('--updates',type=int,default=11500)
    p.add_argument('--temperatures',type=float,nargs=2,default=[.47,.42])
    p.add_argument('--device',default='cuda')
    run(p.parse_args())
