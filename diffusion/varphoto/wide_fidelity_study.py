"""Separate reconstruction from generation. Compare the actual native fonts on matching tapes."""
import argparse
import time
import shutil
import sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import uniform_filter,maximum_filter,minimum_filter
from threadpoolctl import threadpool_limits
import wide_native as native
from wide_native import ROOT,LAB,SRC,read,write,sha,Iris,NOTICES
from wide_fidelity import FidelityFitter,field_targets,controls,LUMA,responses
from numerical import decode

B=ROOT/'broad'
DATA=B/'bank-first'
BASE=LAB/'first-fit'
STUDY=B/'fidelity-study'
DEV=[0,1,2,4,6,9,17,21]
DRAWS=[1,8,319,641,37,730,11930,72898]
SETTINGS=[
    ('uniform',dict(risk=0.,contrast=1.,luma=0)),
    ('mid',dict(risk=.5,contrast=1.,luma=.35)),
    ('risk',dict()),
    ('soft',dict(risk=1.8,contrast=.9,luma=.35)),
    ('edges',dict(risk=.85,contrast=1.65,luma=.65,sharpen=1.1)),
    ('guard',dict(risk=1.35,contrast=1.35,luma=.75,sharpen=1.12)),
    ('tied',dict(risk=1.35,contrast=1.35,luma=.75,sharpen=1.12,locked=True)),
]
def tape(m,seed):
    line=m.text('a fox',seed)
    chars=line.split('|')[1][:-1]
    x=np.array([m.alphabet.index(c) for c in chars])
    return x[:8],(x[8::2]*m.steps//32).reshape(64,96),x[9::2].reshape(64,96)

def code(m,d,draw,spatial,prior=None):
    even,bridge,wings=controls() if prior is None else prior
    cb=even[1,draw[3]]
    state=[0]*6
    state[2]=cb
    state[0]=wings[cb,0,draw[1]]
    state[4]=wings[cb,1,draw[5]]
    for x in [1,3,5]:state[x]=bridge[state[x-1],state[(x+1)%6],draw[x+1]]
    pairs=[2*a+b for a,b in zip(state,state[1:]+state[:1])]
    return np.choose(d,spatial[pairs]),state

def moments(m):
    idx=608;lo=idx*2
    return [np.array(m.b[k][lo:lo+2])%2 if k!='even' else np.array(m.b[k][idx])%2
            for k in ('even','bridge','wings')]

def sim(m,r,step,roll):
    z=np.full((64,96),m.mask,'i4')
    for t in range(m.steps):
        v=np.pad(m.groups[z],1)
        ctx=v[1:-1,:-2]+3*v[1:-1,2:]+9*v[:-2,1:-1]+27*v[2:,1:-1]
        sel=step==t
        z[sel]=m.draw[r[sel],ctx[sel],roll[sel]]
    return m.palette[decode(z,m.decoder)]

def rms(x):return float(np.sqrt((x*x).mean()))
def blur(x):return uniform_filter(x,3)
def normcorr(x,y):
    x=x-x.mean();y=y-y.mean()
    return float((x*y).mean()/max(1e-7,rms(x)*rms(y)))
def measures(y,t):
    """Measure against the selected design mean, no best-of selection."""
    a=y.astype('f');b=t.astype('f')
    g=a@LUMA;h=b@LUMA
    def edges(q):
        return np.stack([np.diff(q,axis=0)[:,:-1],np.diff(q,axis=1)[:-1,:]],-1)
    v=edges(g);w=edges(h)
    smooth=(maximum_filter(h,5)-minimum_filter(h,5))<12
    flat=g-blur(g)-(h-blur(h))
    scale=uniform_filter(h,7)
    u=lambda q:uniform_filter(q,7)
    mu=u(g)
    numerator=(2*mu*scale+6.5025)*(2*(u(g*h)-mu*scale)+58.5225)
    denom=(mu*mu+scale*scale+6.5025)*(u(g*g)-mu*mu+u(h*h)-scale*scale+58.5225)
    return dict(rgb=rms(a-b),luma=rms(g-h),edge=rms(v-w),edgeCos=normcorr(v,w),
                ssim=float(np.mean(numerator/denom)),energy=rms(v)/max(1e-7,rms(w)),
                low=rms(blur(g)-blur(h)),texture=rms((g-blur(g))-(h-blur(h))),
                flat_noise=rms(flat[smooth]) if smooth.any() else None,
                flat_jump=float((abs(flat[smooth])>15).mean()) if smooth.any() else None)

def stats(rows):
    return {k:round(float(np.mean([r[k] for r in rows if r[k] is not None])),6)
            for k in rows[0]}
def tune():
    m=Iris(BASE,False)
    a=np.load(DATA/'samples.npy',mmap_mode='r')
    ps=[tape(m,j) for j in DRAWS]
    probs=responses()
    results={}
    for label,conf in [('original',None),('linked',None),*SETTINGS]:
        begin=time.monotonic()
        f=FidelityFitter(2,cache=probs,**conf) if conf is not None else None
        vals=[];mix=[]
        for j in DEV:
            x=a[j,0];target=x.mean(1,dtype='f')
            if f is not None:
                pred,*_=f.local_model(x);field=f.spatial(pred)
            else:field=m.r[4*(608+j):4*(609+j)]
            for p,st,rl in ps:
                r,bits=code(m,m.directions,p,field,moments(m) if f is None else None)
                if label in ['linked','tied']:r=field[bits[2]*3]
                y=sim(m,r,st,rl)
                vals.append(measures(y,target[bits[2]]))
                mix.append(int(len(set(bits))!=1))
        results[label]=stats(vals)
        print(label,len(vals),sum(mix),round(time.monotonic()-begin,2),results[label],flush=True)

def native_build(key,setting):
    out=STUDY/key
    assert not out.exists() and out.parent==STUDY and key.isalnum()
    opts=dict(SETTINGS)[setting]
    rows,batch,provenance=native.bank(DATA)
    provenance['fidelity']={'fit':sha(Path(__file__).with_name('wide_fidelity.py')),
                            'study':sha(Path(__file__)),'options':opts,'method':setting}
    native.Fitter=lambda n:FidelityFitter(n,**opts)
    native.build(out,rows,batch,provenance,2,bank_dir=DATA)
    native.validate(out,'standard')

if __name__=='__main__':
    mode,*args=sys.argv[1:]
    with threadpool_limits(limits=1):
        if mode=='tune':tune()
        elif mode=='build':native_build(*args)
        else:raise ValueError(mode)
