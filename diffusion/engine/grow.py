"""Fit additional spatial embeddings with the entire base model frozen.

Inputs are indexed training images. Only embeddings, their class names,
and one eight-ink palette per label are appended. No learned expectation,
reverse law, background, projection weight or previous ID has to change.
"""
import argparse,base64,json,shutil,time
from pathlib import Path
import numpy as np
import torch
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'ultra'))
from data import palette_codes,shared
HUB=Path(__file__).resolve().parents[1]
def read(folder,stem):
    return json.loads((folder/(stem+'.json')).read_bytes())
def save(folder,stem,data):
    (folder/(stem+'.json')).write_text(json.dumps(data,separators=(',',':'))+'\n',encoding='utf8')

def observations(label,shape,spec):
    # Retain the data augmentation used to train the base encoder.
    width,height,block=spec['w'],spec['h'],spec['block']
    size,pjitter = (55.85,.006) if height==64 else (41.6,.008)
    num=128
    s,palette,raw=shape
    pix=np.frombuffer(base64.b64decode(raw),np.uint8).reshape(s,s)
    codes,ink=palette_codes(palette,np.bincount(pix.flatten(),minlength=len(palette)+1)[1:])
    rng=np.random.default_rng(27406+label)
    def g(sigma):return rng.normal(0,sigma,(num,1,1)).clip(-2.1*sigma,2.1*sigma).astype(np.float32)
    scale=size+g(.32)
    xx=np.arange(width,dtype=np.float32)[None,None,:]+.5-width/2-g(.115)
    yy=np.arange(height,dtype=np.float32)[None,:,None]+.5-height/2-g(.115)
    angle=g(pjitter)
    u=np.floor(s/2+(xx-angle*yy)*s/scale).astype(np.int32)
    v=np.floor(s/2+(yy+angle*xx)*s/scale).astype(np.int32)
    interior=np.where((u>=0)&(u<s)&(v>=0)&(v<s),codes[pix[np.clip(v,0,s-1),np.clip(u,0,s-1)]],0)
    occupied=np.pad(interior>0,((0,0),(1,1),(1,1)))
    border=occupied[:,:-2,1:-1]|occupied[:,2:,1:-1]|occupied[:,1:-1,:-2]|occupied[:,1:-1,2:]
    examples=np.where(interior,interior,border)
    centers=np.array([0,12,23,34,45,56,67,78,89],np.float32)
    counts=np.stack([(examples==i).sum(axis=0) for i in range(len(centers))])
    mean=np.einsum('ijk,i->jk',counts/num,centers)
    mode=centers[counts.argmax(0)]
    y=(.08*mean+.92*mode).astype('float32')
    yz=y.reshape(height//block,block,width//block,block).transpose(0,2,1,3)
    return yz.reshape(-1,block*block),ink

def optimize(pr,y,spec,restarts=2):
    """Nearest binary code search under the fixed learned integer kernel.
    Initialize from a regression on the base codes and refine by exact
    conditional least squares in random order. Retain the best per row.
    """
    torch.set_num_threads(3); torch.manual_seed(24716)
    w=torch.tensor(pr['kernel'],dtype=torch.float32)
    b=torch.tensor(pr['bias'],dtype=torch.float32)
    base=torch.tensor(pr['embedding'],dtype=torch.float32)
    empty=~np.any(y>0,axis=1)
    y1=torch.tensor(y[~empty],dtype=torch.float32)
    print('Fitting',len(y1),'nonempty sectors',flush=True)
    avg=base.mean(0)
    xc=base-avg
    z=xc@w
    inv=torch.linalg.solve(z.T@z+torch.eye(z.shape[1])*2.,z.T@xc)
    init=(y1-b-avg@w)@inv+avg
    best_loss=torch.full((len(y1),),float('inf'))
    best=torch.empty((len(y1),len(w)),dtype=torch.float32)
    tm=time.time()
    for turn in range(restarts):
        e=(init+torch.randn_like(init)*(.11 if turn else 0.)>=.5).float()
        residual=y1-b-e@w
        for epoch in range(10):
            if epoch==6 and turn>0:
                # A small perturbation gives a second local neighborhood.
                e=torch.where(torch.rand_like(e)<.016,1.-e,e)
                residual=y1-b-e@w
            for dim in torch.randperm(len(w)).tolist():
                v=w[dim]
                old=e[:,dim]
                bit=(residual@v+((v*v).sum())*(old-.5)>0).float()
                residual.addcmul_((old-bit)[:,None],v[None,:])
                old.copy_(bit)
            err=residual.square().mean(1)
            replace=err<best_loss
            best[replace]=e[replace]
            best_loss[replace]=err[replace]
            if epoch in (0,4,9):print(turn,epoch,round(best_loss.mean().sqrt().item(),4),round(time.time()-tm,1),'s',flush=True)
    full=np.empty((len(y),w.shape[0]),dtype='uint8')
    full[empty]=pr['embedding'][0]
    full[~empty]=best.numpy().astype('uint8')
    actual=full.astype('float32')@pr['kernel'].astype('float32')+pr['bias']
    mn=spec.get('origin',-17);mx=mn+spec.get('modulus',124)
    assert actual.min()>=mn and actual.max()<mx,(actual.min(),actual.max())
    metrics={'drawsPerClass':128,'nonemptyRMSE':best_loss.mean().sqrt().item(),
             'nonemptySectors':int((~empty).sum()),'restarts':restarts}
    return full,metrics

def grow(src,corpus,dest,restarts,shape_name):
    assert src.resolve()!=dest.resolve()
    dest.mkdir(parents=True,exist_ok=True)
    language=read(corpus,'vocab')
    spec=read(src,'spec'); n=len(spec['subjects'])
    labels=['none']+[x[0] for x in language['objects']]
    assert labels[:n]==spec['subjects'] and len(labels)>n
    imgs=read(corpus,shape_name)
    new=labels[n:]
    print('Base subjects',n-1,'additional',len(new),'total',len(labels)-1,flush=True)
    y=[];pal=[]
    for k,name in enumerate(new):
        z,p=observations(n+k,imgs[name],spec)
        y.append(z);pal.append(p)
        if (k+1)%200==0:print('Prepared',k+1,flush=True)
    pr=dict(np.load(src/'projection.npz',allow_pickle=False))
    extra,metrics=optimize(pr,np.concatenate(y),spec,restarts)
    base=pr['embedding'];site=n*spec['blocks']
    pr['embedding']=np.concatenate([base[:site],extra,base[site:]])
    assert np.array_equal(pr['embedding'][:site],base[:site])
    assert np.array_equal(pr['embedding'][-len(base[site:]):],base[site:])
    # Palette fitting leaves old RGB indices exactly intact.
    inks=read(src,'inks')
    add=shared(pal,n=min(288,len(np.unique(np.stack(pal).reshape(-1,3),axis=0))))
    bank_i=len(inks['bank'])
    inks['objects'].extend((np.array(add['objects'])+bank_i).tolist())
    inks['bank']+=add['bank']
    save(dest,'inks',inks)
    spec['subjects']=labels
    save(dest,'spec',spec);save(dest,'subjects',labels);save(dest,'language',language)
    for f in ['noise.txt','scenes.json','matrix.i8','bias.i16','reverse.u8']:
        shutil.copyfile(src/f,dest/f)
    np.packbits(pr['embedding'],axis=1,bitorder='little').tofile(dest/'learned.bin')
    np.savez_compressed(dest/'projection.npz',**pr)
    checkpoint=dict(np.load(src/'weights.npz',allow_pickle=False))
    assert np.array_equal(checkpoint['projection.embedding'],base)
    checkpoint['projection.embedding']=pr['embedding']
    np.savez_compressed(dest/'weights.npz',**checkpoint)
    notes=read(src,'training')
    notes.setdefault('baseClasses',notes['classes'].copy())
    notes['classes'][0]+=len(new)
    notes['params']+=extra.size
    notes['poses' if 'expansion' in notes else 'expansion']={'newSubjects':len(new),'fixedBase':True,**metrics}
    save(dest,'training',notes)
    print('Verified prior embeddings and palette retention. Parameters',notes['params'],flush=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,required=True)
    parser.add_argument('--corpus',type=Path,required=True)
    parser.add_argument('--destination',type=Path,required=True)
    parser.add_argument('--shapes',default='shapes')
    parser.add_argument('--restarts',type=int,default=2)
    args=parser.parse_args()
    grow(args.source,args.corpus,args.destination,args.restarts,args.shapes)
