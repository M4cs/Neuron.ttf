"""Lower train-only sampled neighborhood trees to native reverse GSUB passes."""
from castsample import *
from hdtree import Decoder
from infer import Sampler

def export(folder,source,n,ridge=6):
    cfg=get(source/'fit.json')
    assert cfg['train']==15840 and cfg['reverse']==digest(BASE/'transition.u16')
    assert cfg['prior']==get(BASE/'prior.json')['training']
    assert n<=cfg['leaves']
    q=np.zeros((n,P*C),np.int32)
    root=np.arange(n,dtype=np.uint16)
    branches=[]
    def assign(k,line,offset=0):
        kv=np.fromstring(line,sep=' ',dtype=np.int32)[offset:]
        assert kv.size%2==0
        q[k]=0
        q[k,kv[::2]]=kv[1::2]
    with (source/'tree.txt').open(encoding='ascii') as f:
        for k in range(KCAST):
            line=next(f)
            assert int(line.split(' ',1)[0])==k
            assign(k,line,1)
        for i in range(KCAST,n):
            level,src,dest,attr,color=map(int,next(f).split()[:5])
            assert i==dest and src<dest and 0<=attr<len(FEATURES) and 0<=color<C
            root[dest]=root[src]
            branches.append((level,src,dest,attr,color))
            assign(src,next(f));assign(dest,next(f))
    q=q.reshape(n,P,C)
    size=q.sum(axis=2)
    assert (size==size[:,:1]).all() and size.sum()==cfg['train']*128*192*(1+cfg['cleanAndDraws'])
    base=np.fromfile(BASE/'decoder.u8',dtype='u1').reshape(-1,16)[root]
    fallback=np.eye(C,dtype='int32')[base]
    mode=(q*2+(2*ridge+1)*fallback).argmax(-1).astype('u1')
    # Remove predicates with no effect on their subtree and renumber leaves.
    descendants=[[] for _ in range(n)]
    live=np.zeros(n,'bool')
    for level,src,dest,attr,color in reversed(branches):
        if live[dest] or np.any(mode[src]!=mode[dest]):
            live[src]=live[dest]=True
            descendants[dest].append((level,src,dest,attr,color))
    keep=np.r_[np.arange(KCAST),np.where([bool(x) for x in descendants])[0]]
    ids=np.zeros(n,dtype=int)
    ids[keep]=np.arange(len(keep))
    compact=[(l,int(ids[s]),int(ids[t]),a,c) for group in descendants for l,s,t,a,c in group]
    assert len(compact)==len(keep)-KCAST
    mode=mode[keep]
    gates=1+max(i[0] for i in compact)
    context=dict(branches=compact,features=FEATURES,depth=gates)
    folder.mkdir(exist_ok=True,parents=True)
    (folder/'tree.json').write_bytes((json.dumps(context,separators=(',',':'))+'\n').encode())
    mode.tofile(folder/'decoder.u8')
    shutil.copyfile(BASE/'decoder.u8',folder/'reference.u8')
    layers=int((np.diff(np.sort(mode),axis=1)!=0).sum()+len(mode))
    meta=dict(context=digest(folder/'tree.json'),featureCount=len(FEATURES),depth=gates,
              leaves=len(mode),ridge=ridge,initialLeaves=n,blankRows=int((size[:,0]==0).sum()),
              estimatedLayers=layers,width=192,height=128,block=4,codes=len(mode),
              palette=get(BASE/'codec.json')['palette'],latentCodes=KCAST,latentWidth=48,latentHeight=32,
              source=dict(decoder=digest(BASE/'decoder.u8'),ledger=LEDGER,targets=TARGET),
              trainRows=cfg['train'],trainIDsSHA256=cfg['ids'],projection=digest(folder/'decoder.u8'),
              method='post-sampling neighborhood readout',observations=CORNERS,observationStride=16,
              distinctPatches=len(np.unique(mode,axis=0)),fit=digest(source/'fit.json'),base=BASE.name)
    put(folder/'codec.json',meta)
    print(folder.name,'depth',gates,'leaves',len(mode),'layers',layers,'distinct',meta['distinctPatches'],flush=True)
    return meta

def compile_font(out):
    assert get(out/'codec.json')['estimatedLayers']<65535
    subprocess.run(['node','--max-old-space-size=6500','build.mjs',str(BASE),str(BASE),'--layers','--pair','--trace','--projection='+str(out)],cwd=ROOT,check=True)
    p=Sampler(out,out,source=BASE)
    for i,prompt in enumerate(p.meta['prompts']):
        p.test(p.text(prompt,i))
    print('Exact across all nine display stages for',len(p.meta['prompts']),'prompts',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('name',default='refined',nargs='?')
    p.add_argument('--source',default='cast-tree')
    p.add_argument('--ridge',type=int,default=6)
    p.add_argument('--leaves',type=int,default=25000)
    p.add_argument('--compile',action='store_true')
    a=p.parse_args()
    out=OUT/a.name
    export(out,OUT/a.source,a.leaves,a.ridge)
    if a.compile:compile_font(out)
