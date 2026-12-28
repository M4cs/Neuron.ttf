"""Local training-only originality review. No GPU, network, web UI or source writes."""
from pathlib import Path
import sys,os,json,hashlib,re,time,argparse,collections
sys.dont_write_bytecode=True
for v in ('OPENBLAS','OMP','MKL','NUMEXPR','BLIS'):os.environ[v+'_NUM_THREADS']='1'
os.environ['CUDA_VISIBLE_DEVICES']=''
HOME=Path('E:/Glyphs/Neuron-Research')
os.environ['NEURON_STORE']=str(HOME)
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'varphoto'))
from numerical import Iris
import numpy as np
def read(p):return json.loads(p.read_bytes())
def save(p,x):p.write_bytes((json.dumps(x,indent=1,sort_keys=True,allow_nan=False)+'\n').encode())
def sha(a):return hashlib.sha256(a).hexdigest()
def lines(p,records):p.write_bytes(''.join(json.dumps(r,allow_nan=False)+'\n' for r in records).encode())
def rows(p):return list(map(json.loads,p.read_bytes().splitlines()))
def slug(s):
    if not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9._-]*',s):raise ValueError('Use a directory name')
    return s
def options(help):
    p=argparse.ArgumentParser(description=help)
    p.add_argument('--model',type=slug,default='studio')
    p.add_argument('--teacher',type=slug,default='studio1')
    p.add_argument('--out',type=slug,help='Output directory under the research origin folder. Defaults to model name.')
    return p
def dirs(args):
    target=HOME/'origin'/(args.out or args.model)
    model=HOME/'camera'/args.model;teacher=HOME/'camera'/args.teacher
    assert (HOME/'origin').resolve() in target.resolve().parents
    target.mkdir(exist_ok=True,parents=True)
    license=(HOME/'flowers'/'LICENSE.txt').read_bytes()
    assert license==(model/'TF-FLOWERS-CREDITS.txt').read_bytes()
    if (target/'LICENSE.txt').exists():assert (target/'LICENSE.txt').read_bytes()==license
    else:(target/'LICENSE.txt').write_bytes(license)
    modelsha=sha((model/'Latent.ttf').read_bytes())
    comp=read(model/'components.json')
    assert comp['teacher']==read(teacher/'result.json')
    config=dict(model=args.model,fontSha=modelsha,teacher=args.teacher,sourceQuery=comp['teacher'],license=sha(license))
    if (target/'inputs.json').exists():assert read(target/'inputs.json')==config,'Use a new output directory'
    else:save(target/'inputs.json',config)
    return target,model,teacher,comp

def average(x,k):
    if k==1:return x.astype('f4',copy=False)
    h,w,c=x.shape[-3:]
    return x.reshape(*x.shape[:-3],h//k,k,w//k,k,c).mean(axis=(-4,-2),dtype='f4')
def rgbpairs(a,b):
    d=a.astype('f4')-b
    out=dict(changedPixelsPct=100*float((d!=0).any(-1).mean()),mae=float(abs(d).mean()))
    for k in [1,2,8,16]:
        q=average(d,k)
        out['rmse'+str(k)]=float(np.sqrt(np.mean(q*q)))
    return out
def loss_summary(results):
    return {k:dict(mean=float(np.mean([r[k] for r in results])),median=float(np.median([r[k] for r in results])),p10=float(np.quantile([r[k] for r in results],.1)),p90=float(np.quantile([r[k] for r in results],.9)))for k in results[0]}
class Probe:
    def __init__(self,args):
        self.target,self.path,self.teacher,self.info=dirs(args)
        self.model=m=Iris(args.model,trace=False)
        self.labels=m.prior['prompts'];self.S=m.b['S']
        self.cut=int(m.meta['prefix'])
        assert self.cut==self.S+2
        self.classes=self.info['teacher']['classes'];assert len(self.classes)==len(self.labels)
        self.modes=self.info['n']
        self.codes=[]
        for i,p in enumerate(self.labels):
            D={}
            for j in range(32):
                v=m.inspect(p,[j]+[0]*(self.cut-1))[1]
                assert v['label']==i
                D.setdefault(v['style'],j)
            assert len(D)==self.modes
            assert sorted(D)==list(range(i*self.modes,(i+1)*self.modes))
            self.codes.append([D[k] for k in sorted(D)])
        self.u=0;self.hp=0;self.last={}
    def tape(self,seed):return self.model.text('',int(seed))[1:-1]
    def compose(self,cl,group,region=0,tape=0,order=None,roll=None,back=0):
        # Use the first valid global selector for each mode and independent
        # deterministic xorshift draws for regional, reveal and token controls.
        m=self.model;c=self.cut
        a=self.tape(region);b=self.tape(tape)
        if order is not None or roll is not None:
            l=self.tape(order)[c::2] if order is not None else b[c::2]
            r=self.tape(roll)[c+1::2] if roll is not None else b[c+1::2]
            suffix=''.join(x+y for x,y in zip(l,r))
        else:suffix=b[c:]
        head=m.alphabet[self.codes[cl][group]]+a[1:c-1]+m.alphabet[back]
        return self.labels[cl]+'|'+head+suffix+'.'
    def eval(self,t,check=False,trace=False):
        m=self.model
        checks=([0,1,m.steps//2,m.steps] if trace else [m.steps]) if check else []
        for j,(tokens,img) in enumerate(m.sample(t)):
            if j in checks:
                got=m.font.shape(t,j)
                assert np.array_equal(got,img),(t[:30],j,'Native mismatch')
                self.hp+=1
        self.u+=1
        self.last=dict(choices=m.choices,prompt=t.split('|')[0],sha=sha(t.encode()),pixelHash=sha(img),nativeSteps=checks,tokenHash=sha(tokens),prefix=t.split('|')[1][:self.cut])
        return m.palette[img]
