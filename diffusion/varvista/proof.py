"""Offline research boards. Read sampled uint8 tensors, label from exact parameters."""
from pathlib import Path
import subprocess,sys,base64,json,os
import numpy as np
HERE=Path(__file__).resolve().parent
BASE=Path('E:/Glyphs/Neuron-Research/vista')
PETALS=BASE.parent/'petals'
C=('daisy','dandelion','roses','sunflowers','tulips')
def board(name,title,subtitle,cols,rows,pix,scale=2,labels=None):
    assert pix.shape[-3:]==(64,96,3) and pix.dtype==np.uint8 and pix.size==len(rows)*len(cols)*64*96*3
    return dict(name=name,title=title,subtitle=subtitle,cols=cols,rows=rows,scale=scale,
                pix=base64.b64encode(pix.tobytes()).decode('ascii'),labels=labels)
def render(*boards):
    subprocess.run(['node','board.mjs'],cwd=HERE,input=json.dumps(boards).encode(),check=True)
def panels(q):
    with np.load(q,allow_pickle=False) as f:
        pix,labels,seeds,gs,steps=(f[k] for k in ('pix','labels','seeds','guidance','steps'))
        classes=f['classes'].tolist() if 'classes' in f else list(C)
    n=len(classes);old=q.parent==PETALS
    count=4 if old else 3
    order=[41,903,5173,18910] if old else [41,903,18910]
    assert labels.tolist()==list(np.repeat(np.arange(n),count))*3 and pix.shape==(3*n*count,64,96,3)
    assert seeds.tolist()==order*(n*3)
    assert gs.tolist()==list(np.repeat([1.,1.7,2.5],n*count))
    assert classes[:5]==list(C)
    arr=pix.reshape(3,n,count,64,96,3)
    if old:arr=arr[:,:,[0,1,3]]
    return q.stem,arr,int(q.stem.split('-')[1]),int(steps),classes

def grid(pix,names,cols=5):
    size=len(pix);h=(size+cols-1)//cols
    out=np.empty((h*cols,64,96,3),np.uint8);out.fill(246)
    out[:size]=pix
    return out,names+['']*(h*cols-size),h
def display(name):return 'red panda' if name=='panda' else name
def make(q):
    name,a,step,n,classes=panels(q)
    classes=list(map(display,classes))
    cols=['CFG '+str(c)+' / '+str(s) for c in (1.,1.7,2.5) for s in (41,903,18910)]
    desc='PRIVATE / OFFLINE PYTORCH / 96 X 64 RGB / '+str(n)+' DDIM STEPS / SAME NOISE DOWN EACH COLUMN'
    for i in range(0,len(classes),7):
        z=a[:,i:i+7].transpose(1,0,2,3,4,5)
        render(board(name+'-'+str(1+i//7),'Vista / guidance and seed / step '+str(step),desc,
                     cols,classes[i:i+7],z,scale=2))
    for i,(g,s) in enumerate(((1,1),(2,0),(0,2))):
        p,labels,h=grid(a[g,:,s],classes)
        summary='Vista / all classes / step '+str(step)
        render(board(name+'-all'+str(i),summary,
            'PRIVATE / OFFLINE PYTORCH / 96 X 64 RGB / '+str(n)+' DDIM STEPS / CFG '+str((1.,1.7,2.5)[g])+' / SEED '+str((41,903,18910)[s]),
            ['']*5,['']*h,p,labels=labels))
    _,old,_,m,_=panels(PETALS/'panel-060000.npz')
    assert n==m
    render(board(name+'-base','Vista / retention / step '+str(step),
         'PRIVATE / OFFLINE / 96 X 64 / CFG 1.7 / SEED 41 903 18910 / EACH PAIR HAS IDENTICAL INITIAL NOISE',
         ['PETALS 60000','VISTA']*3,classes[:5],np.stack([old[1],a[1,:5]],2)))
def history(selected):
    data=[panels(q) for q in selected]
    labels=list(map(display,data[0][4]))
    assert all(c[4]==data[0][4] for c in data)
    for i in range(0,len(labels),7):
        render(board('evolution-'+str(1+i//7),'Vista / training progress',
            'PRIVATE / OFFLINE PYTORCH / CFG 1.7 / SEED 903 / 32 DDIM STEPS / NUMBERS ARE TRAINING STEPS',
            [str(c[2]) for c in data],labels[i:i+7],np.stack([c[1][1,i:i+7,1] for c in data],1)))

if __name__=='__main__':
    available=sorted(BASE.glob('panel-*.npz'))
    if not available:raise SystemExit('No Vista panels yet')
    if len(sys.argv)>1:
        chosen=available if sys.argv[1]=='all' else [BASE/f'panel-{int(s):06d}.npz' for s in sys.argv[1:]]
    else:chosen=[available[-1]]
    for q in chosen:make(q)
    if len(available)>=3:history([available[i] for i in np.linspace(0,len(available)-1,min(7,len(available)),dtype=int)])
