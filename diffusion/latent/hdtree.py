"""Export and independently run the learned conditional patch classifier."""
from detail import *
from treeinput import FEATURES, features

def export(file,name,n,boost=1.,smooth=0.):
    q=np.zeros((n,P*C),np.int64)
    root=np.arange(n,dtype=np.uint16)
    branches=[]
    def assign(k,line,offset=0):
        kv=np.fromstring(line,sep=' ',dtype=np.int32)[offset:]
        assert kv.size%2==0
        q[k]=0
        q[k,kv[::2]]=kv[1::2]
    with open(file,encoding='ascii') as f:
        for k in range(K):
            line=next(f)
            assert int(line.split(' ',1)[0])==k
            assign(k,line,1)
        for i in range(K,n):
            head=next(f).split()
            level,src,dest,attr,color=map(int,head[:5])
            assert i==dest and src<dest and 0<=attr<len(FEATURES) and 0<=color<C
            root[dest]=root[src]
            branches.append((level,src,dest,attr,color))
            assign(src,next(f));assign(dest,next(f))
    q=q.reshape(n,P,C)
    size=q.sum(axis=2)
    assert (size==size[:,:1]).all() and size.sum()==8201*128*192
    assert size.min()>0
    # Preference for nearest only on ties, unless an explicit ablation states otherwise.
    base=enlarged()[root]
    fallback=np.eye(C,dtype='float64')[base]
    votes=q.astype('float64')
    if smooth:
        prior=np.load(OUT/'counts.npz')['counts'].astype('float64')
        votes+=smooth*(prior/prior.sum(axis=2,keepdims=True))[root]
    mode=(votes*(boost+(1-boost)*fallback)+1.e-6*fallback).argmax(-1)
    gates=1+max(i[0] for i in branches)
    context=dict(branches=branches,features=FEATURES,depth=gates)
    path=OUT/name
    path.mkdir(exist_ok=True,parents=True)
    (path/'tree.json').write_bytes((json.dumps(context,separators=(',',':'))+'\n').encode())
    meta=dict(context=digest(path/'tree.json'),featureCount=len(FEATURES),depth=gates,
              leaves=n,boost=boost,smoothing=smooth,minSupport=int(size.min()),
              estimatedLayers=sum(int(len(np.unique(v))) for v in mode))
    print('Gates',gates,'leaves',n,'layers',meta['estimatedLayers'],'support',size.min())
    ledger=(SOURCE/'rows.jsonl').read_bytes().splitlines()
    train=np.flatnonzero([json.loads(line)['split']=='train' for line in ledger])
    save(name,mode,'greedy Brier and modal gain, categorical neighborhood decisions',train,meta)

class Decoder:
    """Vector reference. Neighbors are read only from the final latent snapshot."""
    def __init__(self,path):
        self.book=np.fromfile(path/'decoder.u8',dtype='u1').reshape(-1,P)
        self.mask=len(self.book)
        self.book=np.vstack([self.book,np.full((1,P),C,dtype='u1')])
        meta=get(path/'codec.json')
        self.k=meta['latentCodes']
        self.evidence=None
        if meta.get('observations'):
            assert digest(path/'reference.u8')==meta['source']['decoder']
            x=np.fromfile(path/'reference.u8',dtype='u1').reshape(self.k,meta['observationStride'])
            self.evidence=np.vstack([x[:,meta['observations']],np.full((1,4),C,'u1')])
        assert digest(path/'tree.json')==meta['context']
        info=get(path/'tree.json')
        assert info['features']==list(map(list,FEATURES))
        idx=np.arange(len(self.book),dtype=np.uint16)
        self.levels=[]
        for d in range(info['depth']):
            attr=np.zeros(len(idx),np.uint8)
            val=np.full(len(idx),255,np.uint8)
            dest=idx.copy()
            for level,src,result,q,c in info['branches']:
                if level!=d:continue
                assert val[src]==255
                attr[src]=q;val[src]=c;dest[src]=result
            self.levels.append((attr,val,dest))
    def classify(self,z):
        z=np.asarray(z,dtype=np.uint16).reshape(-1,32,48)
        fixed=features(z,self.evidence).reshape(-1,len(FEATURES))
        p=np.arange(len(fixed))
        x=np.where(z==self.k,self.mask,z).ravel()
        for attr,answer,yes in self.levels:
            x=np.where(fixed[p,attr[x]]==answer[x],yes[x],x)
        return x.reshape(z.shape)
    def decode(self,z):
        return image(self.classify(z),self.book)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('name')
    p.add_argument('--tree',default='tree.txt')
    p.add_argument('--leaves',type=int,default=13900)
    p.add_argument('--boost',type=float,default=1.)
    p.add_argument('--smooth',type=float,default=0.)
    a=p.parse_args()
    export(OUT/a.tree,a.name,a.leaves,a.boost,a.smooth)
