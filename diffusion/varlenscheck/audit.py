"""Local, CPU-only harness for six-region photo diffusion fonts."""
from pathlib import Path
import argparse,os,sys,json,math,hashlib,collections,time,itertools,re,functools
sys.dont_write_bytecode=True
for k in ('MKL','OMP','BLIS','OPENBLAS','NUMEXPR'):os.environ[k+'_NUM_THREADS']='1'
os.environ['CUDA_VISIBLE_DEVICES']=''
BASE=Path('E:/Glyphs/Neuron-Research')
HOME=BASE/'origin/vista'
HERE=Path(__file__).resolve().parent
os.environ['NEURON_STORE']=str(BASE)
sys.path.insert(0,str(HERE.parent/'varphoto'))
from numerical import Iris
import numpy as np
L=np.array([.299,.587,.114],'f4')
def sha(a):return hashlib.sha256(a).hexdigest()
def digest(p):
    h=hashlib.sha256()
    with p.open('rb')as f:
        while x:=f.read(1024*1024):h.update(x)
    return h.hexdigest()
def read(p):return json.loads(p.read_bytes())
def records(p):return list(map(json.loads,p.read_bytes().splitlines()))
def put(p,d):p.write_bytes((json.dumps(d,sort_keys=True,indent=1,allow_nan=False,ensure_ascii=False)+'\n').encode())
def lines(p,items):p.write_bytes(('\n'.join(json.dumps(x,ensure_ascii=False,allow_nan=False)for x in items)+'\n').encode())
def slug(x):
    if not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9._-]*',x):raise ValueError('Use a simple name')
    return x
def cli():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--model',default='lumen/vista')
    a.add_argument('--run',type=slug)
    a.add_argument('--photos',choices=['ready','focused'],default='ready')
    a.add_argument('--seeds',type=int,default=None)
    a.add_argument('--draws',type=int,choices=[2,3],default=2)
    a.add_argument('--verify',action='store_true')
    args=a.parse_args()
    args.model='/'.join(slug(x)for x in args.model.split('/'))
    args.run=args.run or args.model.split('/')[-1]
    args.out=HOME/args.run
    args.d=BASE/'camera'/args.model
    assert args.out.resolve().parent==HOME.resolve()and (BASE/'camera').resolve() in args.d.resolve().parents
    return args
def stats(x):
    ar=np.asarray(x,'f8')
    return dict(n=len(ar),mean=float(ar.mean()),min=float(ar.min()),p10=float(np.quantile(ar,.1)),median=float(np.median(ar)),p90=float(np.quantile(ar,.9)),max=float(ar.max()))
def pool(x,b):
    h,w,c=x.shape[-3:]
    return x.reshape(*x.shape[:-3],h//b,b,w//b,b,c).mean((-4,-2),dtype='f4')
def normalized(x):
    f=x.reshape(len(x),-1)
    c=f-f.mean(1,keepdims=True)
    return c/np.maximum(np.linalg.norm(c,axis=1,keepdims=True),1e-6)
CREDITS=['TF-FLOWERS-CREDITS.txt','COMMONS-CREDITS.txt','LICENSE-Metadata.txt']
def paths(args):
    tf=BASE/'flowers';pd=BASE/'pd12'/args.photos
    return tf,pd
def sources(args):
    roots=paths(args)
    rows=[];test=[];images=[]
    for j,d in enumerate(roots):
        allrows=read(d/'rows.json')
        grp='group' if j else 'owner'
        train=[r for r in allrows if r['split']=='train']
        other=[r for r in allrows if r['split']!='train']
        assert train and all(r.get(grp)for r in train)
        assert not {r[grp]for r in train}&{r[grp]for r in other}
        test.extend(r['resized']for r in other)
        if j==0:assert len(train)==3125
        if j and args.photos=='ready':assert len(train)==4264
        photos=np.load(d/'pixels.npy',mmap_mode='r',allow_pickle=False)
        assert photos.shape[1:]==(128,192,3)and photos.dtype=='u1'
        images.append(photos)
        for r in train:
            i=r['index']
            assert allrows[i]==r and r['split']=='train'
            if j:
                assert r['source']=='Wikimedia Commons'and r['license']=='https://creativecommons.org/publicdomain/zero/1.0/'
                credit='\t'.join([r['record'],r.get('tag',r['category']),r['source'],r['url'],r['sha256']])
            else:credit=r['credit']
            rows.append(dict(index=i,collection=j,slot=len(rows),category=r['category'],source=r['sha256'],hash=r['resized'],
                    group=str(j)+'/'+str(r[grp]),owner=r.get('owner'),credit=credit,license=r['license'],split='train'))
    assert not set(test)&{r['hash']for r in rows}
    return rows,images
def source(row,images):
    assert row['split']=='train'
    x=images[row['collection']][row['index']]
    assert sha(x)==row['hash']
    return x
def setup(args):
    assert not args.out.exists() or not any(args.out.iterdir()),'Choose a fresh --run'
    tf,pd=paths(args);d=args.d
    config=read(d/'codec.json');comp=read(d/'components.json')
    prior=read(d/'prior.json');m=read(d/'Latent.json')
    book=d/('decoder.u16'if m.get('inkBits')==16 else 'decoder.u8')
    assert config['projection']==prior['decoder']==digest(book)
    rows,_=sources(args)
    train=sha('\n'.join(r['hash']for r in rows).encode())
    if args.photos=='ready':assert train==config['train_sha256']
    assert config['codes']==12288 and m['height']==128 and m['width']==192
    assert len(prior['prompts'])==19 and m['prefix']==8 and prior['ring']['S']==6
    n=comp['n']
    if args.seeds is None:args.seeds=4 if n<=4 else 32
    assert 4<=args.seeds<=32 and (args.model!='lumen/look'or args.seeds<=4)
    files=['Latent.ttf','Latent.json','codec.json','prior.json','sampler.json','components.json','clusters.u16',
           'world.u16','direction.u16','transition.u16',book.name]
    spec=dict(model=args.model,photos=args.photos,run=args.run,modes=n,draws=args.draws,seeds=args.seeds,files={f:digest(d/f)for f in files},
         profile=comp['teacher']['classes'],prompts=prior['prompts'],inkCount=len(config['palette']),sources=len(rows),trainHash=train,
         dictionaryTrain=config['train_sha256'],matchedDictionaryTrain=train==config['train_sha256'],metadata=[digest(p/'rows.json')for p in (tf,pd)],
         credits={},native='Check displayed results, one full input per caption, mode zero and every eighth additional mode at PLAY 16. Check representative intermediates.',
         design='Independent fixed draws crossed with every reachable neutralized mode. Scene digit fixed to 0. Ordinary caption seeds evaluated separately.')
    args.out.mkdir(exist_ok=True,parents=True)
    for path,name in zip([tf/'LICENSE.txt',pd/'CREDITS.txt',pd/'LICENSE-Metadata.txt'],CREDITS):
        data=path.read_bytes()
        if (d/name).is_file()and args.photos=='ready':assert (d/name).read_bytes()==data
        (args.out/name).write_bytes(data)
        spec['credits'][name]=sha(data)
    for j in (0,1):
        all_credits=(args.out/CREDITS[j]).read_text('utf8')
        if j==0:assert all(r['credit']in all_credits for r in rows if r['collection']==0)
        else:
            ids={s.split('\t')[0]for s in all_credits.splitlines()}
            assert all(r['credit'].split('\t')[0]in ids for r in rows if r['collection']==1)
    lines(args.out/'train.jsonl',rows);put(args.out/'audit.json',spec)
    return spec
class Probe:
    def __init__(self,args):
        self.args=args
        spec=self.spec=read(args.out/'audit.json')
        self.m=Iris(spec['model'],False)
        self.labels=spec['profile'];self.prompts=spec['prompts'];self.n=spec['modes'];self.cut=self.m.meta['prefix']
        self.reach=[];self.codes=[];self.captions=[]
        for i,p in enumerate(self.prompts):
            def selectors(caption):
                result={}
                for j in range(32):
                    v=self.m.inspect(caption,[j]+[0]*7)[1]
                    assert v['label']==i
                    result.setdefault(v['style'],j)
                return result
            primary=selectors(p)
            caption=p
            if len(primary)<self.n:
                caption=next(('a '+k for k,label in self.m.b['words'].items()if label==i and k not in self.m.b['sky']))
            mapping=selectors(caption)if caption!=p else primary
            assert sorted(mapping)==list(range(i*self.n,(i+1)*self.n)),(caption,list(mapping))
            self.codes.append([mapping[k]for k in sorted(mapping)])
            self.captions.append(caption)
            self.reach.append(dict(label=self.labels[i],caption=p,reachable=len(primary),modes=sorted(primary),neutral=caption))
        self.checks=0
    @functools.lru_cache(maxsize=512)
    def tape(self,seed):return self.m.text('',int(seed))[1:-1]
    def text(self,r):
        if r['kind']=='natural':return self.m.text(r['prompt'],r['seed'])
        m=self.m;c=self.cut
        prefix=m.alphabet[self.codes[r['classId']][r['mode']]]+self.tape(r['region'])[1:c-1]+m.alphabet[r['sky']]
        tail=self.tape(r['local'])[c:]
        if r.get('order')is not None:tail=''.join(x+y for x,y in zip(self.tape(r['order'])[c::2],tail[1::2]))
        if r.get('roll')is not None:tail=''.join(x+y for x,y in zip(tail[::2],self.tape(r['roll'])[c+1::2]))
        return r['prompt']+'|'+prefix+tail+'.'
    def evaluate(self,r,steps=()):
        text=self.text(r)
        for k,(tokens,idx)in enumerate(self.m.sample(text)):
            if k in steps:
                got=self.m.font.shape(text,k)
                assert np.array_equal(got,idx),(r,k)
                self.checks+=1
        meta=self.m.choices
        x=self.m.palette[idx]
        assert k==16 and meta['label']==r['classId']and x.shape==(128,192,3)
        if r['kind']!='natural':assert meta['style']==r['classId']*self.n+r['mode']
        info=dict(choices=meta,tape=sha(text.encode()),token=sha(tokens),pixels=sha(x),prefix=text.split('|')[1][:8],verified=list(steps))
        return x,info
    def verify(self,r,x,step=16):
        assert r['tape']==sha(self.text(r).encode()) and sha(x)==r['pixels']
        z=self.m.font.shape(self.text(r),step)
        assert np.array_equal(x,self.m.palette[z])
        self.checks+=1
