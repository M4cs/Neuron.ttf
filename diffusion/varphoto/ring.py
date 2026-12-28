"""Fit a coarse masked visual prior over six adjacent regions, from training data.
Sectors are authored coordinates. Their appearance, adjacencies, background
statistics, and the local image posterior are fitted, independently of prompts.
"""
from export import *
import cv2
S=6
NAMES={'sunflowers':'sunflower','daisy':'daisy','dandelion':'dandelion','roses':'rose','tulips':'tulip'}
WORDS={'sunflower':0,'sunflowers':0,'sunflour':0,'daisy':1,'daisies':1,'dandelion':2,'dandelions':2,'puffball':2,'rose':3,'roses':3,'tulip':4,'tulips':4}
SKY={'sky':0,'blue':0,'clear':0,'forest':1,'green':1,'woods':1,'trees':1,'field':2,'garden':2,'meadow':2,'grass':2,'dark':3,'black':3,'night':3,'shadow':3,'bright':4,'light':4,'sunlight':4,'sunshine':4}
ASPECT=['blue sky','forest','garden','dark','bright']
def finite(weights):
    p=np.asarray(weights,'d');assert np.isfinite(p).all() and p.min()>=0 and p.sum()>0
    return np.searchsorted((p/p.sum()).cumsum(),(np.arange(32)+.5)/32)
def alignment():
    d=STORE/'blossom'
    record=read(d/'summary.json')
    for file in ['ranked.jsonl','alpha.npy']:assert sha((d/file).read_bytes())==record['sha256'][file]
    rows=[json.loads(q) for q in (d/'ranked.jsonl').read_text('utf8').splitlines()]
    raw=np.load(CACHE/'pixels.npy',mmap_mode='r')
    ids=read(CACHE/'rows.json')
    masks=np.load(d/'alpha.npy')
    out={k:[] for k in NAMES}
    for row in rows:
        i=row['index'];m=masks[row['maskIndex']]
        assert row['split']==ids[i]['split']=='train' and sha(raw[i])==row['pixelsSHA'] and sha(m)==row['alphaSHA']
        a=row['cropScale']
        q=np.array([[a,0,95.5-row['cx']*a],[0,a,63.5-row['cy']*a]],'f')
        image=cv2.warpAffine(raw[i],q,(192,128),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
        alpha=cv2.warpAffine(m,q,(192,128),flags=cv2.INTER_LINEAR)
        out[row['category']].append((row,image,alpha))
    return out
def background(arr):
    # Learn scene-color subspaces from photo margins. Fit structured
    # covariance on small continuous low-pass crops, then sample that
    # distribution separately. No flower pixels cross this interface.
    rng=np.random.default_rng(81463)
    corn=np.concatenate([arr[:,y:y+40,x:x+60] for x in (0,132) for y in (0,88)])
    means=corn.mean((1,2));r,g,b=means.T
    light=.3*r+.6*g+.1*b
    density=corn.astype('f').std((1,2)).mean(1)
    energy=np.stack([b-r+.18*light+np.minimum(b-g,25),1.4*g-r-.5*b-abs(light-65)*.65,
      g+.3*r-1.3*b-abs(light-140)*.6,-light+.15*g,light-abs(r-g)-.4*abs(g-b)],1)
    bases=[]
    for k in range(len(ASPECT)):
        donors=np.argsort(-(energy[:,k]-.55*density))[:180]
        a=np.stack([cv2.resize(x,(12,8),interpolation=cv2.INTER_AREA) for x in corn[donors]]).astype('f').reshape(len(donors),-1)
        mu=a.mean(0);u,s,v=np.linalg.svd(a-mu,full_matrices=False)
        coef=(rng.normal(size=(8,42)).clip(-2,2)*s[None,:42]/np.sqrt(len(a)-1))
        z=(mu+coef@v[:42]*1.08).reshape(-1,8,12,3)
        bases.extend([cv2.resize(x,(192,128),interpolation=cv2.INTER_CUBIC).clip(0,255) for x in z])
    return np.stack(bases).astype('f')
def ssd(x,y):
    return np.maximum(0,(x*x).sum(1)[:,None]+(y*y).sum(1)[None,:]-2*x@y.T)
def angular(yy,xx):
    return (np.arctan2(yy,xx)/(2*np.pi)*S+S)%S
def summary(m,ref,part):
    # Shared features after alignment. Preserve center, outer contour,
    # luminance change and chromaticity at approximately 10 pixel spacing.
    image=m[...,:3];alpha=m[...,3:]/255
    x=np.concatenate([(image-100)*alpha,alpha*210],-1)
    coarse=np.stack([cv2.resize(i,(24,16),interpolation=cv2.INTER_AREA) for i in x])
    w=np.maximum(0,np.cos((ref-part)*2*np.pi/S))**5
    return (coarse*np.sqrt(.12+.88*w)[None,:,:,None]).reshape(len(m),-1).astype('f')
def derive(name,source,V,c):
    ids=[u[0]['index'] for u in source]
    standard=np.stack([np.dstack((pic,alpha)) for _,pic,alpha in source]).astype('f')
    n=len(standard)
    assert n>=V
    y,x=np.mgrid[:16,:24].astype('f')
    ref=angular(y-7.5,x-11.5)
    sectors=np.stack([summary(standard,ref,j) for j in range(S)])
    mean=sectors.mean(0)
    dm=ssd(mean,mean)
    # Greedy dispersion initialization is weighted toward trusted alignments.
    weight=1/np.sqrt(1+np.arange(n)*.12)
    chosen=[0]
    while len(chosen)<V:
        p=dm[:,chosen].min(1)*weight;p[chosen]=-1
        chosen.append(int(np.argmax(p)))
    def membership(features):
        cost=ssd(features,features[chosen])
        temp=np.maximum(np.median(cost,axis=1,keepdims=True),1)*.18
        p=np.exp(-(cost-cost.min(1,keepdims=True))/temp)
        return p/p.sum(1,keepdims=True)
    g=membership(mean)
    obs=np.stack([membership(a) for a in sectors],1)
    # Joint two-step masked model on a cycle. First sample even latent
    # states given global appearance, then reveal bridges given both sides.
    even=[]
    for j in range(0,S,2):
        e=g.T@(obs[:,j]*weight[:,None])+.035
        even.append(e/e.sum(1,keepdims=True))
    bridge=np.full((V,V,V),.0005)
    for j in range(1,S,2):
        bridge+=np.einsum('na,nb,nc,n->abc',obs[:,j-1],obs[:,(j+1)%S],obs[:,j],weight)
    root=(g.T@weight)**.4
    # Sector centers use at least three separate source images. No source
    # contributes a complete scene. Alpha and energy are estimated jointly.
    proto=[];coeff=[]
    for j in range(S):
        distance=ssd(sectors[j][chosen],sectors[j])
        reps=[];rows=[]
        for k,dist in enumerate(distance):
            order=np.argsort(dist/(weight+.1))[:3];assert len(set(order))==3
            rows.append([ids[t] for t in order])
            contributors=standard[order]
            a=contributors[...,3]/255.
            w=np.array([.56,.27,.17],'f')[:,None,None]
            joint=(w*a).sum(0)
            pred=(contributors[...,:3]*(w*a)[...,None]).sum(0)/np.maximum(.001,joint)[...,None]
            reps.append(np.dstack((pred,joint)))
        coeff.append(rows);proto.append(reps)
    states=np.array(proto,dtype='f')
    # A collection of pairwise conditional distributions. Each one is
    # queried on at most a sixth of the canvas, selected by the actual
    # six-state draw in the shaper.
    y,x=np.mgrid[:128,:192].astype('f');angle=angular(y-63.5,x-95.5)
    base=np.floor(angle).astype(int);t=(angle-base)[...,None]
    t=.5-.5*np.cos(t*np.pi)
    xx=x.astype(int);yy=y.astype(int)
    a=states[base,:,yy,xx].transpose(2,0,1,3)
    b=states[(base+1)%S,:,yy,xx].transpose(2,0,1,3)
    left,right=np.indices((V,V)).reshape(2,-1)
    blend=(a[left]*(1-t)+b[right]*t).astype('f')
    ink=blend[...,:3]
    opacity=blend[...,3].reshape(-1,64,2,96,2).mean((2,4))
    q=addresses(ink,c)
    q[opacity<.425]=MAX_R
    print(name,'inputs',n,'visible',round(float((q<MAX_R).mean()),3),flush=True)
    return q,np.array(even).transpose(1,0,2),bridge,root,dict(anchors=[ids[j] for j in chosen],pool=ids,sectors=coeff)
def fit(folder,V=8):
    init()
    cv2.setNumThreads(1)
    parent=PH/'proof'
    out=PH/folder;out.mkdir(exist_ok=True,parents=True)
    prior=read(parent/'common.json')
    if parent!=out:
        for k in ['codec.json','decoder.u8','transition.u16','sampler.json','independent.u16','TF-FLOWERS-CREDITS.txt']:shutil.copyfile(parent/k,out/k)
    centers=torch.tensor(np.load(PH/'centers.npy'),device='cuda')
    train,images=dataset()
    assert sha(images)==read(PH/'corpus.json')['source']
    env=addresses(background(images),centers)
    env.tofile(out/'world.u16')
    yy,xx=np.mgrid[:64,:96];directions=np.floor(angular(yy-31.5,xx-47.5)).astype('<u2')
    directions.tofile(out/'direction.u16')
    source=alignment()
    roots=[];evens=[];bridges=[];data=[];sources={}
    for i,k in enumerate(NAMES):
        q,even,bridge,root,src=derive(k,source[k],V,centers)
        data.append(q);sources[k]=src
        roots.append((i*V+finite(root)).tolist())
        evens.extend((i*V+np.apply_along_axis(finite,-1,even)).tolist())
        bridges.extend((i*V+np.apply_along_axis(finite,-1,bridge)).tolist())
    flat=np.stack(data).astype('<u2')
    flat.tofile(out/'clusters.u16')
    select=[(np.arange(32)%24).tolist()]+[(8*i+np.arange(32)%8).tolist() for i in range(len(ASPECT))]
    spec=dict(V=V,S=S,M=len(env),words=WORDS,sky=SKY,atmospheres=ASPECT,background=select,even=evens,bridge=bridges)
    prior.update(ring=spec,globalCounts=[1]*(len(NAMES)*V*V),prompts=['a '+k for k in NAMES.values()],aliases={},root=roots)
    put(out/'prior.json',prior)
    put(out/'components.json',dict(provenance=sources,posterior=sha(flat),worlds=sha(env),direction=sha(directions),training=sha(images),split='train',weights=[.56,.27,.17]))
    print('6 correlated draws and',len(env),'independent settings. Prior hash',sha(flat),flush=True)
if __name__=='__main__':fit(*sys.argv[1:2])
