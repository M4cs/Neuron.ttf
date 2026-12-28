"""Locked first Sky inputs and independent deterministic vectorized reverse process."""
from pathlib import Path
import sys,os,json,hashlib
for x in ('MKL','OMP','OPENBLAS'):os.environ[x+'_NUM_THREADS']='1'
import numpy as np
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'out'
LAT=ROOT.parent/'latent'
D=LAT/'detail'
SOURCE=D/'sky-loop'
BANK=D/'sky8'
DATA=D/'sky'
sys.path.insert(0,str(LAT))
R=3520
T=8
LEVELS=('coarse','fine','style')
STYLE=D/'sky-v'
def folder(i):return (SOURCE/'coarse',SOURCE/'fine',STYLE/'coarse')[i]
STYLE_PINS={
'Sky.ttf':'94987d378d16a4423ef7b4b81851701f232e0171fd287e7ed1b5f15cd677e3c6',
'coarse/transition.u16':'586b9ba331ec496b2daed99ca3d9a3d05345f540fb7484b55dc1514ac1b01d7b',
'coarse/training.npz':'082ca6a0237460c4a8edd9634dd53fa592d1f039aa4d8802fe73df5c3b7457ff',
'coarse/layout.u16':'f396e84d7d05cdd22328c3f15568279a711038a648371967dd6762f880825506'}
def style_preflight():
    for name,digest in STYLE_PINS.items():verify(STYLE/name,digest)
    for name in ['fine/transition.u16','fine/expand.u16','decoder.u8']:verify(STYLE/name,PINS[name])
    assert read(STYLE/'Sky.json')['prompts']==read(SOURCE/'Sky.json')['prompts']
PINS={
  'Sky.ttf':'e73f91bb0ead202499f82e5a76ee0dc89d84aba29b3094be827799772584a690',
  'coarse/transition.u16':'5be1095d5c690cc39951609d0bf59779545e0434c8fb1a06522bf1b66078c86b',
  'fine/transition.u16':'923f7770550f8f1596ebeb43428f88e4c35b80e71d605b3f817106d12ab4da2c',
  'coarse/training.npz':'51098c9c8077f3a94dd4f08f3de7f377ee3de582a6dd4d7a9421dec945b393cd',
  'fine/training.npz':'d3389d0cca05167434d8117b45e87bb4d8bade95657677b0697fcbcab2331613',
  'coarse/layout.u16':'016f11bb73be6bfa6a0c75ac3063e7119b124650f8dcdc0d4de85c6390a6c1ed',
  'fine/expand.u16':'94fbe54945cafe339ff3896deacb1ad5b06e7fff7e02f955f561edaa0e4b858f',
  'decoder.u8':'02d498961bb5a2da3cf61408445eb2337cf9f16e9c45b72a5339b096f2b3cea4'}
def read(path):return json.loads(path.read_bytes())
def save(path,data):path.write_bytes((json.dumps(data,indent=2,sort_keys=True,allow_nan=False)+'\n').encode())
def sha(path):
    with path.open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def verify(path,expected):assert sha(path)==expected,'Changed frozen file '+str(path)
def get(path):
    with np.load(path,allow_pickle=False) as data:return dict(data)
def preflight():
    for name,digest in PINS.items():verify(SOURCE/name,digest)
    verify(BANK/'coarse.u8',read(BANK/'codec.json')['coarse'])
    OUT.mkdir(exist_ok=True)
    return {**PINS,'sky8/coarse.u8':sha(BANK/'coarse.u8')}
def book(i):
    if i==2:i=0
    path=[BANK/'coarse.u8',SOURCE/'decoder.u8'][i]
    b=[8,4][i]
    return np.fromfile(path,'uint8').reshape(-1,b,b)
def expand(z):
    table=np.fromfile(SOURCE/'fine/expand.u16','<u2').reshape(-1,2,2)
    return table[z].transpose(0,1,3,2,4).reshape(-1,32,48)
def image(z,i=1):
    return book(i)[z].transpose(0,1,3,2,4).reshape(-1,128,192)
def neighborhood(z,k):
    p=np.pad(z,[(0,0),(1,1),(1,1)],constant_values=k)
    return p[:,1:-1,:-2],p[:,1:-1,2:],p[:,:-2,1:-1],p[:,2:,1:-1]
def ranks(r,z,support,counts,k):
    table=np.full((len(support),k),-1,'int16')
    rr,yy=np.nonzero(counts)
    table[rr,support[rr,yy]]=yy
    return table[r,z]
def training(i):
    path=folder(i)/'training.npz'
    verify(path,STYLE_PINS['coarse/training.npz'] if i==2 else PINS[LEVELS[i]+'/training.npz'])
    d=get(path)
    assert len(d['z'])==15840 and np.array_equal(d['groups'],np.arange(15840))
    return d
def neutral(i):
    m=read(folder(i)/'prior.json')
    tags=np.tile(np.array(m['classes']+[0],'uint8'),(4,1))
    return tags,np.tile(np.arange(9,dtype='uint8'),(2,1)),3
def codes(i,role):
    if role=='edge':
        d=get(ROOT/(LEVELS[i]+'-edge.npz'))
        return d['tags'],d['pairs'],5
    return neutral(i)
def pair(groups,radix,values):
    a,b,c,d=values
    return groups[0,a+radix*b]+9*groups[1,c+radix*d]
def run(f,tape,table,groups,i):
    k=[4096,12288,4096][i]
    if table.ndim==1:return table[f]
    q=tape[...,1]//2
    if table.shape[1]==1:return table[f,0,q]
    tags,groups,radix=groups
    step=tape[...,0]//4
    z=np.full(f.shape,k,dtype='uint16')
    for n in range(T):
        a,b,c=np.where(step==n)
        padded=np.pad(z,[(0,0),(1,1),(1,1)],constant_values=k)
        context=pair(groups,radix,(
           tags[0,padded[a,b+1,c]],tags[1,padded[a,b+1,c+2]],
           tags[2,padded[a,b,c+1]],tags[3,padded[a,b+2,c+1]]))
        z[a,b,c]=table[f[a,b,c],context,q[a,b,c]]
    return z
def original(i):
    a=np.fromfile(folder(i)/'transition.u16','<u2').reshape(-1,81,32)
    assert np.array_equal(a[:,:,0::2],a[:,:,1::2])
    return a[:,:,0::2].copy()
def run_frozen():
    return get(OUT/'public.npz')
