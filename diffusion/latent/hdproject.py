"""Distill full-resolution conditional networks to low-bandwidth spatial priors.

The shared projection uses one categorical evidence ID (out of 3200)
per latent position. A code is never selected directly by a network's
predicted pixel. The training objective uses only training row IDs.
"""
from hdtower import *
from project import kmeans, blocks
from codec import assign
import shutil

def patches(x):
    return x.reshape(-1,32,4,48,4,x.shape[-1]).transpose(2,3).reshape(-1,16,x.shape[-1])

def split(ink,opacity):
    v=patches(torch.cat([ink*opacity,1.-opacity],-1))
    empty=v[:,:,16].amin(1)>.94
    full=v[:,:,16].amax(1)<.06
    return v,empty,full

def safe(x):
    return x/x.sum(dim=-1,keepdim=True).clamp_min(1.e-8)

class NativeField:
    def __init__(self,directory,device):
        self.directory=directory
        self.device=device
        self.meta=m=get(directory/'settings.json')
        assert m['controls']==digest(directory/'controls.npz')
        with np.load(directory/'controls.npz') as d:
            self.tags=d['tags'].astype('int64')
            self.train=d['ids']
            self.right=d['right']
            self.points={k:d[k] for k in ['w','z','pts']}
        self.named=[dict(zip(m['columns'],[m['vocab'][k][v] for k,v in zip(m['columns'],row)])) for row in self.tags]
        self.net={}
        self.world='street' if (directory/'street.json').exists() else 'world'
        for name in [self.world,'figure']:
            manifest=get(directory/(name+'.json'))
            assert manifest['settings']==digest(directory/'settings.json')
            assert manifest['checkpoint']==digest(directory/(name+'.npz'))
            net=create(m,name)
            state(net,directory/(name+'.npz'))
            self.net['world' if name==self.world else name]=net.eval().to(device)
        self.x=torch.arange(192,device=device)[None,None,:]
        self.y=torch.arange(128,device=device)[None,:,None]
        self.cx=self.tensor([m['centers'][a][0] for a in m['vocab']['action']])
        self.cy=self.tensor([m['centers'][a][1] for a in m['vocab']['action']])
        self.hx=self.tensor(m['vocab']['hipX'])
        self.hy=self.tensor(m['vocab']['hipY'])
    def tensor(self,x):return torch.as_tensor(x,device=self.device,dtype=torch.long)
    def encode(self,records):
        return np.array([[self.meta['vocab'][k].index(row[k]) for k in self.meta['columns']] for row in records],dtype='int64')
    def pose(self,tags,ids):
        if ids is not None:
            # Only offline calibration on training rows uses annotated joints.
            assert np.array_equal(tags,self.tags[ids])
            return self.points['pts'][ids]
        if 'carPaint' in self.meta['vocab']:
            from castdata import cast_pose
            return cast_pose(tags,self.meta,self.points['w'],self.points['z'])
        return plan(tags,self.meta,self.points['w'],self.points['z'])
    @torch.no_grad()
    def predict(self,tags,right,ids=None,mode='both'):
        n=len(tags)
        attrs=self.tensor(tags)
        flip=self.tensor(right)[:,None,None].bool()
        x=torch.where(flip,191-self.x,self.x)
        idx=torch.arange(n,device=self.device)[:,None,None]
        if mode!='actor':
            model=self.net['world']
            b=model(attrs[:,model.cols]).permute(0,2,3,1)
            bg=b[idx,self.y,x].softmax(-1)
            if mode=='world':return bg
        ac,hx,hy=[attrs[:,self.meta['columns'].index(k)] for k in ('action','hipX','hipY')]
        u=x+2*(self.cx[ac]-self.hx[hx])[:,None,None]
        v=self.y+2*(self.cy[ac]-self.hy[hy])[:,None,None]
        model=self.net['figure']
        pts=self.tensor(self.pose(tags,ids))
        features=attrs[:,model.cols]
        raw=[]
        for ix in torch.arange(n*6144,device=self.device).split(65536):
            i=ix//6144
            raw.append(model(position(ix%96,ix//96%64),pts[i],features[i]))
        pred=torch.cat(raw).reshape(n,64,96,2,2,19).transpose(2,3).reshape(n,128,192,19)
        field=pred[idx,v.clamp(0,127),u.clamp(0,191)]
        fg=(1.-field[...,16:].softmax(-1)[...,:1])*((u>=0)&(u<192)&(v>=0)&(v<128))[...,None]
        ink=field[...,:16].softmax(-1)
        if mode=='actor':return ink,fg
        return ink*fg+bg*(1.-fg)
    def training(self,ids):
        return patches(self.predict(self.tags[ids],self.right[ids],ids)).sqrt().reshape(-1,256)

@torch.no_grad()
def calibrate(f,folder,samples,r,seed=73138,steps=18,weighting=None):
    start=time.time()
    ids=np.random.default_rng(seed).permutation(len(f.train))[:samples]
    x=torch.cat([f.training(ix) for ix in blocks(ids,24)])
    if weighting is not None:x=weighting(x,f.train[ids],seed)
    print('Training features',x.shape,round(time.time()-start,2),flush=True)
    centers=kmeans(x,r,steps,seed)
    del x
    use=[]
    for i,ix in enumerate(blocks(np.arange(len(f.train)),24)):
        use.append(assign(f.training(ix),centers)[0].cpu().numpy().reshape(-1,32,48))
        if i%60==0:print('assigned',i*24,round(time.time()-start,2),flush=True)
    q=np.concatenate(use)
    used,inv=np.unique(q,return_inverse=True)
    q=inv.reshape(q.shape).astype('<u2')
    centers=centers.cpu().numpy()[used]
    assert (np.bincount(q.ravel(),minlength=len(centers))>0).all()
    np.savez_compressed(folder/'distribution.npz',centers=centers,assignments=q,ids=f.train)
    config=dict(figure=digest(f.directory/'figure.npz'),world=digest(f.directory/(f.world+'.npz')),worldFile=f.world,
        controls=digest(f.directory/'controls.npz'),source=f.meta['selection'],assignments=digest(folder/'distribution.npz'),
        numExperts=len(centers),requested=r,seed=seed,samples=samples,steps=steps,grid=[48,32])
    put(folder/'field-change.json',config)
    return torch.as_tensor(centers,device=f.device)

def restore_centers(f,folder):
    meta=get(folder/'field-change.json')
    assert meta['assignments']==digest(folder/'distribution.npz')
    for key in ['figure','world','controls']:
        file=meta.get('worldFile','world') if key=='world' else key
        assert meta[key]==digest(f.directory/(file+'.npz'))
    with np.load(folder/'distribution.npz') as a:
        assert np.array_equal(a['ids'],f.train)
        return torch.as_tensor(a['centers'],device=f.device)

@torch.no_grad()
def factor(f,folder,centers,actors,worlds,n=1600,samples=1300,pool=0):
    t=time.time();rng=np.random.default_rng(3967)
    vectors=[]
    for ix in blocks(rng.permutation(len(f.train))[:samples],24):
        flip=rng.integers(0,2,len(ix))
        v,empty,full=split(*f.predict(f.tags[ix],flip,ix,'actor'))
        vectors.append(v[~(empty|full)].sqrt().reshape(-1,272))
    x=torch.cat(vectors)
    print('Shared overlap evidence',x.shape,flush=True)
    detail=kmeans(x,n,16,9408)
    del vectors,x
    np.savez_compressed(folder/'factors.npz',characterTags=actors[0],characterRight=actors[1],worldTags=worlds[0],
                        worldRight=worlds[1],mixedCenters=detail.cpu().numpy())
    letter=[]
    for ix in blocks(np.arange(len(actors[0])),24):
        v,empty,full=split(*f.predict(actors[0][ix],actors[1][ix],mode='actor'))
        r=torch.full((len(v),),len(centers),dtype=torch.long,device=f.device)
        r[full]=assign(safe(v[full,:,:16]).sqrt().reshape(-1,256),centers)[0]
        mask=~(empty|full)
        r[mask]=len(centers)+1+assign(v[mask].sqrt().reshape(-1,272),detail)[0]
        letter.append(r.cpu().numpy().astype('<u2'))
    actors_=np.concatenate(letter).reshape(len(actors[0]),32,48)
    actors_.tofile(folder/'actors.u16')
    world=[]
    for ix in blocks(np.arange(len(worlds[0])),24):
        bg=f.predict(worlds[0][ix],worlds[1][ix],mode='world')
        world.append(assign(patches(bg).sqrt().reshape(-1,256),centers)[0].cpu().numpy().astype('<u2'))
    worlds_=np.concatenate(world).reshape(len(worlds[0]),32,48)
    worlds_.tofile(folder/'worlds.u16')
    print('Actor/world',actors_.shape,worlds_.shape,round(time.time()-t,2),flush=True)
    v=safe(detail.reshape(-1,16,17).square())
    ink=v[None,:,:,:16];alpha=v[None,:,:,16:]
    background=safe(centers.reshape(-1,16,16).square())
    fusion=[]
    index=torch.arange(len(centers),device=f.device)
    if pool:
        # Only at boundaries do we need actor x background products. Train
        # a smaller equivalence map for those sites. Sky-only pixels always
        # keep the full-resolution evidence class.
        cl=kmeans(centers,pool,20,54542)
        index=torch.unique(assign(cl,centers)[0])
        route=assign(centers,centers[index])[0]
        route.cpu().numpy().astype('<u2').tofile(folder/'route.u16')
        print('Boundary routing',len(centers),'to',len(index),flush=True)
    for ids in index.split(32):
        comp=ink+background[ids,None]*alpha
        mix=assign(comp.sqrt().reshape(-1,256),centers)[0].reshape(len(ids),-1)
        fusion.append(torch.cat([ids[:,None],mix],1).cpu().numpy().astype('<u2'))
    fusion=np.concatenate(fusion)
    m=get(folder/'field-change.json')
    if pool:
        m.update(boundaryPool=pool,route=digest(folder/'route.u16'),boundaryRows=len(index))
        fusion=fusion[:,1:].copy()
    fusion.tofile(folder/'fusion.u16')
    m.update(mixed=n,mixedSamples=samples,actors=len(actors_),worlds=len(worlds_),
             full=float((actors_<len(centers)).mean()),boundary=float((actors_>len(centers)).mean()),
             blank=float((actors_==len(centers)).mean()),factors=digest(folder/'factors.npz'))
    put(folder/'field-change.json',m)
    print('Fusion',fusion.shape,'seconds',round(time.time()-t,2),flush=True)

def prior(folder,bank,template,training):
    c=get(bank/'codec.json')
    field=get(folder/'field-change.json')
    assert c['inputRows']==field['source'] and c['codesDigest']==digest(bank/'codes.u16')
    k=c['codes'];r=field['numExperts']
    with np.load(folder/'distribution.npz') as a:
        ids=a['ids']
        q=a['assignments']
    assert np.array_equal(ids,training)
    code=np.memmap(bank/'codes.u16',dtype='<u2',mode='r').reshape(-1,32,48)
    z=code[ids]
    count=np.bincount(q.ravel().astype('int64')*k+z.ravel(),minlength=k*r).reshape(r,k)
    order=np.argsort(-count,axis=1,kind='stable')[:,:32].copy()
    val=np.take_along_axis(count,order,axis=1)
    assert count.sum()==len(ids)*1536
    book=np.fromfile(bank/'decoder.u8',dtype='u1').reshape(k,-1)
    lum=np.asarray(c['palette'])@np.array([24,62,14])
    y=lum[book].sum(axis=1)
    group=(y>np.median(y)).astype('u1')+1
    np.savez_compressed(folder/'training.npz',z=z,groups=np.arange(len(q)),assignments=q,classes=group,
                         support=order.astype('uint16'),counts=val,rows=ids)
    for file in ['decoder.u8','codec.json']:
        shutil.copyfile(bank/file,folder/file)
    m=dict(template)
    m.update(bank='.',base='.',K=k,R=r,top=32,w=48,h=32,classes=group.tolist(),
             retainedMass=float(val.sum()/count.sum()),decoder=c['projection'],training=digest(folder/'training.npz'),
             figure=field['figure'],world=field['world'],project=field['assignments'],mix=field['mixed'],
             controls=field['controls'],A=field['actors'],W=field['worlds'])
    for legacy in ('actor','joints','experts','images','steps','seed','calibrate'):m.pop(legacy,None)
    if field.get('boundaryRows'):
        m.update(boundaryRows=field['boundaryRows'],route=field['route'],expertBank=(r+3)//4)
    put(folder/'prior.json',m)
    print('Training support',m['retainedMass'],'modal',float(val[:,0].sum()/count.sum()),flush=True)

def run(a):
    torch.set_num_threads(1)
    torch.backends.cuda.matmul.allow_tf32=False
    torch.backends.cudnn.allow_tf32=False
    folder=OUT/a.name
    folder.mkdir(parents=True,exist_ok=True)
    f=NativeField(OUT/a.fields,a.device)
    assert f.meta['selection']==EXPECTED['ledger']
    if (folder/'field-change.json').exists():
        centers=restore_centers(f,folder)
    else:
        centers=calibrate(f,folder,a.samples,a.experts)
    with np.load(MODEL/'factors.npz') as d:
        actors=(d['characterTags'],d['characterRight'])
        worlds=(d['worldTags'],d['worldRight'])
    if not get(folder/'field-change.json').get('factors'):
        factor(f,folder,centers,actors,worlds,a.mixed)
    prior(folder,OUT/a.bank,get(MODEL/'prior.json'),f.train)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--name',default='high')
    p.add_argument('--fields',default='scene')
    p.add_argument('--bank',default='native12288')
    p.add_argument('--device',default='cuda')
    p.add_argument('--samples',type=int,default=640)
    p.add_argument('--experts',type=int,default=3200)
    p.add_argument('--mixed',type=int,default=1600)
    run(p.parse_args())
