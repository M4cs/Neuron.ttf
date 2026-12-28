"""Frozen split and color/tile controls for the two existing 2x2 dictionaries."""
import os,sys,json,time,hashlib,collections,math
from pathlib import Path
sys.dont_write_bytecode=True
os.environ['CUDA_VISIBLE_DEVICES']=''
for name in ('OMP','MKL','OPENBLAS','NUMEXPR','BLIS'):os.environ[name+'_NUM_THREADS']='1'
import numpy as np
import scipy
from scipy.optimize import linear_sum_assignment
from scipy.spatial import cKDTree
from scipy.spatial.distance import cdist
ROOT=Path('E:/Glyphs/Neuron-Research')
TF=ROOT/'flowers'
PD=ROOT/'pd12/ready'
A=Path(__file__).resolve().parent.parent/'varoptic/out/Photo2'
B=ROOT/'camera/lumen/dictionary'
OUT=ROOT/'profile/ink'
RUN=os.environ.get('NEURON_INK_RUN','')
if RUN:
    import re
    assert re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]*',RUN)
    OUT=OUT/RUN
K=12288;N=6144;W=192;H=128
MODELS=['Photo2','Lumen','contractFixed','contractSearch','nestedFixed','pixelPhoto2','pixelNested','pixelLumen']
GRID=['Photo2','Lumen','contractSearch']
CREDITS=['TF-FLOWERS-CREDITS.txt','COMMONS-CREDITS.txt','LICENSE-Metadata.txt']
def sha(a):return hashlib.sha256(a).hexdigest()
def read(f):return json.loads(f.read_bytes())
def put(f,d):f.write_bytes((json.dumps(d,ensure_ascii=False,sort_keys=True,indent=1,allow_nan=False)+'\n').encode())
def digest(path):
    h=hashlib.sha256()
    with path.open('rb')as f:
        while x:=f.read(2**20):h.update(x)
    return h.hexdigest()
def tables():
    specs=[read(d/'codec.json')for d in (A,B)]
    a,b=[np.asarray(s['palette'],'u1')for s in specs]
    x=np.fromfile(A/'decoder.u8','u1').reshape(K,4)
    y=np.fromfile(B/'decoder.u16','<u2').reshape(K,4)
    assert [len(a),len(b)]==[255,4095]
    assert sha(x)==specs[0]['projection']=='9e94cd988e4400b14f946e73d50a137a62bb49cfff854e2555e1bfc36020f48c'
    assert sha(y)==specs[1]['projection']=='9ea05aa2edebd365f07641c069afb87ff21936bc008feb9bb9e0eae0ab787764'
    for code,palette,s in zip([x,y],[a,b],specs):
        assert s['block']==2 and s['width']==W and s['height']==H and s['codes']==K
        assert len(np.unique(code,axis=0))==K and code.max()<len(palette)
        assert len(np.unique(palette,axis=0))==len(palette)
        assert not np.any(np.all(palette==[53,46,74],axis=1))
    # Restrict Lumen to 255 literal entries without fitting to any photograph.
    # A one-to-one minimum-cost matching to the existing Photo2 palette makes the subset fixed.
    cost=cdist(a,b,'sqeuclidean')
    left,right=linear_sum_assignment(cost)
    assert np.array_equal(left,np.arange(len(a)))
    nested=b[right]
    direct=cost.argmin(axis=0)
    shrink=cdist(nested,b,'sqeuclidean').argmin(axis=0)
    colors=dict(Photo2=a,Lumen=b,nested=nested)
    books=dict(Photo2=a[x],Lumen=b[y],contractSearch=a[direct[y]],nestedFixed=nested[shrink[y]])
    meta={}
    for name,book in books.items():
        code=book.reshape(K,4,3)
        distinct=np.unique(code,axis=0)
        meta[name]=dict(rows=len(book),distinct=len(distinct),solid=int((code==code[:,:1]).all((1,2)).sum()),
             distinctSolids=int((distinct==distinct[:,:1]).all((1,2)).sum()),rgbSHA=sha(book))
    return specs,colors,books,dict(codes=meta,matchInLumen=right.tolist(),nestedPalette=sha(nested),
            paletteRMS=float(np.sqrt(cost[left,right].mean()/3)))
def sources():
    rows=[read(d/'rows.json')for d in (TF,PD)]
    info=[read(d/'index.json')for d in (TF,PD)]
    assert [digest(d/'rows.json')for d in (TF,PD)]==['9e6c4f0dd789aba94621767ee0c8cc3af95e9718ef8c05c9e9fc62df640ad17f','655c062551b40f758d94ed13d2a6c893e9571d29d651ba732a3c633b02c7d045']
    photos=[np.load(p/'pixels.npy',mmap_mode='r')for p in (TF,PD)]
    assert len({r['resized']for q in rows for r in q})==8601
    train=[];held=[]
    for j,(source,group,count,keep)in enumerate([('flowers','owner',3125,527),('commons','group',4264,685)]):
        tr=[r for r in rows[j]if r['split']=='train']
        te=[r for r in rows[j]if r['split']=='test']
        assert len(tr)==count and len(te)==keep and len(rows[j])==count+keep
        assert {r[group]for r in tr}.isdisjoint({r[group]for r in te})
        assert photos[j].shape==(count+keep,H,W,3)and photos[j].dtype=='u1'
        assert sha(photos[j])==info[j]['pixelHash']
        assert all(r['index']==i for i,r in enumerate(rows[j]))
        train+=tr
        for r in te:
            assert sha(photos[j][r['index']])==r['resized']
            if j==1:
                assert r['license']==info[1]['license'] and r['source']=='Wikimedia Commons'
                credit='\t'.join([r['record'],r['tag'],r['source'],r['url'],r['sha256']])
            else:credit=r['credit']
            held.append(dict(source=source,index=r['index'],collection=j,category=r['category'],group=source+'/'+r[group],
                      owner=r.get('owner'),hash=r['resized'],original=r['sha256'],license=r['license'],credit=credit))
    assert len(held)==1212 and len(set(r['group']for r in held))==617
    return train,held,photos
def initialize():
    assert not (OUT/'fixed.json').exists()
    OUT.mkdir(exist_ok=True,parents=True)
    specs,colors,books,meta=tables()
    train,held,photos=sources()
    for n,m in zip([3125,7389],specs):
        assert m['train_count']==n and m['train_sha256']==sha('\n'.join(r['resized']for r in train[:n]).encode())
    for src,dst in zip([TF/'LICENSE.txt',PD/'CREDITS.txt',PD/'LICENSE-Metadata.txt'],CREDITS):
        assert src.read_bytes()==(B/dst).read_bytes()
        (OUT/dst).write_bytes(src.read_bytes())
    for j,name in enumerate(CREDITS[:2]):
        lines=set((OUT/name).read_text('utf8').splitlines())
        assert all(r['credit']in lines for r in held if r['collection']==j)
    put(OUT/'held.json',held)
    compare=dict(n=len(held),metadata=digest(OUT/'held.json'),models=MODELS,dictionary=meta,inputs=[{k:v for k,v in m.items() if k!='palette'}for m in specs],
        sourceFiles={k:digest(p)for k,p in [('A',A/'codec.json'),('B',B/'codec.json'),('tf',TF/'rows.json'),('pd',PD/'rows.json')]},
        credits={n:digest(OUT/n)for n in CREDITS},versions=dict(python=sys.version,scipy=scipy.__version__,numpy=np.__version__),
        encoder='Independent Euclidean nearest per non-overlapping 2x2 RGB block. Exact ties go to the lowest original ID. All 6144 sites per image.',
        controls='Fixed Lumen IDs remapped to original Photo2 colors or 255 literal Lumen colors matched bijectively to Photo2. Re-encode the Photo2 remap. Independent pixel palette limits.',
        metrics='Mean per-photo RGB PSNR, MAE, luma SSIM 7x7, gradient error within and across tiles, strong boundary F1 at 24, high pass RMSE, flat assignments, distinct reproduced colors.',
        groups='Resample whole owner or source groups within source, paired 95% intervals, seed 172821, 4096 replicates.',
        samples='Lowest source pixel SHA-256 per category. No selection by scores.')
    put(OUT/'fixed.json',compare)
    print(len(held),meta['codes'],meta['paletteRMS'],flush=True)
if __name__=='__main__':initialize()
