"""Offline extraction from the released Ultra integer model. No caption suite conditioning."""
import os,sys,time,hashlib,json,csv
from pathlib import Path
HOME=Path(__file__).resolve().parent
sys.path.insert(0,str(HOME.parent/'legacycoverage'))
from common import DIFF,TIER,release,sha,digest,read,save,line,rows,np
from actual import load_ref
BANK=HOME.parent/'latent/detail/unibank'
CODEC=read(BANK/'codec.json')
COLORS=np.array(CODEC['palette'],dtype=np.uint8)
SEEDS=[107,411,812,1547,2801,3661,4377,5903,7214,9001]
SELECT='fox cat frog toad robot rabbit cow penguin owl whale tiger squirrel shark butterfly bee tree rose cactus apple bicycle car motorcycle rocket spaceship guitar piano keyboard house mushroom coffee lantern crown crystal banana dog dinosaur dragon wizard planet sunflower balloon camera fish elephant goat sheep bird bear koala octopus boat hammer'.split()
MODEL=release('hd')
META=read(MODEL/'Neuron.json')
VOC=read(MODEL/'vocab.json')
def resolve(words):
    return [int(VOC['words'][term][0][1:])+1 for term in words]
def family(name):
    # Keep prefixed and portrait variations in the same evaluation fold.
    words=name.split('-')
    bases={'automobile':'car','convertible':'car','ewe':'sheep','honeybee':'bee','toad':'frog','bunny':'rabbit','sauropod':'dinosaur','turtle':'turtle','kitten':'cat','puppy':'dog'}
    for token in ['dog','cat','frog','toad','fox','rabbit','cow','owl','tiger','shark','panda','bear','rabbit','whale','dragon','monkey','horse','chicken','pig','penguin','crab','lobster','crane','duck','eagle','parrot','lion','mouse','car','automobile','convertible','bicycle','motorcycle','plane','boat','rocket','spaceship','guitar','piano','keyboard','violin','balloon','apple','tree','flower','mushroom','squirrel','crown','rose','bear','fish','robot','camera','woman','man','person','girl','boy']:
        if token in words:
            return 'human' if token in ('woman','man','person','girl','boy') else bases.get(token,token)
    stem='-'.join(k for k in words if k not in ('action','open','portrait','blue','red','green','black','white','large','small','brown','yellow','pink','purple','face','golden'))
    return bases.get(stem,stem) or name
def group(name):
    family_name=family(name)
    key=int(digest(('motif-v1/'+family_name).encode())[:8],16)%8
    return family_name,('test_family' if key==0 else 'train')

def channels(rgb):
    # Perceptual distance in OKLab, standard sRGB transfer.
    a=np.array(rgb,np.float32)/255
    a=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
    l=np.cbrt(a@np.array([[.4122214708,.5363325363,.0514459929],[.2119034982,.6806995451,.1073969566],[.0883024619,.2817188376,.6299787005]]).T)
    return l@np.array([[.2104542553,.793617785,-.0040720468],[1.9779984951,-2.428592205,.4505937099],[.0259040371,.7827717662,-.808675766]]).T
def palette():
    rgb=np.array([[list(bytes.fromhex(c)) for c in row.split()] for row in META['ramps']],np.uint8)
    cost=((channels(rgb)[:,:,None]-channels(COLORS)[None,None])**2).sum(-1)
    assigned=cost.argmin(2).astype(np.uint8)
    return np.concatenate([np.full((len(rgb),8),16,np.uint8),assigned],axis=1),cost.min(2)**.5
class Sampler:
    def __init__(self):
        self.r=r=load_ref('hd')
        assert (r.W,r.H,r.T)==(96,64,16) and r.m['bins']==32
        noise=np.stack([r.initial(k) for k in SEEDS])
        self.first=(noise*16//10000).astype(np.uint8)
        self.draw=[]
        for p in r.draws:
            noise=p[noise];self.draw.append((noise*32//10000).astype('i4')*81920)
        self.kernels=[]
        for g in r.table:
            # Cache one small 5-bit CDF grid per denoising step.
            self.kernels.append(np.stack([(g<=val).sum(-1,dtype='u1') for val in range(32)]).ravel())
        self.background=8+(r.activate(len(r.m['subjects']))//4>=5).astype('i4')
    def generate(self,ids):
        r=self.r
        fields=np.stack([r.activate(i) for i in ids]).astype('i4')
        condition=(10*fields+self.background)*256
        shape=(len(ids),len(SEEDS),64,96)
        x=np.broadcast_to(self.first.reshape(1,len(SEEDS),64,96),shape).copy()
        for t in range(16):
            mask=r.m['masks'][t]
            hot=((x&mask)>0).astype(np.uint8)
            y=x.copy()
            y[:,:,:,1:]|=hot[:,:,:,:-1]<<4
            y[:,:,:,:-1]|=hot[:,:,:,1:]<<5
            y[:,:,1:,:]|=hot[:,:,:-1,:]<<6
            y[:,:,:-1,:]|=hot[:,:,1:,:]<<7
            index=self.draw[t][None]+condition[:,None]+y.reshape(len(ids),len(SEEDS),-1)
            x=self.kernels[t][index].reshape(shape)
        return x,fields.astype(np.uint8)
def prepare(folder,ids):
    folder.mkdir(parents=True,exist_ok=True)
    assert len(ids)==len(set(ids))
    selection=[dict(sourceId=i,name=VOC['objects'][i-1],family=group(VOC['objects'][i-1])[0],split=group(VOC['objects'][i-1])[1]) for i in ids]
    plan=dict(items=selection,model=sha(MODEL/'Neuron.ttf'),seeds=SEEDS,reference=sha(DIFF/'engine/reference.py'),codec=sha(BANK/'codec.json'),tape=sha(MODEL/'noise.txt'))
    target=folder/'source.json'
    if target.exists():assert read(target)==plan
    else:save(target,plan)
    start=time.perf_counter()
    s=Sampler()
    print('built',len(ids),round(time.perf_counter()-start,2),flush=True)
    draws=np.memmap(folder/'states.u8',mode='w+',dtype='u1',shape=(len(ids),len(SEEDS),64,96))
    raw=np.memmap(folder/'field.u8',mode='w+',dtype='u1',shape=(len(ids),64,96))
    passed=[]
    for j in range(0,len(ids),16):
        chunk=ids[j:j+16]
        x,field=s.generate(chunk)
        draws[j:j+len(chunk)]=x;raw[j:j+len(chunk)]=field.reshape(-1,64,96)
        if j==0 or j%256==0:
            for k in [0,4,9]:
                val=list(s.r.sample(chunk[0],0,SEEDS[k],framing=0,layout=0))[-1].reshape(64,96)
                assert np.array_equal(x[0,k],val),(j,k,int((x[0,k]!=val).sum()))
                passed.append([chunk[0],SEEDS[k]])
            print('generated',j+len(chunk),round(time.perf_counter()-start,2),flush=True)
    draws.flush();raw.flush()
    save(folder/'sample.json',dict(source=sha(target),states=sha(folder/'states.u8'),field=sha(folder/'field.u8'),parity=passed))
    print('finished',len(ids),round(time.perf_counter()-start,2),flush=True)
if __name__=='__main__':
    if '--all' in sys.argv:prepare(HOME/'raw',list(range(1,len(VOC['objects'])+1)))
    else:prepare(HOME/'quick',resolve(SELECT))
