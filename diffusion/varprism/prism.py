"""Lumen TRAIN-only readout projection. No source writes or changes to the denoiser."""
from pathlib import Path
import math,os,sys,json,hashlib,time,collections,re,shutil,argparse,subprocess
sys.dont_write_bytecode=True
for k in ['OPENBLAS','MKL','NUMEXPR','BLIS','OMP']:os.environ[k+'_NUM_THREADS']='1'
os.environ['CUDA_VISIBLE_DEVICES']=''
import numpy as np
from scipy.spatial import cKDTree
ROOT=Path('E:/Glyphs/Neuron-Research')
BASE=ROOT/'camera/lumen'
TF=ROOT/'flowers'
PD=ROOT/'pd12'
READY=PD/'ready'
MASTER=ROOT/'macro'
OUT=ROOT/'layers'
HERE=Path(__file__).resolve().parent
os.environ['NEURON_STORE']=str(ROOT)
TRAIN=OUT/'readout'
K=12288;H=64;W=96;N=H*W
ALPHA=4095
BOOK='9ea05aa2edebd365f07641c069afb87ff21936bc008feb9bb9e0eae0ab787764'
PALETTE='382231c87a95bf0f634a323b26abc4fecde331054bb59d6ebafbd324af08c875'
CREDITS=['TF-FLOWERS-CREDITS.txt','COMMONS-CREDITS.txt','LICENSE-Metadata.txt']
def sha(x):return hashlib.sha256(x).hexdigest()
def digest(p):
    h=hashlib.sha256()
    with p.open('rb')as f:
        while x:=f.read(1024*1024):h.update(x)
    return h.hexdigest()
def read(p):return json.loads(p.read_bytes())
def put(p,d):p.write_bytes((json.dumps(d,ensure_ascii=False,allow_nan=False,sort_keys=True,indent=1)+'\n').encode())
def items(p):return [json.loads(s)for s in p.read_bytes().splitlines()]
def save(p,rows):p.write_bytes(('\n'.join(json.dumps(s,ensure_ascii=False,allow_nan=False)for s in rows)+'\n').encode())
def label(s):
    if not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_-]*',s):raise ValueError('Use a simple edition identifier')
    return s
if os.environ.get('NEURON_PRISM_RUN'):
    OUT=OUT/'runs'/label(os.environ['NEURON_PRISM_RUN'])
    TRAIN=OUT/'readout'
def loadcode(folder=BASE/'dictionary'):
    meta=read(folder/'codec.json')
    book=np.fromfile(folder/'decoder.u16','<u2').reshape(K,4)
    pal=np.asarray(meta['palette'],'u1')
    assert meta['projection']==sha(book)==BOOK and sha(pal)==PALETTE
    assert len(pal)==ALPHA and int(book.max())<ALPHA and meta['inkBits']==16
    assert meta['width']==192 and meta['height']==128 and meta['block']==2
    return meta,book,pal
def notices(dst,src=BASE/'dictionary'):
    for credit in CREDITS:
        if (dst/credit).exists():assert digest(dst/credit)==digest(src/credit)
        else:shutil.copyfile(src/credit,dst/credit)
def blocks(x,b):return x.reshape(H,b,W,b,3).transpose(0,2,1,3,4).reshape(N,b*b,3)
def render(x,ids):
    b=math.isqrt(x.shape[1])
    return x[ids].reshape(H,W,b,b,3).transpose(0,2,1,3,4).reshape(H*b,W*b,3)
def batches():
    corpus=read(BASE/'corpus.json')
    tokens=np.load(BASE/'tokens.npy',mmap_mode='r',allow_pickle=False)
    assert corpus['split']=='train'and corpus['decoder']==BOOK and corpus['k']==K
    assert tokens.shape==(7389,H,W)and sha(tokens)==corpus['tokens']=='a5a588d0a1feb5986b74d0bf75a113d59affda43cf9ab6c357f7813b1176d4cb'
    srclist=[];frames=[];keys=[];test=[]
    for i,p in enumerate([TF,READY]):
        rows=read(p/'rows.json')
        train=[r for r in rows if r['split']=='train']
        left=[r for r in rows if r['split']!='train']
        group='group' if i else 'owner'
        assert not {r[group]for r in train}&{r[group]for r in left}
        assert len(train)==[3125,4264][i]
        assert all(r['index']==k for k,r in enumerate(rows))
        test.extend([r['resized']for r in left])
        srclist+=train
        keys+=['pd/'+r['record']if i else 'flower/'+str(r['index']) for r in train]
        frames.append(np.load(p/'pixels.npy',mmap_mode='r',allow_pickle=False))
    assert len(srclist)==7389 and keys==corpus['ids']
    assert not set(test)&{r['resized']for r in srclist}
    assert sha('\n'.join(r['resized']for r in srclist).encode())==loadcode()[0]['train_sha256']
    return srclist,frames,tokens
def colorcode(tree,x):
    a=blocks(x,2).reshape(N,12)
    d,idx=tree.query(a,k=2,workers=1)
    same=np.flatnonzero(d[:,0]==d[:,1])
    if len(same):
        tied=tree.query_ball_point(a[same],d[same,0]+1.e-7,workers=1)
        idx[same,0]=[min(group)for group in tied]
    return idx[:,0].reshape(H,W).astype('<u2')
def subgroup(r):
    source='tf/'if 'group'not in r else 'pd/'
    group=r.get('group')or r['owner']
    return source+group,int(int(sha(('prism/v1/'+source+group).encode())[:8],16)%7==0)
def fullcommons(r):
    assert r['split']=='train'and r['source']=='Wikimedia Commons'and r['license']=='https://creativecommons.org/publicdomain/zero/1.0/'
    assert re.fullmatch('[a-f0-9]{32}',r['record'])and re.fullmatch('[a-z]+',r['tag'])
    p=PD/'frames'/r['tag']/r['record']
    meta=read(p.with_suffix('.json'))
    assert all(r[k]==meta[k]for k in ('record','width','height','large','sha256','tag','license'))
    assert meta['resized']==r['source192']
    a=np.fromfile(p.with_suffix('.rgb'),'u1').reshape(128,192,3)
    b=np.fromfile(p.with_suffix('.hi'),'u1').reshape(256,384,3)
    assert sha(a)==meta['resized']and sha(b)==meta['large']
    return a,b
