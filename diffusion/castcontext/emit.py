"""Lower calibrated reverse scores to finite GSUB choices, draw opaque frozen text, emit both readouts."""
from inputs import np,ROOT,OUT,LAT,HIGH,LOW,EVAL,K,R,T,METHODS,sha,load,save,check,load_npz,params,frozen,readout
from pairfit import PairNet
from denoise import lower
from infer import Sampler
import torch,sys,subprocess,argparse,hashlib
torch.set_num_threads(1)

def panel():
    sys.path.insert(0,str(EVAL))
    from shape import preflight
    rec=preflight()
    assert len(rec)==384
    m=Sampler(HIGH,HIGH,trace=False)
    lines=[m.text(r['prompt'],r['seed']) for r in rec]
    draws=np.array([[m.alphabet.index(c) for c in line[:-1].split('|')[1]] for line in lines],dtype='int16')
    fields=np.stack([m.select(line.split('|')[0],int(draw[0])) for line,draw in zip(lines,draws)])
    s=(draws[:,1::2]*T//32).reshape(fields.shape)
    q=draws[:,2::2].reshape(fields.shape)
    assert fields.max()<R and fields.shape==(384,32,48) and s.max()==7 and q.max()==31
    OUT.mkdir(exist_ok=True)
    save(OUT/'records.json',rec)
    save(OUT/'lines.json',lines)
    info={'records':sha(OUT/'records.json'),'lines':sha(OUT/'lines.json'),'protocol':sha(EVAL/'protocol.json'),
          'sites':int(fields.size),'cases':12,'seeds':32}
    for key,arr in [('fields',fields),('steps',s),('quantiles',q)]:
        info[key]=hashlib.sha256(arr.astype('<u2').tobytes()).hexdigest()
    path=ROOT/'panel.json'
    if path.exists():assert load(path)==info
    else:save(path,info)
    return m,lines,fields,s,q

def folder(name,s):
    if name=='cast':return (LOW,HIGH)[s-1]
    return OUT/(name+('96' if s==1 else ''))

class Context:
    def __init__(self,name,table=None):
        self.name=name
        self.tags,self.group,self.radix,self.k=params(name)
        self.dir=folder(name,2)
        if table is None:
            base=self.dir if not name.startswith('review') else OUT/'posterior-edge9'
            spec=load(base/'pairs.json')
            check(base/'transition.u16',spec['transition'])
            table=np.fromfile(base/'transition.u16',dtype='<u2').reshape(R,self.k**2,32)
        self.table=table
    @classmethod
    @torch.no_grad()
    def train_export(cls,name,d):
        info=load(ROOT/(name+'.json'))
        assert info['steps']==8
        check(ROOT/(name+'.npz'),info['weights'])
        check(ROOT/'dictionary.npz',info['dictionary'])
        check(HIGH/'training.npz',info['training'])
        k=params(name)[-1]
        net=PairNet(d['counts'],k).double().eval()
        hist=torch.tensor(d['counts'],dtype=torch.float64)
        net.prior=(hist/hist.sum(1,keepdim=True)).log()
        weights=load_npz(ROOT/(name+'.npz'))
        for key,param in net.named_parameters():
            param.copy_(torch.from_numpy(weights[key]))
        table=np.empty((R,k*k,32),dtype='<u2')
        slots=torch.arange(k*k)
        pair=torch.stack([slots%k,slots//k],1)
        support=torch.from_numpy(d['support'].astype('int64'))
        for chunk in torch.arange(R).split(64):
            r=chunk.repeat_interleave(k*k)
            score=net(r,pair.repeat(len(chunk),1))
            quant=lower((score/.45).softmax(1),support[r])
            table[chunk.numpy()]=quant.reshape(-1,k*k,32)
        obj=cls(name,table)
        obj.materialize(2)
        return obj
    def materialize(self,s):
        out=folder(self.name,s)
        out.mkdir(parents=True,exist_ok=True)
        trials=out/'transition.u16'
        self.table.tofile(trials)
        extra={}
        if self.name.startswith('review'):
            pin=load(ROOT/'exports.json')[self.name]
            check(self.dir/'review.u16',pin['review'])
            if s==1:(out/'review.u16').write_bytes((self.dir/'review.u16').read_bytes())
            extra={'review':pin['review'],'threshold':pin['threshold']}
        save(out/'pairs.json',dict(**extra,model=self.name,tags=self.tags.tolist(),groups=self.group.tolist(),
            remap=list(range(R)),experts=R,D=self.k,radix=self.radix,
            bins=32,steps=T,temperature=.45,transition=sha(trials)))
    def compile(self,s):
        self.materialize(s)
        bank=[LOW,HIGH][s-1]
        subprocess.run(['node','--max-old-space-size=4800','build.mjs',str(bank),str(bank),str(folder(self.name,s))],
                       cwd=ROOT,check=True)
    def code(self,a,b,c,d):
        h=self.group[0,a+self.radix*b].astype('uint16')
        v=self.group[1,c+self.radix*d].astype('uint16')
        return h+self.k*v
    def run(self,r,step,q):
        z=np.full(r.shape,K,dtype='uint16')
        yield z.copy()
        for t in range(T):
            i,j,k=np.where(step==t)
            b=np.pad(z,[(0,0),(1,1),(1,1)],constant_values=K)
            code=self.code(self.tags[0,b[i,j+1,k]],self.tags[1,b[i,j+1,k+2]],
                           self.tags[2,b[i,j,k+1]],self.tags[3,b[i,j+2,k+1]])
            z[i,j,k]=self.table[r[i,j,k],code,q[i,j,k]]
            yield z.copy()

        if self.name.startswith('review'):
            from refine import revise
            rule=np.fromfile(self.dir/'review.u16','<u2').reshape(R,81)
            yield revise(self,r,z,rule)

def store_images(name,z):
    z.astype('<u2').tofile(OUT/(name+'.u16'))
    assert z.shape==(384,32,48) and z.max()<K
    report=dict(latent=sha(OUT/(name+'.u16')),uniqueTokens=len(np.unique(z)))
    for s,bank in [(1,LOW),(2,HIGH)]:
        frame=readout(bank)[z].transpose(0,1,3,2,4).reshape(-1,64*s,96*s)
        path=OUT/f'{name}-{s}.u8'
        frame.tofile(path)
        report[str(s)]=sha(path)
    print(name,report,flush=True)
    return report
def main(a):
    d=frozen()
    m,lines,r,step,q=panel()
    baseline=np.stack([list(m.sample(line))[-1][0] for line in lines])
    results={'cast':store_images('cast',baseline)}
    for name in METHODS:
        context=Context.train_export(name,d)
        final=list(context.run(r,step,q))[-1]
        row=store_images(name,final)
        row.update(transition=sha(context.dir/'transition.u16'),bytes=context.table.nbytes)
        results[name]=row
        if name in a.compile:
            for s in [2,1]:context.compile(s)
    save(ROOT/'exports.json',results)
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--compile',nargs='*',choices=METHODS,default=[])
    main(cli.parse_args())
