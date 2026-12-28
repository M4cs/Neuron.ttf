"""CPU-only fixed-tape replay and reconstruction diagnostics for the Varplumes font."""
from bench import *
plan=get(PLAN)
meta=get(ROOT/'trials.json')
records=meta['records']
f=np.load(ROOT/'frames.npz')
R=12480
book=np.fromfile(BASE/'decoder.u8','u1').reshape(-1,16)
small=np.fromfile(OUT/'varjoint50bank/small.u8','u1').reshape(-1,4)
actors=f['actors'];worlds=f['worlds'];fused=f['fused']
mixed=actors>R
def tiles(x):
    shape=x.shape[3:]
    return x.reshape(-1,32,4,48,4,*shape).transpose(0,1,3,2,4,*range(5,5+len(shape))).reshape(-1,32,48,16,*shape)
def undo(x):return x.reshape(-1,32,48,4,4).transpose(0,1,3,2,4).reshape(-1,128,192)
def mask(x):return x.repeat(4,1).repeat(4,2)
def sources():
    rows,heads,_,hp,_=birds.load('train',parts=True)
    yy,xx=np.indices((128,192))
    for r in records:
        a,w,n,s=[r[k] for k in ('actor','world','noun','seed')]
        ref,ink,face=check_target(plan,[a,w,n,s])
        body=plan['people'][a]
        back,front,bp,fp,anchors=plume.render_train(plume.controls(body),parts=True)
        i=next(i for i,row in enumerate(rows) if row['legacyId']==n and row['layout']==r['layout'])
        parts=birds.place(hp[i],*body['anchors']['face'])
        face=face&(front==16)
        eye=face&(parts==3);beak=face&(parts==2)
        visible=np.where(front!=16,fp,np.where(face,0,bp))
        spoke=np.zeros_like(eye);gap=np.zeros_like(eye)
        if r['action']=='cycling':
            for side in ['front','rear']:
                x,y=anchors[side+'Axle'];rr=(xx-2*x)**2+(yy-2*y)**2
                annulus=(rr>=6**2)&(rr<=19**2)
                spoke|=annulus&(visible==plume.PARTS[side+'Wheel'])
                gap|=annulus&~ink
        spoke&=((ref==1)|(ref==12))
        yield dict(ref=ref,ink=ink,face=face,eye=eye,beak=beak,spoke=spoke,gap=gap)
def masks():
    stack=list(sources())
    z={k:np.stack([r[k] for r in stack]) for k in stack[0]}
    ref=z.pop('ref')
    z.update(all=np.ones_like(ref,dtype=bool),mixed=mask(mixed),opaque=mask(actors<R),
             blank=mask(actors==R),eyeDark=z['eye']&(ref<=1),eyeCream=z['eye']&(ref==8),
             lightSpoke=z['spoke']&(ref==12),darkSpoke=z['spoke']&(ref==1))
    for name in ('eye','spoke','ink','face'):
        z[name+'Mixed']=z[name]&z['mixed']
        z[name+'Opaque']=z[name]&z['opaque']
    return ref,z
def tapes():
    m=Sampler(BASE,BASE,trace=False)
    arr=[]
    for r in records:
        line=m.text(r['prompt'],r['seed'])
        assert sha(line.encode())==r['inputSHA']
        arr.append([m.alphabet.index(c) for c in line[:-1].split('|')[1]])
    draw=np.array(arr)
    step=(draw[:,1::2]*m.steps//32).reshape(-1,32,48)
    roll=draw[:,2::2].reshape(-1,32,48)
    def replay(r):
        z=np.full(r.shape,m.mask,dtype=np.int32)
        for t in range(m.steps):
            b=np.pad(m.groups[z],((0,0),(1,1),(1,1)))
            c=b[:,1:-1,:-2]+3*b[:,1:-1,2:]+9*b[:,:-2,1:-1]+27*b[:,2:,1:-1]
            ii=step==t
            z[ii]=m.draw[r[ii],c[ii],roll[ii]]
        return undo(book[z])
    assert np.array_equal(replay(fused),f['native'])
    return replay
def evaluate(ref,z,x,which=slice(None)):
    same=(ref==x)[which]
    return {k:round(100*float(same[v[which]].mean()),4) if v[which].any() else None for k,v in z.items()}
if __name__=='__main__':
    ref,z=masks()
    for name in ('eye','spoke','beak'):
        print(name, np.unique(ref[z[name]],return_counts=True),z[name].sum())
    print(evaluate(ref,z,f['native']))
    print('unique labels',len(np.unique(tiles(ref).reshape(-1,16),axis=0)))
    print('mixed',mixed.sum(),len(np.unique(np.stack((actors[mixed],worlds[mixed]),1),axis=0)))
    tapes()

