"""Independent numerical inference from the binary network parameters and
shared quantized reverse kernel. All sampling is integer math.
"""
from pathlib import Path
import json,numpy as np
root=Path(__file__).resolve().parent/'out'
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
def code(o,s):
    width=m['conditions']//32
    bg=activate(s+len(m['subjects']))//4
    if width==10 and s==0:bg=8+(bg>=5).astype(int)
    if isinstance(o,(list,tuple)):
        x=p%(W//2);y=p//W
        u=W//2+(4*x+2-W)//3
        v=(H//2+(4*y+2-2*H)//3).clip(0,H-1)
        idx=v*W+u
        fg=np.where(p%W<W//2,activate(o[0])[idx],activate(o[1])[idx])
    else: fg=activate(o)
    return fg*width+bg
def stencil(x):
    data=np.pad(x.reshape(H,W),1)
    return np.stack([x,data[1:-1,:-2].ravel(),data[1:-1,2:].ravel(),data[:-2,1:-1].ravel(),data[2:,1:-1].ravel()],-1)
tape=(root/'noise.txt').read_text().strip()
def initial(seed,noise=tape):
    tone=np.array([m['alphabet'].index(x) for x in noise])
    return tone*625+init[(p+hi[seed//100]*100+lo[seed%100])%10000]%625
def sample(o,s,seed=5218,ablate=False,noise=tape):
    cond=code(o,s)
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
