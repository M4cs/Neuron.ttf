"""CPU-only, bounded registration screen. Source and all generated artifacts stay local."""
from prism import *
from scipy.ndimage import gaussian_filter,map_coordinates
from threadpoolctl import threadpool_limits
from functools import lru_cache
threadpool_limits(1)
PET=ROOT/'portrait'
TARGET=OUT/'pet'
LUMA=np.array([.299,.587,.114],np.float32)
CLASSES=('cat','dog')
CREDIT=('CREDITS.txt','LICENSE-Metadata.txt')
def loadpets(code):
    d=PET/label(code)
    m=read(d/'inputs.json');rows=m['inputs']
    assert 'train'in m['source'].lower(),m['source']
    data=np.load(d/'raw.npy',allow_pickle=False,mmap_mode='r')
    assert m['order']==digest(PET/'order.json') and len({r['source']for r in rows})==len(rows)
    assert len(rows)==len(data)and data.shape[1:]==(64,96,3)and data.dtype==np.uint8 and sha(data)==m['sha']
    refs={r['record']:r for r in read(PD/'focused/rows.json')if r['split']=='train'}
    credits={line.split('\t')[0]:line for line in (d/CREDIT[0]).read_text(encoding='utf8').splitlines()if '\t'in line}
    out=[]
    for i,row in enumerate(rows):
        r=refs[row['source']]
        assert row['category']==r['category'] in CLASSES and r['split']=='train'
        assert r['group']==row['group']and sha(data[i])==row['hash']
        assert r['sha256']in credits[row['source']]
        out.append(dict(slot=i,source=row['source'],category=row['category'],group=row['group'],usable=bool(row['usable']),
            aligned=row['hash'],original=r['sha256'],url=r['url'],owner=r.get('owner'),index=row['index']))
    return data,out
def prepare(code,run):
    d=PET/label(code);out=TARGET/label(run)
    if out.exists():raise FileExistsError(out)
    data,rows=loadpets(code)
    out.mkdir(exist_ok=False,parents=True)
    for name in CREDIT:shutil.copyfile(d/name,out/name)
    save(out/'sources.jsonl',rows)
    put(out/'audit.json',dict(dataset=code,records=len(rows),raw=sha(data),inputs=digest(d/'inputs.json'),catalog=digest(out/'sources.jsonl'),
       method=digest(HERE/'petmatch.py'),usable={t:sum(r['usable'] and r['category']==t for r in rows)for t in CLASSES},all={t:sum(r['category']==t for r in rows) for t in CLASSES}))
    return out,data,rows

def dist(a):
    x=np.asarray(a,dtype=np.float64)
    return dict(min=float(x.min()),mean=float(x.mean()),median=float(np.median(x)),q95=float(np.percentile(x,95)),max=float(x.max()))

def norm(x):
    x=x-x.mean(-1,keepdims=True)
    return x/np.maximum(1e-5,np.sqrt((x*x).sum(-1,keepdims=True)))

def blur(x,s):
    return gaussian_filter(x,(0,)*(x.ndim-2)+(s,s),mode='reflect')
def descriptor(a,b):
    return np.concatenate((.80*norm(a),.60*norm(a-b)),axis=-1).astype('f4')
CX,CY=47.5,31.5
def grid(n,start=None):
    k=n//2 if start is None else start
    yy,xx=np.mgrid[k:64:n,k:96:n]
    return np.vstack((xx.ravel()-CX,yy.ravel()-CY,np.ones(xx.size))).astype('f4')
def transform(scale=1,angle=0,dx=0,dy=0):
    a=np.deg2rad(angle);c=scale*np.cos(a);s=scale*np.sin(a)
    return np.array([[c,-s,dx],[s,c,dy]],'f4')
def warped(a,M):
    xy=M@grid(1)
    return resample(a,xy)[0].reshape(a.shape)
def resample(a,xy):
    x=xy[0]+CX;y=xy[1]+CY
    mask=(x>=-.001)&(x<=95.001)&(y>=-.001)&(y<=63.001)
    c=np.stack((y,x))
    return np.stack([map_coordinates(a[...,i],c,order=1,mode='reflect',prefilter=False)for i in range(3)],axis=1),mask

BANK=np.stack([transform(s,a,x,y)for s in [1.,.78,1.25]for a in [0.,-6.,6.]
               for x in [0.,-6.,6.,-12.,12.]for y in [0.,-5.,5.]])
Y,X=np.mgrid[11:54:3,15:82:3]
POINT=np.vstack([X.ravel()-CX,Y.ravel()-CY]).astype('f4')
COORD=np.linalg.inv(BANK[:,:,:2])@(POINT-BANK[:,:,2:])
COORD=COORD[:,::-1].transpose(1,0,2)+np.array([CY,CX],dtype='f4')[:,None,None]

def geomdesc(bank):
    out=[]
    for i in range(0,len(bank),48):
        a=bank[i:i+48]@LUMA
        b=blur(a,1.5);d=blur(a,4)
        out.append(np.concatenate([descriptor(b[:,Y,X].reshape(len(a),-1),d[:,Y,X].reshape(len(a),-1)),
                                   descriptor(b[:,Y,95-X].reshape(len(a),-1),d[:,Y,95-X].reshape(len(a),-1))],axis=0))
    return np.concatenate([np.concatenate([np.split(x,2)[j]for x in out])for j in range(2)])
def views(q):
    y=q@LUMA
    sample=lambda s:map_coordinates(blur(y,s),COORD,order=1,mode='reflect',prefilter=False)
    return descriptor(sample(1.5),sample(4))
def direct(bank,queries):
    # Blocked exact whole-image RGB MSE, all raw orientations and rows.
    result=np.empty((len(queries),2*len(bank)),dtype='f8')
    pix=96*64*3
    for j in range(0,len(queries),64):
        q=queries[j:j+64].reshape(-1,pix).astype('f8')
        q2=np.einsum('ij,ij->i',q,q)
        for f in range(2):
            for k in range(0,len(bank),48):
                a=bank[k:k+48,:,::-1 if f else 1,:].reshape(-1,pix).astype('f8')
                score=(np.einsum('ij,ij->i',a,a)[None,:]+q2[:,None]-2*(q@a.T))/pix
                pos=f*len(bank)+k
                result[j:j+len(q),pos:pos+len(a)]=np.sqrt(np.maximum(score,0))
    return result
def align(reference,query,M):
    # Robust inverse-radiance Lucas-Kanade with an affine coordinate model.
    # Points are measured relative to image center. M maps query coordinates
    # to the selected orientation of each training photograph.
    r=reference@LUMA;q=query@LUMA
    B=len(r);rs=np.arange(B)[:,None]
    G=grid(3)
    D=G.copy();D[:2]/=32
    yy=(G[1]+CY).astype(int);xx=(G[0]+CX).astype(int)
    M=M.copy()
    for sig,reps in [(2.6,4),(1.4,3),(.65,3)]:
        a=blur(r,sig)
        b=blur(q,sig)[yy,xx][None,:]
        for _ in range(reps):
            xy=M@G
            x=xy[:,0]+CX;y=xy[:,1]+CY
            keep=(x>=0)&(x<95)&(y>=0)&(y<63)
            l=np.clip(x.astype('i4'),0,94);t=np.clip(y.astype('i4'),0,62)
            u=(x-l).astype('f4');v=(y-t).astype('f4')
            c=a[rs,t,l];dx=a[rs,t,l+1]-c;dy=a[rs,t+1,l]-c;d=a[rs,t+1,l+1]-c-dx-dy
            s=c+u*dx+v*dy+(u*v)*d
            n=keep.sum(1,keepdims=True).astype('f4').clip(min=1)
            mu=(s*keep).sum(1,keepdims=True)/n
            mb=(b*keep).sum(1,keepdims=True)/n
            ds=(s-mu)*keep
            slope=((ds*(b-mb)).sum(1,keepdims=True)/((ds*ds).sum(1,keepdims=True)+1e-4)).clip(.55,1.65)
            err=(b-mb)-slope*(s-mu)
            weight=keep/np.maximum(1,np.abs(err)/24)
            J=np.concatenate((D[None,:,:]*((dx+v*d)*slope)[:,None,:],D[None,:,:]*((dy+u*d)*slope)[:,None,:]),axis=1)
            H=(J*weight[:,None,:])@J.transpose(0,2,1)
            g=(J@(err*weight)[:,:,None])
            H+=np.eye(6,dtype='f4')[None,:,:]*12
            move=np.linalg.solve(H,g).reshape(B,2,3)
            move[:,:,:2]/=32
            M[:,:,:2]+=np.clip(move[:,:,:2],-.055,.055)
            M[:,:,2]+=np.clip(move[:,:,2],-2.5,2.5)
            for ax in (0,1):
                M[:,ax,ax]=np.clip(M[:,ax,ax],.65,1.42)
                M[:,ax,1-ax]=np.clip(M[:,ax,1-ax],-.24,.24)
                M[:,ax,2]=np.clip(M[:,ax,2],-14+ax*2,14-ax*2)
    return M
def measure(ref,q,M,elastic=None):
    B=len(ref);idx=np.arange(B)[:,None]
    xy=M@grid(1)
    if elastic is not None:xy+=elastic@basis(1)
    x=xy[:,0]+CX;y=xy[:,1]+CY
    ok=(x>=-.001)&(x<=95.001)&(y>=-.001)&(y<=63.001)
    n=ok.sum(1).astype('f4').clip(min=1)
    l=np.clip(x.astype('i4'),0,94);t=np.clip(y.astype('i4'),0,62)
    u=np.clip(x-l,0,1).astype('f4')[:,:,None];v=np.clip(y-t,0,1).astype('f4')[:,:,None]
    aligned=((1-u)*ref[idx,t,l]+u*ref[idx,t,l+1])*(1-v)+((1-u)*ref[idx,t+1,l]+u*ref[idx,t+1,l+1])*v
    q=q.reshape(1,-1,3).astype('f4')
    def avg(x):return ((x*ok[:,:,None]).sum(1)/n[:,None])[:,None,:]
    A=avg(aligned);Q=avg(q)
    mult=(avg((aligned-A)*(q-Q))/(avg((aligned-A)**2)+1e-6)).clip(.45,1.9)
    offset=(Q-A*mult).clip(-80,80)
    fitted=(aligned*mult+offset).clip(0,255)
    rmse=np.sqrt(avg((q-fitted)**2).mean((1,2)))
    raw=np.sqrt(avg((q-aligned)**2).mean((1,2)))
    # Erode the score mask by a 2-pixel margin around transformed crop edges.
    inside=(x>=2)&(x<93)&(y>=2)&(y<61)
    ns=inside.sum(1,keepdims=True).astype('f4').clip(min=1)
    def center(z):
        z=z.reshape(len(z),-1)
        return (z-(z*inside).sum(1,keepdims=True)/ns)*inside
    def corr(a,b):
        a=center(a);b=center(b)
        return ((a*b).sum(1)/np.sqrt(np.maximum((a*a).sum(1)*(b*b).sum(1),1e-9))).clip(-1,1)
    a=(fitted@LUMA).reshape(B,64,96)
    b=(q@LUMA).reshape(1,64,96)
    smooth=blur(a,1.4);target=blur(b,1.4)
    coarse=corr(smooth,target)
    edge=corr(smooth-blur(a,4.0),target-blur(b,4.0))
    detail=corr(blur(a,.42)-smooth,blur(b,.42)-target)
    full=corr(a,b)
    frac=n/6144
    area=np.linalg.det(M[:,:,:2])
    sv=np.linalg.svd(M[:,:,:2],compute_uv=False)
    stable=(frac>=.7)&(area*frac>=.45)&(sv[:,0]/sv[:,1]<=1.35)&(sv[:,1]>=.59)&(sv[:,0]<=1.47)
    score=.40*full+.32*edge+.20*detail+.08*coarse-.06*(1-frac)
    score=np.where(stable,score,-2.)
    return [dict(score=float(score[k]),rmse=float(raw[k]),colorRMSE=float(rmse[k]),ncc=float(full[k]),structure=float(coarse[k]),
                  edge=float(edge[k]),detail=float(detail[k]),coverage=float(frac[k]),sourceCoverage=float(min(1,frac[k]*area[k])),
                  matrix=M[k].tolist(),gain=mult[k,0].tolist(),offset=offset[k,0].tolist())for k in range(B)]
def thumbnail(ref,candidate):
    xy=np.asarray(candidate['matrix'],dtype='f4')@grid(1)
    if 'elastic'in candidate:xy+=np.asarray(candidate['elastic'],dtype='f4')@basis(1)
    a,valid=resample(ref.astype('f4'),xy)
    a=a*np.array(candidate['gain'])+np.array(candidate['offset'])
    a[~valid]=[17,25,34]
    return a.clip(0,255).round().astype('u1').reshape(64,96,3)
@lru_cache(maxsize=4)
def basis(stride):
    # Compactly supported displacement on a 6 by 4 control grid.
    G=grid(stride)
    x=(G[0]+CX)/19;y=(G[1]+CY)/21
    a=np.maximum(1-np.abs(np.arange(6)[:,None]-x),0)
    b=np.maximum(1-np.abs(np.arange(4)[:,None]-y),0)
    return (a[None,:,:]*b[:,None,:]).reshape(24,-1).astype('f4')

def local_correction(r,q,candidate):
    # Two rounds of low-resolution, regularized optical flow. At most 2.5 px
    # per axis at each knot. This is a corroborating diagnostic for near cases.
    M=np.asarray(candidate['matrix'],'f4')
    G=grid(2);D=basis(2)
    xy=M@G;delta=np.zeros((2,24),'f4')
    y=q@LUMA
    x=(r.astype('f4')*np.array(candidate['gain'],'f4')+np.array(candidate['offset'],'f4'))@LUMA
    sy=(G[1]+CY).astype('i4');sx=(G[0]+CX).astype('i4')
    for scale in (1.3,.65):
        a=blur(x,scale);b=blur(y,scale)[sy,sx]
        for _ in range(2):
            z=xy+delta@D
            u=z[0]+CX;v=z[1]+CY
            ok=(u>=0)&(u<95)&(v>=0)&(v<63)
            l=np.clip(u.astype('i4'),0,94);t=np.clip(v.astype('i4'),0,62)
            p=(u-l).astype('f4');h=(v-t).astype('f4')
            c=a[t,l];dx=a[t,l+1]-c;dy=a[t+1,l]-c;d=a[t+1,l+1]-c-dx-dy
            s=c+dx*p+dy*h+p*h*d
            J=np.vstack((D*(dx+h*d),D*(dy+p*d)))
            err=b-s;w=ok/np.maximum(1,np.abs(err)/18)
            H=(J*w)@J.T
            lam=max(50.,float(np.mean(H.diagonal()))*.035)
            g=J@(w*err)-lam*delta.ravel()
            move=np.linalg.solve(H+np.eye(48,dtype='f4')*lam,g).reshape(2,24)
            delta=np.clip(delta+np.clip(move,-1.25,1.25),-2.5,2.5)
    option=measure(r[None],q,M[None],delta[None])[0]
    candidate['affineScore']=candidate['score']
    if option['score']>candidate['score']:
        candidate.update(option,elastic=delta.tolist())
    return candidate

def lookup(data,rows,queries,items,keep=4):
    start=time.monotonic();n=len(data)
    assert len(queries)==len(items)and queries.dtype==np.uint8
    raw=direct(data,queries)
    vectors=geomdesc(data)
    group=np.array([r['group']for r in rows]*2)
    flag=np.array([r['usable']for r in rows]*2)
    def ref(i):return data[i%n,:,::-1]if i>=n else data[i]
    def entry(i):return dict(slot=int(i%n),flip=bool(i>=n),category=rows[i%n]['category'],usable=bool(flag[i]))
    print('Indexed',n,'sources and mirrors',len(queries),'queries',round(time.monotonic()-start,2),'s',flush=True)
    for j,(query,item)in enumerate(zip(queries,items)):
        desc=views(query)@vectors.T
        idx=desc.argmax(0)
        score=desc[idx,np.arange(n*2)]
        allowed=group!=item.get('exclude','')
        routes=[];starts=[];groups=[]
        for name,use in [('usable',True),('other',False)]:
            mask=allowed&(flag==use)
            if not mask.any():continue
            chosen=np.flatnonzero(mask)
            i=int(chosen[raw[j,chosen].argmin()])
            best=int(chosen[score[chosen].argmax()])
            item[name]=dict(rgb=dict(**entry(i),rmse=float(raw[j,i])),coarse=dict(**entry(best),cosine=float(score[best])))
            ranked=chosen[np.argsort(-score[chosen],kind='stable')[:keep]]
            for ix in ranked:
                routes.append(ix);starts.append(BANK[idx[ix]]);groups.append(name)
            if i not in ranked or idx[i]!=0:
                routes.append(i);starts.append(BANK[0]);groups.append(name)
        r=np.stack([ref(i)for i in routes])
        initial=np.stack(starts)
        refined=align(r,query,initial)
        # A fixed identity fallback keeps full overlap even on poor matches.
        winner=measure(np.concatenate((r,r)),query,np.concatenate((refined,initial)))
        for name in set(groups):
            ix=max([i for i,g in enumerate(groups*2)if g==name],key=lambda i:winner[i]['score'])
            if winner[ix]['score']<=-2:
                i=groups.index(name)
                winner[ix]=measure(r[i:i+1],query,BANK[:1])[0];ix0=i
            else:ix0=ix%len(groups)
            candidate=dict(**entry(routes[ix0]),**winner[ix])
            if .59<candidate['score']<.985:
                candidate=local_correction(ref(routes[ix0]),query,candidate)
            else:candidate['affineScore']=candidate['score']
            item[name]['registered']=candidate
        candidates=[item[k]for k in ['usable','other']if k in item]
        item['rgb']=min([c['rgb']for c in candidates],key=lambda d:d['rmse'])
        item['registered']=max([c['registered']for c in candidates],key=lambda d:d['score'])
        item['exact']=item['rgb']['rmse']==0
        item['hash']=sha(query)
        if j%32==31:print('matched',j+1,round(time.monotonic()-start,1),'s',flush=True)
    return items
