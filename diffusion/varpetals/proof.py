"""Offline research boards. Read sampled uint8 tensors, label from exact parameters."""
from pathlib import Path
import subprocess,sys,base64,json,os
import numpy as np
HERE=Path(__file__).resolve().parent
BASE=Path('E:/Glyphs/Neuron-Research/petals')
SOURCE=BASE.parent/'flowers'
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
    assert labels.tolist()==list(np.repeat(np.arange(5),4))*3 and pix.shape==(60,64,96,3)
    assert seeds.tolist()==[41,903,5173,18910]*15
    assert gs.tolist()==list(np.repeat([1.,1.7,2.5],20))
    arr=pix.reshape(3,5,4,64,96,3)
    return q.stem,arr,int(q.stem.split('-')[1]),int(steps)
def make(q):
    name,a,step,n=panels(q)
    rg=[]
    for g in (0,1,2):rg.extend([a[g,:,0],a[g,:,1]])
    cols=['CFG '+str(c)+' / '+str(s) for c in (1.,1.7,2.5) for s in (41,903)]
    desc='PRIVATE / OFFLINE PYTORCH / 96 X 64 RGB / '+str(n)+' DDIM STEPS / SAME NOISE ACROSS CLASSES WITHIN A COLUMN'
    render(board(name,'Petals / guided samples / step '+str(step),desc,cols,C,np.stack(rg,axis=1)),
           board('four-'+str(step),'Petals / four fixed tapes / '+str(step),'PRIVATE / OFFLINE PYTORCH / 96 X 64 / 32 DDIM / CFG 2.5',
                 ['SEED '+str(k) for k in (41,903,5173,18910)],C,a[2]))
def history(selected):
    g=1;s=0
    names=[];cols=[]
    for q in selected:
        _,a,step,n=panels(q)
        names.append(a[g,:,s]);cols.append(str(step))
    render(board('evolution','Petals / fixed seed at successive updates',
        'PRIVATE / OFFLINE PYTORCH / CFG 1.7 / SEED 41 / 32 DDIM STEPS / NUMBERS ARE TRAINING STEPS',
        cols,C,np.stack(names,axis=1)))
if __name__=='__main__':
    panels_all=sorted(BASE.glob('panel-*.npz'))
    for p in panels_all:
        if '--all' in sys.argv or not p.with_suffix('.png').exists() or not (BASE/('four-'+str(int(p.stem[6:]))+'.png')).exists():make(p)
    if len(panels_all)>=2:
        idx=np.linspace(0,len(panels_all)-1,num=min(len(panels_all),6),dtype=int)
        history([panels_all[i] for i in idx])
    print(len(panels_all),panels_all[-1].name)
