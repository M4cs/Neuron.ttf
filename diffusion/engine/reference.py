"""Independent numerical inference from the binary network parameters and
shared quantized reverse kernel. All sampling is integer math.
"""
from pathlib import Path
import json,numpy as np,os
root=Path(os.environ.get('NEURON_MODEL') or Path(__file__).resolve().parents[1]/'xl'/'out').resolve()
voc=json.loads((root/'vocab.json').read_bytes())
m=json.loads((root/'spec.json').read_bytes())
W,H=m['w'],m['h']
B=m['block']
T=m['steps']
N=W*H
def perm(k,seed):
    p=np.arange(k)
    for i in reversed(range(1,k)):
        seed=(1664525*seed+1013904223)&0xffffffff
        j=(seed*(i+1))>>32
        p[i],p[j]=p[j],p[i]
    return p
hi=perm(100,310705);lo=perm(100,192708)
init=perm(10000,871361)
draws=[perm(10000,554231+761*i) for i in range(T)]
p=np.arange(N)
blk=p//(B*W)*(W//B)+(p%W)//B
xy=(p//W%B)*B+p%B
e=np.unpackbits(np.fromfile(root/'learned.bin',np.uint8),bitorder='little').reshape(-1,m['features'])
w=np.fromfile(root/'matrix.i8',np.int8).reshape(m['features'],-1)
b=np.fromfile(root/'bias.i16',np.int16)
table=np.fromfile(root/'reverse.u8',np.uint8).reshape(T,m['conditions'],m['stencils'],15)
def activate(base):
    start=base*m['blocks']
    # One signed matrix multiplication per spatial block. Exact integers
    # up to high precision with these bounded values.
    hidden=e[start:start+m['blocks']].astype('float32')@w.astype('float32')
    return ((b[xy]+hidden[blk,xy].astype('int32')+2)//3).clip(0,31)
def coords(box):
    if box is None:return np.zeros(N,int)
    if isinstance(box[0],list):return np.where(p%W<W//2,coords(box[0]),coords(box[1]))
    cx,cy,scale,flip=box
    u=W//2+(flip*((p%W)*1000+500-W*cx))//scale
    v=H//2+((p//W)*1000+500-H*cy)//scale
    return np.where((u>=0)&(u<W)&(v>=0)&(v<H),v*W+u,0)
def attachment(obj,values,kind):
    y,x=np.nonzero(values.reshape(H,W)>=6)
    jsround=lambda x:int(np.floor(x+.5))
    if not len(y):return 0
    if kind=='feet':
        last=int(np.sort(y)[len(y)-1-len(y)//100])
        return int(np.clip(jsround(last+.5-.91*H),-jsround(.25*H),jsround(.055*H)))
    if not m['subjects'][obj].startswith('action-'):return 0
    middle=y[np.abs(x-W/2)<=.055*W]
    if not len(middle):return 0
    at=.36 if kind=='saddle' else .42
    return int(np.clip(jsround(middle.min()+.5-at*H),-jsround(.15*H),jsround(.15*H)))
def camera(index):
    if not index:return p
    tiles=voc["cameras"][index].get("tiles")
    if tiles:
        dest=np.zeros(N,int)
        for cx,cy,k in reversed(tiles):
            u=W//2+((p%W)*1000+500-cx*W)//k
            v=H//2+((p//W)*1000+500-cy*H)//k
            dest=np.where((u>=0)&(v>=0)&(u<W)&(v<H),v*W+u,dest)
        return dest
    cx,cy,scale,fx,fy,shear=voc["cameras"][index]["box"]
    dx=(p%W)*1000+500-cx*W
    dy=(p//W)*1000+500-cy*H
    x=W//2+(fx*(dx*1000+shear*dy))//(scale*1000)
    y=H//2+(fy*dy)//scale
    return np.where((x>=0)&(x<W)&(y>=0)&(y<H),y*W+x,0)
from fit_reference import coordinates
fit=json.loads((root/'Neuron.json').read_bytes())['anchor'] if (root/'Neuron.json').exists() else {}
def portrait(labels,layout):
    if layout is None:return labels
    rules=voc['layouts']
    r=rules[layout] if isinstance(layout,int) else next(r for r in rules if r['name']==layout)
    faces=voc.get('portraits',{})
    return [faces.get(str(k),k) if i in r.get('portraits',[]) else k for i,k in enumerate(labels)]
def visible(o,layout=None,framing=0):
    labels=list(o) if isinstance(o,(list,tuple)) else [o]
    i=layout if layout!=None else (voc.get('defaultTriple',1) if len(labels)>2 else len(labels)-1)
    rules=voc.get('layouts',voc['relations'])
    rule=rules[i] if isinstance(i,int) else next(row for row in rules if row['name']==i)
    labels=portrait(labels,layout)
    order=rule.get('order',[0] if len(labels)==1 else [0,1] if rule.get('firstInFront') else [1,0])
    fg=np.zeros(N,int);selected=np.full(N,order[-1],int)
    for ix in reversed(order):
        k=labels[ix]
        if 'fitting' in fit:
            points=coordinates(fit,rules.index(rule),ix,labels,W,H)[camera(framing)]
        else:
            points=coords(rule['abc'[ix]])[camera(framing)]
        z=activate(k)
        anchor=rule.get('contact',[None]*4)[ix]
        if anchor and 'fitting' not in fit:
            y=attachment(k,z,anchor)
            dest=points+W*y
            points=np.where((points>0)&(dest>=0)&(dest<N),dest,0)
        v=z[points]
        choose=(v>=2) if ix!=order[-1] else np.ones(N,bool)
        fg[choose]=v[choose]
        selected[choose]=ix
    return fg,selected
def code(o,s,layout=None,framing=0):
    width=m['conditions']//32
    bg=activate(s+len(m['subjects']))//4
    if width==10 and s==0:bg=8+(bg>=5).astype(int)
    return visible(o,layout,framing)[0]*width+bg
def stencil(x):
    data=np.pad(x.reshape(H,W),1)
    return np.stack([x,data[1:-1,:-2].ravel(),data[1:-1,2:].ravel(),data[:-2,1:-1].ravel(),data[2:,1:-1].ravel()],-1)
tape=(root/'noise.txt').read_text().strip()
def initial(seed,noise=tape):
    tone=np.array([m['alphabet'].index(x) for x in noise])
    base=init[(p+hi[seed//100]*100+lo[seed%100])%10000]%625
    if m.get('channels',1)==2:return tone[::2]*625+(base+tone[1::2]*39)%625
    return tone*625+base
def sample(o,s,seed=5218,ablate=False,noise=tape,layout=None,framing=None):
    if framing is None:framing=voc.get('cameraSeeds',[0]*100)[seed%100]
    cond=code(o,s,layout,framing)
    r=initial(seed,noise)
    x=r*16//10000
    yield x
    for t in range(T):
        r=draws[t][r]
        ctx=stencil(x)
        if ablate:ctx[:,1:]=0
        key=x+(((ctx[:,1:] & m["masks"][t])>0)*[16,32,64,128]).sum(1)
        val=r*m['bins']//10000
        x=(val[:,None]>=table[t,cond,key]).sum(1)
        yield x
if __name__=='__main__':
    for name,scene in [('cat','paper'),('fox','paper'),('none','mountains'),('rocket','space'),('dog','paper'),('none','city')]:
        o=m['subjects'].index(name);z=m['scenes'].index(scene)
        final=list(sample(o,z))[-1].reshape(H,W)
        print(name,scene)
        for row in final:print(''.join(' .:-=+*#X%$AZU@@'[i]*2 for i in row))
