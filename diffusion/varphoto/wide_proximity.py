"""CPU nearest TRAIN views and shape-diverse candidate selection for the wide font.
Use WideProximity(dataset)(category, uint8_nhwc). Higher scores mean closer.
Run this file as a script for deterministic train-only controls and a private sheet.
"""
import os, json, hashlib, re, time
from pathlib import Path
from collections import defaultdict
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from threadpoolctl import threadpool_limits
if __package__:
    from . import wide_prompts
else:
    import wide_prompts

WIDE=Path(os.environ.get('NEURON_STORE','E:/Glyphs/Neuron-Research'))/'broad'
REVIEW=.77
FLAG=.89
LUMA=np.array([.299,.587,.114],'f4')
PATCH_REVIEW=.91
PATCH_FLAG=.97
H,W=64,96
N=H*W
CX,CY=47.5,31.5

def _sha(x):return hashlib.sha256(x).hexdigest()
def _read(path):return json.loads(path.read_bytes())
def _input(x):
    q=np.asarray(x)
    if q.dtype!=np.uint8 or q.ndim!=4 or q.shape[1:]!=(64,96,3):
        raise ValueError('Expected uint8 [N,64,96,3]')
    return q
def _standard(x):
    x=x-x.mean(-1,keepdims=True)
    return x/np.sqrt(np.maximum(1e-6,(x*x).sum(-1,keepdims=True)))
def _planes(a):
    y=a@LUMA
    b,c,d=[gaussian_filter(y,(0,s,s),mode='reflect',truncate=3)for s in (1.45,4.1,.43)]
    return np.stack([b,b-c,d-b],axis=1)
def _desc(lo,edge):
    return np.concatenate((_standard(lo)*.8,_standard(edge)*.6),-1)
def _grid(step,x0,y0):
    y,x=np.mgrid[y0:H-y0:step,x0:W-x0:step]
    return np.stack((x.ravel()-CX,y.ravel()-CY,np.ones(x.size))).astype('f4')

BASIS=_grid(4,16,11)
FIT=_grid(4,3,3)
TEST=_grid(2,1,1)
FULL=_grid(1,0,0)
UNIT=np.eye(2,3,dtype='f4')
BANK=np.stack([np.array([[s,0,i],[0,s,j]],'f4')for s in (1.,.82,1.20)
               for i in (0.,-6.,6.)for j in (0.,-4.,4.)])
INV=(BASIS[:2]-BANK[:,:,2:])/BANK[:,:1,:1]+np.array([CX,CY],'f4')[None,:,None]
def _indices(grid):return ((grid[1]+CY)*W+(grid[0]+CX)).astype(int)
def _qdesc(planes):
    # Coarse inverse transforms, sampled on a shared interior support.
    n=len(planes)
    coords=np.broadcast_arrays(np.arange(n)[:,None,None],INV[None,:,1,:],INV[None,:,0,:])
    z=np.stack(coords).astype('f4')
    return _desc(*[map_coordinates(planes[:,i],z,order=1,mode='reflect',prefilter=False)for i in range(2)])

def _interpolate(p,M,grid):
    xy=M@grid
    x=xy[:,0]+CX;y=xy[:,1]+CY
    good=(x>=0)&(x<=W-1)&(y>=0)&(y<=H-1)
    a=np.clip(x.astype('i4'),0,W-2);b=np.clip(y.astype('i4'),0,H-2)
    off=np.arange(len(p))[:,None];dx=(x-a).astype('f4');dy=(y-b).astype('f4')
    tl=p[off,b,a];tr=p[off,b,a+1];bl=p[off,b+1,a]
    slopex=tr-tl;slopey=bl-tl;c=p[off,b+1,a+1]-tr-bl+tl
    return tl+dx*slopex+dy*(slopey+dx*c),good,slopex+c*dy,slopey+c*dx

def _register(r,q,M):
    # Bounded five-step affine fit, insensitive to global brightness and gain.
    g=FIT.copy();g[:2]/=32
    goal=q.reshape(len(q),-1)[:,_indices(FIT)]
    m=M.copy()
    for _ in range(5):
        f,v,dx,dy=_interpolate(r,m,FIT)
        weight=v.astype('f4')
        n=np.maximum(1,weight.sum(1,keepdims=True))
        a=(f-(f*weight).sum(1,keepdims=True)/n)*weight
        b=(goal-(goal*weight).sum(1,keepdims=True)/n)*weight
        gain=((a*b).sum(1,keepdims=True)/((a*a).sum(1,keepdims=True)+1e-6)).clip(.5,2.)
        residual=b-a*gain
        j=np.concatenate([g*dx[:,None],g*dy[:,None]],1)*gain[:,None]
        jw=j*(weight/np.maximum(1,np.abs(residual)/20))[:,None]
        h=jw@j.transpose(0,2,1)+np.eye(6,dtype='f4')*40
        delta=np.linalg.solve(h,jw@residual[:,:,None]).reshape(-1,2,3)
        m[:,:,:2]+=np.clip(delta[:,:,:2]/32,-.045,.045)
        m[:,:,2]+=np.clip(delta[:,:,2],-2.2,2.2)
        for k in (0,1):
            m[:,k,k]=np.clip(m[:,k,k],.70,1.32)
            m[:,k,1-k]=np.clip(m[:,k,1-k],-.14,.14)
            m[:,k,2]=np.clip(m[:,k,2],-11+k*3,11-k*3)
    return m
def _measure(r,q,m):
    # Separate coarse shape, mid-scale contrast and fine detail agreements.
    valid=None
    bands=[];texture=[]
    for k in range(3):
        a,v,_,_=_interpolate(r[:,k],m,TEST)
        b=q[:,k].reshape(len(q),-1)[:,_indices(TEST)]
        n=np.maximum(1,v.sum(1,keepdims=True).astype('f4'))
        a=(a-(a*v).sum(1,keepdims=True)/n)*v
        b=(b-(b*v).sum(1,keepdims=True)/n)*v
        aa=(a*a).sum(1);bb=(b*b).sum(1)
        bands.append(np.clip((a*b).sum(1)/np.sqrt(np.maximum(1e-8,aa*bb)),-1,1))
        texture.append(np.sqrt(np.minimum(aa,bb)/n[:,0]))
        valid=v
    overlap=valid.mean(1,dtype='f4')
    score=.32*bands[0]+.40*bands[1]+.28*bands[2]-.20*np.maximum(0,.80-overlap)
    # Single smooth gradients are weak evidence. Keep exact-byte detection separate.
    texture=np.stack(texture,1)
    poor=(texture[:,0]<6)|(texture[:,1]<2)|(texture[:,2]<.8)
    score=np.where(poor,score*.78,score)
    return score,bands[0],bands[1],bands[2],overlap,poor

def _rmse(reference,query,m):
    total=np.zeros(len(m),'f4')
    for c in range(3):
        value,v,_,_=_interpolate(reference[:,:,:,c].astype('f4'),m,FULL)
        delta=value-query[:,:,:,c].reshape(len(m),-1)
        total+=(v*delta*delta).sum(1)
    return np.sqrt(total/(3*np.maximum(1,v.sum(1))))
def _retrieve(ref,ref_desc,ref_id,ref_group,excl,queries,exact,q):
    # The direct candidate survives independently of the three registered matches.
    n=len(q);k=min(len(ref),3)
    a=_qdesc(q)
    sim=(a.reshape(-1,a.shape[-1])@ref_desc.T).reshape(n,len(BANK),len(ref))
    if excl is not None:
        bad=np.array(excl,dtype=object)[:,None]==ref_group[None,:]
        if bad.all(1).any():raise ValueError('No eligible reference left for an excluded group')
        np.copyto(sim,-np.inf,where=bad[:,None,:])
    best=sim.max(1)
    near=np.argpartition(-best,k-1,axis=1)[:,:k]
    bi=np.arange(n)[:,None]
    direct=sim[:,0,:].argmax(1)
    near=np.where(np.isfinite(best[bi,near]),near,direct[:,None])
    view=sim[bi,:,near].argmax(2)
    for i,x in enumerate(queries):
        # Raw byte identity also covers nearly constant images with no texture.
        for candidate in exact.get(_sha(np.ascontiguousarray(x)),()):
            if np.isfinite(best[i,candidate]):
                direct[i]=candidate
                break
    align=_register(ref[near.ravel(),0],np.repeat(q[:,0],k,axis=0),BANK[view.ravel()])
    m=np.concatenate([np.broadcast_to(UNIT,(n,1,2,3)),align.reshape(n,k,2,3)],1)
    slots=np.column_stack((direct,near))
    outputs=_measure(ref[slots.ravel()],np.repeat(q,k+1,axis=0),m.reshape(-1,2,3))
    ranks=outputs[0].reshape(n,k+1)
    exact_hits=np.array([direct[i]in exact.get(_sha(np.ascontiguousarray(x)),())for i,x in enumerate(queries)])
    ranks[exact_hits,0]=1.
    cols=ranks.argmax(1);p=np.arange(n);chosen=slots[p,cols]
    score,shape,band,detail,overlap,poor=[z.reshape(n,k+1)[p,cols]for z in outputs]
    return dict(score=score,shape=shape,band=band,detail=detail,overlap=overlap,lowTexture=poor,
        index=ref_id[chosen],flip=chosen>=len(ref)//2,affine=m[p,cols],exact=exact_hits)

_WINDOWS=np.asarray([(t,l)for t in (0,16,32)for l in (0,16,32,48,64)],'i4')
def _windows(planes):
    # Pool each plane once, then index the regular 8x8 subwindows.
    x=planes[:,:2].reshape(len(planes),2,16,4,24,4).mean((3,5))
    return np.stack([_desc(*x[:,:,t//4:t//4+8,l//4:l//4+8].reshape(len(x),2,64).transpose(1,0,2))
                     for t,l in _WINDOWS])
def _local(queries,refs,descriptors,keys,groups,excluded):
    n=len(queries)
    sim=_windows(queries)@descriptors.transpose(0,2,1)
    if excluded is not None:
        np.copyto(sim,-np.inf,where=np.equal(np.array(excluded,object)[:,None],groups[None,:])[None])
    # Four best window hypotheses per query. Final scores use the 20x20 interior
    # to reduce leakage from pixels across the edge of a pasted region.
    which=sim.argmax(2)
    strength=sim.max(2).T
    j=np.argpartition(-strength,3,axis=1)[:,:4]
    who=which[j,np.arange(n)[:,None]]
    top,left=_WINDOWS[j.ravel()].T
    y=np.arange(6,26)[None,:,None]+top[:,None,None]
    x=np.arange(6,26)[None,None,:]+left[:,None,None]
    a=np.arange(n).repeat(4)[:,None,None];b=who.ravel()[:,None,None]
    score=np.zeros(n*4,'f4');enough=np.ones(n*4,bool)
    for band,(weight,minimum)in enumerate([(.24,9.),(.35,3.),(.41,1.5)]):
        u=queries[a,band,y,x];v=refs[b,band,y,x]
        if band==2:
            for p in (u,v):
                quadrants=p.reshape(-1,2,10,2,10).std((2,4))
                enough&=(quadrants>=1.2).sum((1,2))>=3
        u=u.reshape(len(a),-1);v=v.reshape(len(a),-1)
        enough&=(u.std(1)>minimum)&(v.std(1)>minimum)
        score+=weight*(_standard(u)*_standard(v)).sum(1)
    score=np.where(enough,score,0).reshape(n,4)
    r=np.arange(n);s=score.argmax(1)
    chosen=who[r,s];yy,xx=_WINDOWS[j[r,s]].T
    return dict(local=score[r,s].clip(0.,1.),localIndex=keys[chosen],localFlip=chosen>=len(keys)//2,
                localX=xx,localY=yy)

def _keys(img):
    # Five sparse points nominate possible locations only. Every positive is
    # verified independently by full byte equality on a textured 32-square.
    p=img.astype('u8')
    v=(p[...,0]<<16)+(p[...,1]<<8)+p[...,2]
    base=v[:,:49,:81].copy()
    for dy,dx in [(15,15),(3,12),(11,2),(7,9)]:
        base*=np.uint64(16777619)
        base^=v[:,dy:dy+49,dx:dx+81]
    return base

def _anchor_bank(raw):
    # Reference positions at stride 16 suffice for 32-square exact copies.
    values=[]
    for i in range(0,len(raw),64):
        v=raw[i:i+64]
        values.append(np.stack([_keys(view)[:,::16,::16]for view in (v,v[:,:,::-1])],1).reshape(-1))
    values=np.concatenate(values)
    order=np.argsort(values,kind='stable')
    return values[order],order

def _exact_patches(ref,keys,ids,excluded,frames,results):
    values,order=keys
    result_keys=_keys(frames)
    ix=np.searchsorted(values,result_keys)
    test=values[np.minimum(len(values)-1,ix)]==result_keys
    results['localExact']=np.zeros(len(frames),bool)
    results['localSourceX']=results['localX'].copy()
    results['localSourceY']=results['localY'].copy()
    for n in range(len(frames)):
        if results['exact'][n]:continue
        checked=set();tries=0
        for y,x in zip(*np.nonzero(test[n])):
            key=result_keys[n,y,x];start=ix[n,y,x]
            stop=min(np.searchsorted(values,key,side='right'),start+10)
            for raw in order[start:stop]:
                slot,left=divmod(int(raw),48);flip,pos=divmod(left,24)
                t,l=divmod(pos,6)
                idx=int(ids[slot])
                dy=t*16-int(y);dx=l*16-int(x)
                if excluded is not None and ref.rows[idx]['group']==excluded[n]:continue
                if abs(dy)>32 or abs(dx)>64 or (slot,flip,dy,dx)in checked:continue
                checked.add((slot,flip,dy,dx))
                tries+=1
                if tries>20:break
                source=ref.pixels[idx]
                if flip:source=source[:,::-1]
                if not np.array_equal(frames[n,y:y+16,x:x+16],source[t*16:t*16+16,l*16:l*16+16]):continue
                y0=max(0,-dy);y1=min(H,H-dy)
                x0=max(0,-dx);x1=min(W,W-dx)
                overlap=(frames[n,y0:y1,x0:x1]==source[y0+dy:y1+dy,x0+dx:x1+dx]).all(2)
                integral=np.pad(overlap.cumsum(0,dtype='i4').cumsum(1,dtype='i4'),((1,0),(1,0)))
                match=(integral[32:,32:]+integral[:-32,:-32]-integral[32:,:-32]-integral[:-32,32:])==1024
                if not match.any():continue
                ys,xs=np.nonzero(match)
                for a,b in zip(ys[:20]+y0,xs[:20]+x0):
                    if np.std(frames[n,a:a+32,b:b+32]@LUMA)<4:continue
                    for name,value in dict(localExact=True,local=1.,localIndex=idx,localFlip=bool(flip),
                                           localX=b,localY=a,localSourceX=b+dx,localSourceY=a+dy).items():
                        results[name][n]=value
                    break
                if results['localExact'][n]:break
            if results['localExact'][n]or tries>20:break

class WideProximity:
    def __init__(self,dataset='pilot-data',review=REVIEW,flag=FLAG):
        folder=Path(dataset)
        if not folder.is_absolute():
            if not re.fullmatch(r'[a-z0-9-]+',str(folder)):raise ValueError('Invalid cohort')
            folder=WIDE/folder
        self.folder=folder
        self.review=float(review);self.flag=float(flag)
        if not 0<self.review<=self.flag<=1:raise ValueError('Expected review <= flag within 0 .. 1')
        self.meta=_read(folder/'index.json')
        raw=(folder/'train.json').read_bytes()
        if _sha(raw)!=self.meta['hashes']['train.json']:raise ValueError('Training ledger mismatch')
        self.rows=json.loads(raw)
        self.categories=self.meta['classes']
        _,omit,self.withheld=wide_prompts.describe(self.rows)
        self.excluded=frozenset(omit)
        self._rows=defaultdict(list)
        for i,r in enumerate(self.rows):
            if r['split']!='train':raise ValueError('Non-training row in training array')
            if i not in self.excluded:self._rows[r['category']].append(i)
        # Do not hash the whole training array: combination holdouts are in it.
        self.pixels=_input(np.load(folder/'train.npy',allow_pickle=False,mmap_mode='r'))
        if len(self.rows)!=len(self.pixels) or len(self.rows)!=self.meta['train']:raise ValueError('Unexpected TRAIN shape')
        self._cache=None
    def indices(self,category):
        if not self._rows.get(category):raise KeyError('No eligible TRAIN examples for '+str(category))
        return np.asarray(self._rows[category],dtype=np.int64)
    def _bank(self,category):
        if self._cache is not None and self._cache[0]==category:return self._cache[1]
        self._cache=None
        ids=self.indices(category)
        refs=self.pixels[ids]
        planes=np.empty((len(ids)*2,3,H,W),'f4')
        for i in range(0,len(ids),64):planes[i:min(i+64,len(ids))]=_planes(refs[i:i+64])
        planes[len(ids):]=planes[:len(ids),:,:,::-1]
        points=_indices(BASIS)
        desc=_desc(*[planes[:,q].reshape(len(planes),-1)[:,points]for q in [0,1]])
        keys=np.tile(ids,2)
        groups=np.asarray([self.rows[i]['group']for i in keys],object)
        exact=defaultdict(list)
        for i,r in enumerate(refs):
            exact[_sha(r)].append(i)
            exact[_sha(np.ascontiguousarray(r[:,::-1]))].append(i+len(ids))
        result=(planes,np.ascontiguousarray(desc),keys,groups,exact,_windows(planes),_anchor_bank(refs))
        self._cache=(category,result)
        return result
    def __call__(self,category,frames,*,exclude_groups=None):
        items=_input(frames);n=len(items)
        if not n:raise ValueError('Provide at least one candidate')
        if exclude_groups is not None and len(exclude_groups)!=n:raise ValueError('Expected one excluded group per candidate')
        with threadpool_limits(limits=1,user_api='blas'):
            cache=self._bank(category);blocks=[]
            for i in range(0,n,24):
                chunk=items[i:i+24]
                exclude=exclude_groups[i:i+24]if exclude_groups is not None else None
                bands=_planes(chunk)
                b=_retrieve(*cache[:4],exclude,chunk,cache[4],bands)
                b.update(_local(bands,cache[0],cache[5],cache[2],cache[3],exclude))
                _exact_patches(self,cache[6],cache[2],exclude,chunk,b)
                x=self.pixels[b['index']]
                x[b['flip']]=x[b['flip'],:,::-1]
                b['rmse']=_rmse(x,chunk,b['affine'])
                blocks.append(b)
        result={k:np.concatenate([b[k]for b in blocks])for k in blocks[0]}
        result['inputHash']=np.asarray([_sha(np.ascontiguousarray(x)) for x in items])
        result['localFlag']=result['local']>=PATCH_FLAG
        result['localReview']=result['local']>=PATCH_REVIEW
        result['flag']=result['exact']|(result['score']>=self.flag)|result['localFlag']
        result['review']=result['flag']|(result['score']>=self.review)|result['localReview']
        return result

    def select(self,category,frames,quality,count=32,result=None,*,max_similarity=.86):
        """Rank the eligible pool by independent quality, penalizing structural similarity.
        A shortfall is explicit. The method never reinserts excluded candidates.
        """
        x=_input(frames);quality=np.asarray(quality,dtype='f8')
        if not isinstance(count,(int,np.integer))or count<1 or quality.shape!=(len(x),):
            raise ValueError('Expected a positive count and a quality value per candidate')
        if not 0<max_similarity<=1:raise ValueError('Invalid similarity ceiling')
        record=self(category,x)if result is None else result
        if len(record['score'])!=len(x):raise ValueError('Candidate/result length mismatch')
        if not np.isin(record['index'],self.indices(category)).all():raise ValueError('Wrong category')
        if 'inputHash'in record and any(h!=_sha(np.ascontiguousarray(a)) for a,h in zip(x,record['inputHash'])):
            raise ValueError('Candidate/result ordering mismatch')
        good=np.isfinite(quality)&np.isfinite(record['score'])&~record['review']&~record['flag']
        indices=np.flatnonzero(good)
        if not len(indices):
            return dict(indices=np.array([],dtype=int),eligible=0,shortfall=int(count),requested=int(count),closest=np.empty(0))
        # Mean-subtracted grayscale and band-pass descriptors. The distance of
        # uniform backgrounds has no evidential value. Exclude these independently.
        q=x[indices]
        luma=q@LUMA
        textured=luma.std((1,2))>3.0
        indices=indices[textured];q=q[textured]
        if not len(indices):
            return dict(indices=np.array([],dtype=int),eligible=0,shortfall=int(count),requested=int(count),closest=np.empty(0))
        features=_planes(q)[:,:2].reshape(len(q),2,16,4,24,4).mean((3,5))
        def features_for(a):
            return _desc(a[:,0].reshape(len(q),-1),a[:,1].reshape(len(q),-1))
        f=features_for(features)
        flip=features_for(features[:,:,:,::-1])
        with threadpool_limits(limits=1,user_api='blas'):
            sim=np.maximum(f@f.T,f@flip.T)
        score=quality[indices]
        rank=.5+.5*np.tanh((score-np.median(score))/max(1.e-9,float(np.std(score))))
        rank-=.1*np.clip((record['score'][indices]-.5)/.3,0,1)
        use=[];nearest=[];overlap=np.zeros(len(q));available=np.ones(len(q),bool)
        while available.any()and len(use)<count:
            benefit=rank-.42*np.maximum(0,overlap-.26)/.60
            i=int(np.argmax(np.where(available,benefit,-np.inf)))
            nearest.append(float(overlap[i]));use.append(i)
            overlap=np.maximum(overlap,sim[i])
            available[i]=False;available[overlap>=max_similarity]=False
        return dict(indices=indices[use],eligible=len(indices),requested=int(count),shortfall=int(count-len(use)),
                    closest=np.asarray(nearest),threshold=float(max_similarity))


def _draw(a,scale,angle,x,y):
    rad=np.deg2rad(angle);c,s=scale*np.cos(rad),scale*np.sin(rad)
    mat=np.array([[c,-s,x],[s,c,y]],'f4')
    xy=mat@FULL
    coords=xy[::-1]+np.array([[CY],[CX]],'f4')
    return np.stack([map_coordinates(v,coords,order=1,mode='reflect',prefilter=False)
                     for v in a.astype('f4').transpose(2,0,1)],1).reshape(H,W,3)

def _controls(x,y,index):
    rng=np.random.default_rng(630381+index)
    sign=1 if index%2 else -1
    src=x[:,::-1].astype('f4')
    color=np.array([.78,1.05,.9],'f4')
    offset=np.array([22.,-8.,14.],'f4')
    z=lambda a:np.rint(a).clip(0,255).astype('u1')
    yield 'identity',x
    yield 'mirror',x[:,::-1]
    yield 'recolor',z(src*color+offset)
    yield 'soft',z(gaussian_filter(src,(1.1,1.1,0))+rng.normal(0,3,src.shape))
    crop=_draw(src,.84,0,4*sign,-3*sign)
    yield 'crop',z(crop)
    skew=_draw(src,.88,5*sign,5*sign,3)
    yield 'warped',z(gaussian_filter(skew,(.72,.72,0))*color+offset+rng.normal(0,2,src.shape))
    if y is not None:
        yield 'blend',z(.65*src+.35*y)
        sub=y.copy()
        sub[16:48,32:64]=x[16:48,32:64]
        yield 'local32',sub
        alt=y.copy()
        alt[16:48,32:64]=x[10:42,40:72]
        yield 'shift32',alt

def _groups(ref,category,fold,limit):
    # Split original source groups before selecting one representative or perturbing.
    groups={}
    for idx in ref.indices(category):
        key=ref.rows[idx]['group']
        code=_sha(('wide/proximity/1/'+str(key)).encode())
        if int(code[-1],16)%2==fold:groups.setdefault(code,int(idx))
    return [groups[h] for h in sorted(groups)[:limit]]

def _record(z,j):
    return {k:v[j].tolist()for k,v in z.items()}

def _probe(ref,fold,limit=8):
    logs=[];start=time.perf_counter()
    reserved=set()
    if fold==2:
        reserved={ref.rows[i]['group']for c in ref.categories for k in [0,1]for i in _groups(ref,c,k,8)}
    for c in ref.categories:
        ids=_groups(ref,c,fold,limit)
        if fold==2:
            later=_groups(ref,c,0,limit*5)+_groups(ref,c,1,limit*5)
            ids=[i for i in later if ref.rows[i]['group']not in reserved][:limit]
        if not ids:continue
        allclasses=len(set(ref.rows[i]['group']for i in ref.indices(c)))
        frames=[];info=[];exclude=[]
        for n,i in enumerate(ids):
            group=ref.rows[i]['group'];next_i=ids[(n+1)%len(ids)] if len(ids)>1 else None
            if allclasses>1:
                frames.append(ref.pixels[i]);exclude.append(group)
                info.append(dict(category=c,donor=i,second=None,kind='negative'))
            for kind,pic in _controls(ref.pixels[i],ref.pixels[next_i]if next_i is not None else None,i):
                bg=next_i if kind in ('blend','local32','shift32')else None
                frames.append(pic);exclude.append(ref.rows[bg]['group']if bg is not None else None)
                info.append(dict(category=c,donor=i,second=bg,kind=kind))
        scores=ref(c,np.stack(frames),exclude_groups=exclude)
        for j,d in enumerate(info):
            row=_record(scores,j);source=row['index']
            assert source not in ref.excluded and source in ref.indices(c)
            assert exclude[j] is None or ref.rows[source]['group']!=exclude[j]
            local=row['localIndex']
            assert local not in ref.excluded and local in ref.indices(c)
            assert exclude[j] is None or ref.rows[local]['group']!=exclude[j]
            donor=d['donor']
            d.update(row,recovered=source==donor or (row['localReview']and local==donor),
                trueReview=bool((row['score']>=ref.review and source==donor)or (row['localReview']and local==donor)),
                trueFlag=bool((row['score']>=ref.flag and source==donor)or (row['localFlag']and local==donor)))
        logs.extend(info)
    return logs,time.perf_counter()-start
def _summary(logs):
    summary={}
    for k in sorted({r['kind']for r in logs}):
        vals=[r for r in logs if r['kind']==k]
        summary[k]=dict(n=len(vals),reviewed=sum(r['review']for r in vals),flags=sum(r['flag']for r in vals),
            retrieved=sum(r['recovered']for r in vals),correctReview=sum(r['trueReview']for r in vals),
            correctFlag=sum(r['trueFlag']for r in vals),
            quantiles=np.percentile([r['score']for r in vals],[0,5,50,95,100]).tolist())
    return summary

def _benchmark(ref):
    # 192 anchors + one mirrored, tinted relative each, with each donor group
    # excluded in both orientations. Simulates a pool with duplicate proposals.
    category='cat'
    idx=ref.indices(category)[:192]
    if len(idx)<192:raise ValueError('Need 192 pilot cat references')
    q=np.repeat(ref.pixels[idx],2,axis=0)
    q[1::2]=np.clip(q[1::2,:,::-1].astype('f4')*.92+np.array([8,14,4]),0,255)
    omit=[ref.rows[i]['group']for i in np.repeat(idx,2)]
    quality=np.repeat(np.arange(192,0,-1,dtype='f4'),2)
    start=time.perf_counter()
    result=ref(category,q,exclude_groups=omit)
    end=time.perf_counter()
    selected=ref.select(category,q,quality,count=32,result=result)
    final=time.perf_counter()
    ids=selected['indices'];top=np.argsort(-quality,kind='stable')[:32]
    assert len(ids)==32 and len(np.unique(ids//2))==len(ids)
    assert not result['review'][ids].any()
    rejected=ref.select(category,q[:10],quality[:10],count=5)
    assert rejected['shortfall']==5 and len(rejected['indices'])==0
    return dict(candidates=len(q),eligible=len(idx),bank=len(ref.indices(category)),seconds=end-start,
        selectionSeconds=final-end,sourceGroupsExcluded=True,
        reviewCount=int(result['review'].sum()),uniqueTop32=len(set(top//2)),
        uniqueSelected32=len(set(ids//2)),largestPairSimilarity=float(selected['closest'].max()),
        meanRankBefore=float(quality[top].mean()),meanRankAfter=float(quality[ids].mean()),
        selected=ids.tolist(),noBackfillTest=True)

def _sheet(ref,logs,folder):
    """Local comparison of planted cases. No identifiers are placed in source."""
    import subprocess
    selections=[]
    for kind in ['negative','warped','blend','shift32','soft']:
        block=sorted([r for r in logs if r['kind']==kind],key=lambda r:r['score'])
        row=block[-1] if kind=='negative'else block[0] if kind=='soft'else block[len(block)//2]
        selections.append(row)
    payload=[];credits=set();labels=[]
    for r in selections:
        original=ref.pixels[r['donor']]
        source=ref.pixels[r['second']]if r['second']is not None else None
        frame=original if r['kind']=='negative'else dict(_controls(original,source,r['donor']))[r['kind']]
        assert _sha(np.ascontiguousarray(frame))==r['inputHash']
        src=ref.pixels[r['index']]
        local=ref.pixels[r['localIndex']]
        if r['flip']:src=src[:,::-1]
        if r['localFlip']:local=local[:,::-1]
        payload.extend([frame.tobytes(),src.tobytes(),local.tobytes()])
        labels.append([r['category']+'   /   '+r['kind'],'global   '+format(r['score'],'.3f'),'local   '+format(r['local'],'.3f')])
        credits.update([r['donor'],r['index'],r['localIndex']])
        if r['second']is not None:credits.add(r['second'])
    js=r"""
    const fs=require('fs'),sharp=require('sharp'),{Resvg}=require('@resvg/resvg-js')
    sharp.concurrency(1)
    ;(async()=>{
    const labels=JSON.parse(process.argv[1]),raw=fs.readFileSync(0),out=process.argv[2]
    const doc=['<svg width="924" height="1290" xmlns="http://www.w3.org/2000/svg"><rect width="100%" height="100%" fill="#0d1c21"/>']
    const text=(x,y,v,z,c='#f9f4e8')=>doc.push('<text x="'+x+'" y="'+y+'" font-size="'+z+'" fill="'+c+'" font-family="Arial">'+v+'</text>')
    text(18,31,'Wide teacher    /    Training-only copy controls',26)
    text(18,60,'Highest excluded-group match, median warp, blend and patch controls, then the weakest soft copy.',16,'#99e9c2')
    ;['Control input','Best whole-frame match','Local patch candidate'].forEach((a,i)=>text(18+300*i,95,a,19))
    const images=[]
    for(let i=0;i<5;i++)for(let j=0;j<3;j++){
        const p=(3*i+j)*96*64*3,x=18+300*j,y=109+224*i
        const input=await sharp(raw.subarray(p,p+96*64*3),{raw:{width:96,height:64,channels:3}}).resize(288,192,{kernel:'nearest'}).png().toBuffer()
        images.push({input,left:x,top:y});text(x,y+213,labels[i][j],16)
    }
    text(18,1250,'Scores measure similarity. Low-score candidates are shown for context. Keep this diagnostic private.',15)
    text(18,1273,'TF Flowers CC BY 2.0   ·   PD12M Commons CC0   ·   Records and credit notices accompany this sheet.',14,'#99e9c2')
    doc.push('</svg>')
    const image=new Resvg(doc.join(''),{font:{loadSystemFonts:false,fontFiles:['C:/Windows/Fonts/arial.ttf'],defaultFontFamily:'Arial'}}).render().asPng()
    await sharp(image).composite(images).removeAlpha().png().toFile(out)
    })().catch(x=>{console.error(x);process.exit(1)})
    """
    assert not (folder/'examples.png').exists()
    subprocess.run(['node','-e',js,json.dumps(labels),str(folder/'examples.png')],cwd=Path(__file__).parent,
                   input=b''.join(payload),check=True)
    with (folder/'credits.json').open('x',encoding='utf8')as f:
        json.dump(dict(cases=selections,rows={i:ref.rows[i]for i in sorted(credits)}),f)


def proof(ref,folder,logs,bench):
    import shutil
    folder.mkdir(parents=True,exist_ok=True)
    assert not (folder/'report.json').exists()
    for key in ['COMMONS-CREDITS.txt','TF-FLOWERS-CREDITS.txt','LICENSE-Metadata.txt']:
        src=ref.folder/key
        if not (folder/key).exists():shutil.copyfile(src,folder/key)
        assert _sha(src.read_bytes())==_sha((folder/key).read_bytes())
    assert all(not {r.get('second'),r['donor'],r['localIndex'],r['index']}.intersection(ref.excluded)for r in logs)
    reserved={ref.rows[i]['group']for c in ref.categories for k in [0,1]for i in _groups(ref,c,k,8)}
    seen={ref.rows[r['donor']]['group']for r in logs}
    assert reserved.isdisjoint(seen)
    provenance=ref.folder.parent/'pilot-32/run.json'
    if ref.folder.name=='pilot-data'and provenance.exists():
        assert _read(provenance)['inputs']['extraHoldout']==sorted(ref.excluded)
    _sheet(ref,logs,folder)
    summary=dict(data=ref.folder.name,program=_sha(Path(__file__).read_bytes()),prompts=_sha(Path(wide_prompts.__file__).read_bytes()),
        trainJSON=ref.meta['hashes']['train.json'],train=int(len(ref.rows)),excluded=len(ref.excluded),excludeList=sorted(ref.excluded),
        combos=ref.withheld,eligible=len(ref.rows)-len(ref.excluded),classes=sorted({r['category']for r in logs}),
        evaluationSourceGroups=len(seen),review=ref.review,flag=ref.flag,localReview=PATCH_REVIEW,localFlag=PATCH_FLAG,
        benchmark=bench,metrics=_summary(logs),method='Test transformations are synthetic, starting from TRAIN photographs. Exclude entire recorded source group for negatives. Crop and shifted-patch coordinates are fixed. Thresholds are empirical. Scores are not probabilities.',
        limitations=['Same-category candidates only','No held RGB photos or combination-withheld training rows used',
          'Recorded groups may miss duplicates','Strong deformation, rotations, low detail, heavy blending, off-grid nonexact patches and small fragments may be missed',
          'Approximate top-three image search, top-four local search and capped sparse exact verification',
          'Repeated tests on the same donor are correlated','Diversity benchmark uses planted duplicates and a synthetic quality order'],
        hashes={name:_sha((folder/name).read_bytes())for name in ['examples.png','credits.json','2.json','benchmark.json','COMMONS-CREDITS.txt','TF-FLOWERS-CREDITS.txt','LICENSE-Metadata.txt']})
    with (folder/'report.json').open('x',encoding='utf8')as f:json.dump(summary,f,indent=1,allow_nan=False)
    return summary
def main():
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dataset',default='pilot-data')
    p.add_argument('--out',default='proximity-test')
    p.add_argument('--verify',action='store_true')
    args=p.parse_args()
    if not re.fullmatch(r'proximity-[a-z0-9-]+',args.out):p.error('Choose a new proximity-* directory')
    dest=WIDE/args.out
    s=WideProximity(args.dataset)
    if args.verify:
        receipt=_read(dest/'report.json')
        assert receipt['data']==s.folder.name and receipt['program']==_sha(Path(__file__).read_bytes())
        assert receipt['prompts']==_sha(Path(wide_prompts.__file__).read_bytes())
        assert receipt['excludeList']==sorted(s.excluded)and receipt['trainJSON']==s.meta['hashes']['train.json']
        for file,h in receipt['hashes'].items():assert _sha((dest/file).read_bytes())==h
        logs,_=_probe(s,2)
        frozen=_read(dest/'2.json')
        assert len(logs)==len(frozen)
        for r,t in zip(logs,frozen):
            for k in r:
                if isinstance(r[k],(float,list)):np.testing.assert_allclose(r[k],t[k],rtol=1e-5,atol=1e-5)
                else:assert r[k]==t[k],k
        assert _benchmark(s)['selected']==receipt['benchmark']['selected']
        print('Verified all controls, results and evidence',dest)
        return
    dest.mkdir(exist_ok=False)
    logs,_=_probe(s,2);bench=_benchmark(s)
    for name,body in [('2.json',logs),('benchmark.json',bench)]:
        with (dest/name).open('x',encoding='utf8')as f:json.dump(body,f)
    print(proof(s,dest,logs,bench)['metrics'])
if __name__=='__main__':main()

