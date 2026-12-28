"""Compile local statistics of a conditional diffusion teacher into a
new, fully native student. No source frame or caller-supplied class ID.
"""
from ring import *
STYLE=['field','closeup','sky','green','dark','bright','red','yellow','pink','white','wide']
STYLE_WORDS={'field':0,'garden':0,'meadow':0,'fields':0,'bed':0,'macro':1,'close':1,'closeup':1,'single':1,'one':1,'portrait':1,'sky':2,'blue':2,'skyline':2,'forest':3,'grass':3,'leaves':3,'green':3,'trees':3,'woods':3,'dark':4,'black':4,'night':4,'shade':4,'bright':5,'sunlight':5,'sunny':5,'light':5,'red':6,'scarlet':6,'yellow':7,'gold':7,'golden':7,'pink':8,'magenta':8,'roseate':8,'white':9,'ivory':9,'wide':10,'landscape':10,'panorama':10}
def style_scores(photos):
    x=photos.astype('f')/255
    n,h,w,_=x.shape
    r,g,b=x.transpose(3,0,1,2)
    R,G,B=x.mean((1,2)).T
    intensity=np.mean(x,3)
    # Scale and lighting statistics estimated from the training response.
    blossom=np.maximum.reduce([r-g*.85,r-b*.85,r+g+b-2.04])
    y,y0=blossom.mean((1,2)),blossom[:,16:48,24:72].mean((1,2))
    broad=(np.abs(np.diff(intensity,axis=2)).mean((1,2))+np.abs(np.diff(intensity,axis=1)).mean((1,2)))
    avg=intensity.mean((1,2));sky=(b-r*.75-g*.15)[:,:20].mean((1,2))
    white=(np.minimum.reduce((r,g,b))>.7).mean((1,2))
    # More fine contrasts and a broader signal indicate a wide shot.
    field=2*broad+(y-y0)*.8
    return np.stack([field,y0-broad*2,sky,G-R*.6-B*.4,-avg,avg,R-G*.68-B*.32,(R+G)*.5-B,(R+B)*.5-G,white,field-1.2*(y0-y)],1)
def scene_cdfs(photos):
    score=style_scores(photos)
    n=len(photos)
    rows=[np.arange(32)%n]
    for col in score.T:
        selected=np.argsort(-col)[:max(3,n//3)]
        rows.append(selected[np.arange(32)%len(selected)])
    return np.asarray(rows).astype('i4')
def regions(v):
    # Coordinates of the six local appearance variables and the two
    # contributing adjacent nodes for each fine position.
    x=(np.arange(192)+.5)*S/192-.5
    x=x.clip(0,S-1.00001)
    k=np.floor(x).astype(int)
    t=(.5-.5*np.cos((x-k)*np.pi))[None,None,:,None].astype('f')
    direction=np.tile(k[::2],(64,1)).astype('<u2')
    return k,t,direction
def balanced(feat,k):
    # Balanced soft k-means keeps an outlier from becoming a one-example mode.
    n=len(feat)
    first=np.square(feat-feat.mean(0)).mean(1).argmin()
    centers=[first]
    while len(centers)<k:
        d=ssd(feat,feat[centers]).min(1)
        d[centers]=-1
        centers.append(int(np.argmax(d)))
    centroid=feat[centers]
    for step in range(7):
        dis=ssd(feat,centroid)
        t=max(1.e-5,np.median(dis)*max(.067,.24-.03*step))
        z=np.exp((-(dis-dis.min(1,keepdims=True))/t).clip(-24,0)).astype('d')
        for _ in range(32):
            z/=z.sum(0,keepdims=True)
            z/=z.sum(1,keepdims=True)
        z=z/z.sum(0,keepdims=True)
        centroid=z.T@feat
    return z
def learner(batch,k,return_probs=False):
    # Learn a shared low dimensional code from each region's responses,
    # using soft memberships for the two-step coarse diffusion prior.
    n,h,w,c=batch.shape
    x=batch.astype('f')
    coarse=np.stack([cv2.resize(p,(32,22),interpolation=cv2.INTER_AREA) for p in x])
    columns=(np.arange(32)+.5)/32*S-.5
    z=[]
    for j in range(S):
        window=.05+np.exp(-((columns-j)/.70)**2)
        feat=(coarse*window[None,None,:,None]).reshape(n,-1)
        z.append(balanced(feat,k))
    z=np.array(z).transpose(1,0,2)
    # No singleton data stored; each prototype is a learned mean of
    # at least five effective observations under the training budget.
    support=1/(z*z).sum(0)
    assert support.min()>min(4,n/k*.8) and z.max()<.26,(support.min(),z.max())
    probs=z/z.sum(-1,keepdims=True)
    if return_probs:return probs
    bridge=np.full((k,k,k),.05)
    for j in range(1,S,2):
        bridge+=np.einsum('na,nb,nc->abc',probs[:,j-1],probs[:,(j+1)%S],probs[:,j])
    even=probs[:,::2,:].mean(0)
    # Each region regresses a field of patch statistics. The contributions
    # of bordering regions cross-fade in the learned color feature space.
    proj=(z.transpose(1,2,0).reshape(S*k,n).astype('f')@x.reshape(n,-1)).reshape(S,k,h,w,c)
    return proj,even,bridge,float(support.min()),float(z.max())
def large(x):
    out=[]
    for y in x:
        v=cv2.resize(y,(192,128),interpolation=cv2.INTER_CUBIC)
        v=v+.64*(v-cv2.GaussianBlur(v,(0,0),1.5))
        out.append(v.clip(0,255))
    return np.stack(out)
def render(proj,n,k,c,upscale,halo=False):
    # Marginalize all nonlocal appearance factors. Only the adjacent pair
    # that spans a position is consulted when a site is shaped.
    col,t,direction=regions(k)
    a,b=np.indices((k,k)).reshape(2,-1)
    u=upscale(proj.reshape(-1,64,96,3)).reshape(S,k,128,192,3)
    x=np.arange(192)
    l=u[col,:,:,x].transpose(1,2,0,3)
    r=u[col+1,:,:,x].transpose(1,2,0,3)
    pair=l[a]*(1-t)+r[b]*t
    q=addresses(pair,c)
    if halo:
        # The 3 x 3 feature window needs one pixel on the adjacent segment.
        # That adjacent segment shares the endpoint state. For the unseen
        # further state use its local, same-code continuation. The two sites
        # need opposite halos. Never mix data from two distinct branches.
        for u in np.flatnonzero(np.diff(col))+1:
            assert u%2==0 and 4<=u<=188
            block=pair[:,:,u-4:u+4,:].copy()
            buf=np.concatenate([block,block],axis=0)
            buf[:k*k,:,4,:]=block[b*k+b,:,4,:]
            buf[k*k:,:,3,:]=block[a*k+a,:,3,:]
            fixed=addresses(buf,c)
            q[:,:,u//2-1]=fixed[:k*k,:,1]
            q[:,:,u//2]=fixed[k*k:,:,2]
    return q
def fit_studio(source,target,k=4,sr=False,edition="Studio",pack=False,density=0):
    init()
    cv2.setNumThreads(1)
    from collections import Counter
    parent=PH/'proof'
    study=PH/source
    if PROFILE and source.startswith('control-'):study=PH.parent/source[8:]
    out=PH/target;out.mkdir(exist_ok=True,parents=True)
    assert not (out/'frozen.json').exists()
    conf=read(study/'result.json')
    assert conf['classes']==list(NAMES) and not conf['check']
    n=conf['n'];assert n<=32
    prior=read(parent/'common.json')
    files=['codec.json','transition.u16','sampler.json','independent.u16','TF-FLOWERS-CREDITS.txt']
    files+=['decoder.u16','COMMONS-CREDITS.txt','LICENSE-Metadata.txt'] if PROFILE else ['decoder.u8']
    for f in files:shutil.copyfile(parent/f,out/f)
    if conf.get("sources"):
        for f in ("TF-FLOWERS-CREDITS.txt","COMMONS-CREDITS.txt","LICENSE-Metadata.txt"):shutil.copyfile(study/f,out/f)
    m=read(out/'codec.json');m['edition']='Neuron '+edition;put(out/'codec.json',m)
    c=torch.tensor(np.load(PH/'centers.npy'),device='cuda')
    if sr:
        from detailer import load_up
        upscale=load_up()
    else:upscale=large
    means=[];summaries=[];evens=[];bridges=[];data=[]
    batches=np.stack([np.load(study/f'latent{j:03}.npy') for j in range(n)],axis=1)
    byScene=[]
    for index,category in enumerate(NAMES):
        allmeans=batches[index].mean(1)
        byScene.append((scene_cdfs(allmeans)+n*index).tolist())
        for j,batch in enumerate(batches[index]):
            proj,even,bridge,neff,peak=learner(batch,k)
            summaries.append(dict(label=category,group=j,minimumESS=neff,maximumWeight=peak))
            q=render(proj,n,k,c,upscale)
            data.append(q)
            offset=len(evens)*k
            evens.append((offset+np.apply_along_axis(finite,-1,even)).tolist())
            bridges.extend((offset+np.apply_along_axis(finite,-1,bridge)).tolist())
        print(category,'learned from',n*conf['copies'],'unlabelled local perturbations',flush=True)
    flat=np.stack(data).astype('<u2')
    flat.tofile(out/'clusters.u16')
    direction=regions(k)[-1]
    direction.tofile(out/'direction.u16')
    np.zeros((1,64,96),'<u2').tofile(out/'world.u16')
    programs=dict(latents=k*n*len(NAMES),V=k,S=S,M=1,words=WORDS,sky=STYLE_WORDS,atmospheres=STYLE,background=[[0]*32 for _ in range(len(STYLE)+1)],even=evens,bridge=bridges,byScene=byScene)
    if pack or density:programs.update(pack=density or True)
    prior.update(ring=programs,globalCounts=[1]*len(flat.reshape(-1,64,96)),prompts=[('an ' if v[0] in 'aeiou' else 'a ')+v for v in NAMES.values()],aliases={},root=[line[0] for line in byScene])
    put(out/'prior.json',prior)
    put(out/'components.json',dict(teacher=conf,posterior=sha(flat),direction=sha(direction),n=n,k=k,minESS=min(s['minimumESS'] for s in summaries),maxWeight=max(s['maximumWeight'] for s in summaries),records=summaries,upscale='neural' if sr else 'bicubic and unsharp'))
    print('Mean fit',flat.shape,'no IDs at inference, max weight',max(s['maximumWeight'] for s in summaries),flush=True)
if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser()
    ap.add_argument('source');ap.add_argument('target')
    ap.add_argument('--k',type=int,default=4);ap.add_argument('--sr',action='store_true')
    ap.add_argument('--edition',default='Studio')
    ap.add_argument('--pack',action='store_true')
    ap.add_argument('--density',type=int,default=0)
    fit_studio(**vars(ap.parse_args()))
