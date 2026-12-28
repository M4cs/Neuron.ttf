"""Image-only rider diagnostics. Frozen training rows and explicit interventions."""
from pathlib import Path
import os,sys,json,hashlib
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):
    os.environ[k]='1'
os.environ['CUDA_VISIBLE_DEVICES']=''
import numpy as np
from scipy import ndimage as ni
ROOT=Path(__file__).resolve().parent
VAR=ROOT.parent
DIFF=VAR.parent
LAT=DIFF/'latent'
DATA=LAT/'detail/vardata/strong10'
sys.path[:0]=[str(DIFF),str(VAR)]
import varcast as vc
from varcast.contact import contact,center
def sha(b):return hashlib.sha256(b).hexdigest()
def get(p):return json.loads(p.read_bytes())
def save(p,obj):p.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf8',newline='\n')
def fingerprint(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        while chunk:=f.read(1048576):h.update(chunk)
    return h.hexdigest()
def pose(r):return tuple(r[k] for k in vc.POSE_VALUES)
POSES={pose(vc.sample_controls(i)):i for i in range(216)}
assert len(POSES)==216
NTRAIN=24
NCAL=5
FIT=ROOT/'fit'
TEST=ROOT/'controls'
ROBOTS=vc.ROBOTS['train']
BIKES=vc.BIKES['train']
PART=vc.PARTS
def render(r):
    return vc.render(r,robot=r['robot'],bike=r['bike'])
def label(r):
    return [ROBOTS.index(r['robot']),BIKES.index(r['bike'])]
def frozen():
    data=get(DATA/'record.json')
    for item in ['rows.jsonl','actor.u8','world.u8']:
        assert data['hashes'][item]==fingerprint(DATA/item)
    source=[]
    for i,b in enumerate((DATA/'rows.jsonl').open('rb')):
        r=json.loads(b)['subject']
        if r.get('source')!='varcast':continue
        assert vc.split_for(r['robot'],r['bike'])=='train'
        t=POSES[pose(r)];assert t<200
        source.append((i,r,t))
    assert len(source)==2304
    groups={'train':[],'calibration':[]}
    for robot,bike in vc.TRAIN_PAIRS:
        pair=[(i,t) for i,r,t in source if r['robot']==robot and r['bike']==bike]
        for key,lo,hi,n in [('train',0,160,NTRAIN),('calibration',160,200,NCAL)]:
            options=[i for i,t in pair if lo<=t<hi]
            assert len(options)>=n
            groups[key].extend(options[:n])
    rows={i:r for i,r,_ in source}
    manifest=dict(schema='rider-1',sources={k:v for k,v in data['hashes'].items() if k!='ids.txt'},split=get(DIFF/'varcast/freeze.json')['plan'],
        robot=ROBOTS,bike=BIKES,indices=groups,heldPoses=list(range(200,216)),heldPairs=vc.HELD_PAIRS,seed=18191,
        recipe='12 training pairs. First 24 rows per pair in source order with pose IDs 0-159 fit the probe. First five in 160-199 set its detection thresholds. All 200-215 are unseen.')
    FIT.mkdir(exist_ok=True)
    mf=FIT/'split.json'
    if mf.exists():assert get(mf)==json.loads(json.dumps(manifest))
    else:save(mf,manifest)
    return rows,groups
def layer(which):
    return np.memmap(DATA/(which+'.u8'),mode='r',dtype='u1').reshape(-1,128,192)
def cut(ink,parts,back,kind,side='near',wheel='front'):
    """Intervene on visible projected labels. No control inputs are sent to the detector."""
    x=ink.copy()
    p=parts.copy()
    hand=parts==PART[side+'Hand'];grip=parts==PART[side+'Grip']
    tires=(parts==PART[wheel+'Tire'])|(parts==PART[wheel+'Hub'])
    if kind=='valid':pass
    elif kind=='empty':p[:]=0;x[:]=16
    else:
        if kind=='hand':mask=hand
        elif kind=='grip':mask=grip
        elif kind=='tire':mask=tires
        elif kind=='gap':mask=grip&ni.binary_dilation(hand,iterations=1)
        elif kind=='move':mask=hand
        else:raise ValueError(kind)
        p[mask]=0;x[mask]=16
        if kind=='move':
            yy,xx=np.where(hand)
            p[yy-14,xx]=PART[side+'Hand'];x[yy-14,xx]=ink[yy,xx]
    return np.where(x==16,back,x).astype('u1'),p
def supervision(p,a):
    y=np.zeros_like(p)
    for j,names in enumerate([['nearHand','farHand'],['nearGrip','farGrip'],['frontTire','rearTire'],['frontHub','rearHub']],1):
        for name in names:y[p==PART[name]]=j
    hit=np.zeros_like(p)
    check=contact(p,a)
    for side in ['near','far']:
        if check[side+'Contact']:
            x,z=center(a[side+'Grip'])
            hit[z-2:z+2,x-2:x+2]=1
    return y,hit
def roughen(x,rng,fraction=.09):
    """Simulate locally miscoded pixels and a few 2×2 copy errors."""
    h,w=x.shape
    y=x.copy()
    yy,xx=np.where(rng.random(x.shape)<fraction)
    y[yy,xx]=x[(yy+rng.integers(-2,3,len(yy)))%h,(xx+rng.integers(-2,3,len(xx)))%w]
    for _ in range(int(h*w*fraction/12)):
        u,v=rng.integers(2,w-4),rng.integers(2,h-4)
        q,p=rng.integers(-2,3,size=2)
        y[v:v+2,u:u+2]=x[v+p:v+p+2,u+q:u+q+2]
    return y
def training(rows,groups):
    bodies=layer('actor');worlds=layer('world')
    rng=np.random.default_rng(18191)
    xtrain=[];ytrain=[];crops=[];labels=[];hits=[]
    for k,idx in enumerate(groups['train']):
        r=rows[idx]
        image,p,a=render(r)
        assert np.array_equal(image,bodies[idx]) and all(contact(p,a).values())
        back=worlds[idx]
        clean,_=cut(image,p,back,'valid')
        for u in (clean,roughen(clean,rng)):
            xtrain.append(u);ytrain.append(label(r))
        for j,kind in enumerate(('valid','valid','hand','grip','move','valid','valid','tire','valid','valid')):
            side=['near','far'][(k+j)%2]
            wheel=['front','rear'][k%2]
            x,seg=cut(image,p,back,kind,side,wheel)
            mask,hit=supervision(seg,a)
            if j<5:pt=a[side+'Grip']
            elif j<8:pt=a[wheel+'Axle']
            elif j==8:pt=a['face']
            else:pt=rng.integers([10,10],[86,54])
            ux,vy=center(pt)
            ux=np.clip(ux-18+rng.integers(-6,7),0,192-36)
            vy=np.clip(vy-14+rng.integers(-4,5),0,128-28)
            sl=np.s_[vy:vy+28,ux:ux+36]
            patch=x[sl]
            if rng.random()<.6:patch=roughen(patch,rng,rng.uniform(.04,.22))
            crops.append(patch);labels.append(mask[sl]);hits.append(hit[sl])
    vc.close()
    return [np.stack(t) for t in (xtrain,ytrain,crops,labels,hits)]
