"""One shared categorical reverse model for the legacy and new interaction corpora.

Only metadata is used to predict conditions. Source indices/pixels are never fed
to predict(), including at training time. A separate path encodes training labels
into the fixed discrete vocabulary. The disjoint verification split never enters
either the prior histogram or neural optimization.
"""
from varcoat import *
from varbank import denoise
from types import SimpleNamespace
from nativefit import Quantizer,distances
import varmix
ART=DATA/'mixture'
PREVIOUS=OUT/'varbeasts'
def corpus(where='train'):
    rows,src=varmix.load(where)
    assert all((r['noun'],r['action']) in varmix.HELD for r in rows) if where!='train' else all((r['noun'],r['action']) not in varmix.HELD for r in rows)
    return rows,src
def controls(rows):
    keys='family action gesture design color legacyId layout setting worldLayout light variant'.split()
    return [{k:r[k] for k in keys} for r in rows]
def codes(data,folder):
    from nativefit import unique
    m=get(folder/'codec.json');vocab=np.fromfile(folder/'decoder.u8',dtype='u1').reshape(-1,16)
    v=tiles(data)
    y,back,count=np.unique(v.view('V16').ravel(),return_inverse=True,return_counts=True)
    print('Targets',len(data),'training frames',len(y),'unique motifs',flush=True)
    solver=Quantizer(y.view('u1').reshape(-1,16),distances(m['palette']),DEVICE)
    cost,z=solver.nearest(vocab)
    print('Cost per source cell',float(cost@count/count.sum()/16),flush=True)
    return z[back.ravel()].astype('<u2').reshape(-1,32,48)
def form(r):return (r['family'],r['action'],r['gesture'],r['design'],r['color'])
def sky(r):return (r['setting'],r['worldLayout'],r['light'],r['variant'])
def person(r):return (*form(r),r['layout'],r['legacyId'])
@torch.no_grad()
def predict(items,hub):
    """Evaluate the same posterior-aware field projection and native composition.
    A training frame may use a pose/style not selected by any of the 32 tape
    digits. It never replaces any existing run-time control.
    """
    reader=lang.Reader(hub.g)
    roles={}
    for name in ['feathers','mammals']:
        net=Teacher(name)
        states=list({form(r):r for r in items if r['family']==name}.values())
        for i in range(0,len(states),12):
            batch=states[i:i+12]
            xy=net.faces(batch)
            bg,fg=net.predict(batch).unbind(1)
            assert all(x%2==0 and y%2==0 for x,y in xy)
            v=bg*fg[...,16:];v[...,:16]+=fg[...,:16]
            fields=hub.paint(safe(v[...,:16]),1-v[...,16:])
            allowed=(fg[...,16].reshape(-1,32,4,48,4).mean((2,4))>.91).cpu().numpy()
            for r,q,p,anchor in zip(batch,fields,allowed,xy):roles[form(r)]=q,p,anchor
    clouds={}
    for name in ['seasons','valleys']:
        net=Teacher(name)
        states=list({sky(r):dict(r,layout=r['worldLayout']) for r in items if r['setting'] in net.d['vocab']['setting']}.values())
        for i in range(0,len(states),12):
            batch=states[i:i+12]
            for r,z in zip(batch,hub.background(net.predict(batch)[:,0])):clouds[sky(r)]=z
    actors={};draw=[]
    d=hub.g['stencil'];cleared=d['clear']
    fusion=np.fromfile(hub.base/'fusion.u16','<u2').reshape(-1,hub.p['mix'])
    route=np.fromfile(hub.base/'route.u16','<u2')
    runtime={**d['masks']}
    d['masks']['-1']=''
    for r in items:
        k=person(r)
        if k not in actors:
            q,p,(x,y)=roles[form(r)]
            mask=np.zeros_like(q,'i4')
            sleep=3 if r['action']=='sleeping' and r['family']=='mammals' and 'night' in d else 0
            stamp(mask,x//2-10,y//2-9,20,18,FIELD*2+HEAD*(sleep+r['layout']),p)
            d['masks']['-1']=pack(mask)
            actors[k]=reader.overlay(q,(r['legacyId'],r['legacyId'],0),-1)
        fg=actors[k];bg=clouds[sky(r)]
        src=np.where(fg<cleared,fg,bg)
        edge=fg>cleared
        src[edge]=fusion[route[bg[edge]],fg[edge]-cleared-1]
        draw.append(src)
    d['masks']=runtime
    print('Predicted',len(draw),'fields from',len(roles),'body fields,',len(actors),'combined foregrounds and',len(clouds),'places',flush=True)
    return np.stack(draw)
def histogram(z,q,n,k):
    counts=torch.zeros((n*k,),dtype=torch.int32,device=DEVICE)
    # Chunk to keep the 58k-image run independent of system RAM size.
    for i in range(0,len(z),1000):
        ids=torch.as_tensor(q[i:i+1000].astype('i4'),device=DEVICE).flatten().long()*k
        ids+=torch.as_tensor(z[i:i+1000].astype('i4'),device=DEVICE).flatten().long()
        counts.scatter_add_(0,ids,torch.ones_like(ids,dtype=torch.int32))
    assert int(counts.sum())==z.size
    tie=k-torch.arange(k,device=DEVICE)
    h=[];c=[]
    for t in counts.view(n,k).split(384):
        j=(t.long()*(k+1)+tie).topk(32,dim=-1).indices
        h.append(j.cpu().numpy());c.append(t.gather(1,j).cpu().numpy())
    return np.concatenate(h).astype('<u2'),np.concatenate(c)
def merge(folder):
    old=np.load(PREVIOUS/'training.npz')
    m=get(folder/'prior.json')
    assert np.array_equal(old['groups'],np.arange(len(old['z'])))
    art=np.load(ART/'train.npz')
    z=np.concatenate([old['z'],art['z']]);r=np.concatenate([old['assignments'],art['r']])
    print('Training corpus',z.shape,z.dtype,r.dtype,flush=True)
    ids,counts=histogram(z,r,m['R'],m['K'])
    assert (counts[:,0]>0).all()
    np.savez_compressed(folder/'training.npz',z=z,assignments=r,groups=np.arange(len(z)),rows=np.arange(len(z)),classes=old['classes'],support=ids,counts=counts)
    m.update(training=digest(folder/'training.npz'),retainedMass=float(counts.sum()/z.size))
    put(folder/'prior.json',m)
    print('Kept mass',m['retainedMass'],flush=True)
def data_split(split):
    ART.mkdir(parents=True,exist_ok=True)
    src=ART/(split+'.npz');description=src.with_suffix('.json')
    if description.is_file():
        assert get(description)['export']==digest(src)
        return
    fields=Prism('varprepare',PREVIOUS)
    rows,targets=corpus(split)
    features=controls(rows)
    rep=predict(features,fields)
    # Separation matters: in the train branch only, fit from source pixels.
    if split=='train':np.savez_compressed(src,r=rep,z=codes(targets,PREVIOUS))
    else:np.savez_compressed(src,r=rep)
    put(description,dict(n=len(rows),controlFields=sorted(features[0]),controlHash=hashrow(features),split=split,
        export=digest(src),sourceSplits=digest(varmix.OUT/'manifest.json'),conditionSource=digest(PREVIOUS/'prior.json'),
        labels='frozen discrete nearest code' if split=='train' else 'no labels exported',reservations=varmix.PLAN['reservations']))
def run(name='varstudent'):
    torch.set_num_threads(1)
    dest=OUT/name
    start=time.perf_counter()
    assert not (dest/'freeze.json').exists()
    data_split('train')
    dest.mkdir(exist_ok=True)
    origin=OUT/(name+'-source');origin.mkdir(exist_ok=True)
    prem=OUT/(PREVIOUS.name+'-source')
    shutil.copyfile(prem/'plan.json',origin/'plan.json')
    if not (dest/'training.npz').exists():
        for key in ['prior.json','codec.json','actors.u16','worlds.u16','fusion.u16','route.u16','field-change.json','factors.npz','decoder.u8','extension.json']:
            shutil.copyfile(PREVIOUS/key,dest/key)
        merge(dest)
    else:assert digest(dest/'training.npz')==get(dest/'prior.json')['training']
    a=SimpleNamespace(dir=dest,steps=8,updates=13500,seed=2267,batch=4096,device=DEVICE,temperature=.48,levels=8,check=False)
    torch.cuda.empty_cache()
    t=time.perf_counter()
    if not (dest/'fit.json').exists():denoise.train(a)
    denoise.export(a)
    n=get(ART/'train.json')['n']
    put(dest/'cost.json',dict(base=PREVIOUS.name,learnerSeconds=time.perf_counter()-start,samplerSeconds=time.perf_counter()-t,
           peakAllocated=torch.cuda.max_memory_allocated(),gpu=torch.cuda.get_device_name(),updates=13500,slots=10,worlds=3,
           training=50000+n,controls=50000,added=n,protocol=digest(ART/'train.json')))
    print('New checkpoint',get(dest/'cost.json'),flush=True)
if __name__=='__main__':
    if '--held' in sys.argv:data_split('test_transfer')
    else:run()
