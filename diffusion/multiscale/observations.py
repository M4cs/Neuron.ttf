"""Fit the large grid from the indexed source designs and procedural scene
distributions. No upsampling of a smaller model's output or coefficients."""
from pathlib import Path
import numpy as np,sys,json,base64,time,hashlib,argparse
from catalog import populate,tools,stages
here=Path(__file__).resolve().parent
D=here.parent
sys.path.insert(0,str(D/'ultra'))
from data import palette_codes
sys.path.insert(0,str(D/'atlas'))
from field import landscape
sys.path.insert(0,str(D/'scenic'))
import fields,supplement
read=lambda f:json.loads(f.read_bytes())
write=lambda f,x:f.write_bytes((json.dumps(x,separators=(',',':'))+'\n').encode())
start=time.perf_counter()
def activate(live,split,W,H):
    objects=read(live/'subjects.json')
    scenes=read(live/'scenes.json')
    raws=read(D/'ultra/corpus/shapes.json')
    raws.update(read(D/'expand/out/extra84.json'))
    raws.update({row['name']:row['shape'] for row in read(D/'expand/out/actions84.json')})
    raws.update({row['name']:row['shape'] for row in tools})
    assert all(key in raws for key in objects[1:])
    examples(live,split,W,H,objects,raws)

def examples(live,split,W,H,objects,raws,offset=0):
    xx=np.arange(W,dtype=np.float32)[None,None,:]+.5-W/2
    yy=np.arange(H,dtype=np.float32)[None,:,None]+.5-H/2
    items=np.lib.format.open_memmap(live/'object-data.npy',mode='w+',dtype=np.uint8,shape=(len(objects),split,H,W))
    for j,name in enumerate(objects):
        if name=='none':
            items[j]=0
            continue
        s,pal,raw=raws[name]
        pixels=np.frombuffer(base64.b64decode(raw),np.uint8).reshape(s,s)
        codes,_=palette_codes(pal,np.bincount(pixels.ravel(),minlength=len(pal)+1)[1:])
        pixels=codes[pixels]
        rng=np.random.default_rng(79071+801*(j+offset))
        def g(sigma):return rng.normal(0,sigma,(split,1,1)).clip(-2.1*sigma,2.1*sigma).astype(np.float32)
        scale=H*.873+g(.36)
        x=xx-g(.14);y=yy-g(.14)
        angle=g(.0042)
        u=np.floor(s/2+(x-angle*y)*s/scale).astype(np.int32)
        v=np.floor(s/2+(y+angle*x)*s/scale).astype(np.int32)
        layer=np.where((u>=0)&(u<s)&(v>=0)&(v<s),pixels[v.clip(0,s-1),u.clip(0,s-1)],0)
        fg=np.pad(layer>0,((0,0),(1,1),(1,1)))
        line=fg[:,:-2,1:-1]|fg[:,2:,1:-1]|fg[:,1:-1,:-2]|fg[:,1:-1,2:]
        items[j]=np.where(layer,layer,line)
        if j%128==0:print('Cases',j,'of',len(objects)-1,round(time.perf_counter()-start,1),flush=True)
    items.flush()
    print('Object observations complete',items.shape,flush=True)
def places(live,num,W,H):
    import stages as action_fields
    assert action_fields.settings==stages
    names=read(live/'scenes.json')
    backdrops(live,num,W,H,names,action_fields)

def backdrops(live,num,W,H,names,action_fields,offset=0):
    sy=np.floor((np.arange(3*H).reshape(H,3)+.5)*108/(H*3)).astype(int)
    sx=np.floor((np.arange(3*W).reshape(W,3)+.5)*192/(W*3)).astype(int)
    X=np.arange(192)[None,:];Y=np.arange(108)[:,None]
    field=np.lib.format.open_memmap(live/'scene-data.npy',mode='w+',dtype=np.uint8,shape=(len(names),num,H,W))
    for j,name in enumerate(names):
        rng=np.random.default_rng(915876+j+offset)
        for i in range(num):
            seed=145912+241*(j+offset)+i
            if name=='paper':
                field[j,i]=np.where(np.arange(H)[:,None]<round(.844*H),6,3)
                continue
            if name in fields.settings or name in supplement.settings or name in action_fields.settings:
                f=action_fields if name in action_fields.settings else supplement if name in supplement.settings else fields
                lab=f.landscape(name,seed)
                sky=f.sky_inks(f.settings[name]['sky'],rng)
                color=np.where(lab==0,sky,f.INKS[lab]).astype(np.uint8)
            else:
                lab=landscape(name,seed)
                color=np.array([6,3,2,2,1,0,7,3,7],np.uint8)[lab]
                sky=np.where(Y<rng.normal(14,1.3),4,np.where(Y<rng.normal(30,1.4),5,6))
                if name not in ('space','moon','underwater','sky','stage','cave','room','library','kitchen','cafe','lab'):
                    r=(X-124-rng.normal(0,1.5))**2+(Y-27-rng.normal(0,1))**2
                    sky=np.where(r<rng.uniform(13,16)**2,7,sky)
                if name in ('space','moon'):sky=np.where(rng.random((108,192))>.994,7,4)
                color=np.where(lab==0,sky,color)
            # A 3×3 vote using each actual sample as a candidate.
            cells=color[sy[:,:,None,None],sx[None,None,:,:]].transpose(0,2,1,3).reshape(-1,9)
            ix=(np.arange(W*H,dtype=np.int32)[:,None]*8+cells)
            votes=np.bincount(ix.ravel(),minlength=W*H*8).reshape(H,W,8)
            field[j,i]=np.where(votes[:,:,7]>=3,7,votes.argmax(2))
        if j%8==0:print('Settings',j,len(names),round(time.perf_counter()-start,1),flush=True)
    field.flush()
    print('Scene observations complete',field.shape,flush=True)
def configure(folder,B,source):
    folder.mkdir(parents=True,exist_ok=True)
    m=populate(folder,source)
    if m['conditions']!=320 or len(m['subjects'])<1983 or len(m['scenes'])<129:
        raise ValueError('Initialize from the full 320-condition release family')
    m.update(w=B*6,h=B*4,model={12:'Neuron XL',16:'Neuron Ultra',24:'Neuron Max'}[B],block=B,channels=2)
    for key in ('baseFeatures','features','sampler','temperatures'):m.pop(key,None)
    write(folder/'spec.json',m)
    n=2*m['w']*m['h']
    data=hashlib.shake_256(b'Neuron / Max / sampler v1').digest(n)
    folder.joinpath('noise.txt').write_bytes(''.join(m['alphabet'][k%16] for k in data).encode())
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('task',choices=['init','objects','scenes','all'])
    p.add_argument('--source',type=Path,default=here/'catalog')
    p.add_argument('--dir',type=Path,default=D/'max/out')
    p.add_argument('--block',type=int,default=24,choices=[12,16,24])
    p.add_argument('--count',type=int,default=144)
    a=p.parse_args()
    start=time.perf_counter()
    if a.task in ('init','all'):configure(a.dir,a.block,a.source)
    m=read(a.dir/'spec.json')
    if a.task in ('objects','all'):activate(a.dir,a.count,m['w'],m['h'])
    if a.task in ('scenes','all'):places(a.dir,a.count,m['w'],m['h'])
