"""Fit a discrete spatial bottleneck and a local trained palette decoder.

Each category is an embedding for a patch. Assignment minimizes squared
feature distance. Output is the most likely ink per subcell, estimated
from training members of each cluster, with no bypass from the encoder.
"""
from pathlib import Path
import json,argparse,hashlib,time
import numpy as np
import torch

def write(path,value):
    path.write_bytes((json.dumps(value,sort_keys=True,separators=(',',':'))+'\n').encode())
def read(path):
    return json.loads(path.read_bytes())
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def scene_path(folder):
    src=folder/'scenes.u8'
    if not src.is_file():
        m=read(folder/'inputs.json')
        src=folder/m['original']/'scenes.u8'
        assert digest(src)==m['source']
    return src
def corpus(folder):
    rows=[json.loads(s) for s in (folder/'rows.jsonl').read_text('utf-8-sig').splitlines() if s.strip()]
    pal=read(folder/'palette.json')
    if isinstance(pal[0],str):pal=[list(bytes.fromhex(v.lstrip('#'))) for v in pal]
    data=np.memmap(scene_path(folder),dtype='uint8',mode='r',shape=(len(rows),64,96))
    assert data.max()<len(pal)
    train=np.array([r['split']=='train' for r in rows])
    assert train.any() and (~train).any()
    return rows,train,np.array(pal,np.uint8),data
def chunks(a,b):
    n,h,w=a.shape
    return a.reshape(n,h//b,b,w//b,b).transpose(0,1,3,2,4).reshape(n,h//b,w//b,b*b)
def rebuild(tokens,centers):
    n,h,w=tokens.shape
    b=int(centers.shape[-1]**.5)
    return centers[tokens].reshape(n,h,w,b,b).transpose(0,1,3,2,4).reshape(n,h*b,w*b)
def rgb_features(pal):
    a=pal.astype('float32')/255.
    y=a@[.24,.62,.14]
    return np.concatenate([a,y[:,None]*1.05],1).astype('float32')
def distinct(rows):
    # Bytewise ordering, one row per distinct patch.
    x=np.ascontiguousarray(rows.reshape(-1,rows.shape[-1]))
    keys=x.view(np.dtype((np.void,x.shape[-1]))).ravel()
    return keys
@torch.no_grad()
def assign(x,centers):
    norm=centers.square().sum(1)[None]
    values,ids=[],[]
    for batch in x.split(8192):
        score=norm-2*(batch@centers.T)
        v,k=score.min(1)
        ids.append(k)
        values.append((v+batch.square().sum(1)).clamp_min(0))
    return torch.cat(ids),torch.cat(values)
@torch.no_grad()
def cluster(rows,count,pal,K,device,steps=24,seed=719):
    rng=np.random.default_rng(seed)
    unique=rows.shape[0]
    assert K<unique
    weight=count.astype('float64')**.75
    # Reserve common motifs and explore less frequent edge/color regions.
    features=torch.as_tensor(rgb_features(pal)[rows].reshape(unique,-1),device=device)
    ix=np.argsort(count)[::-1][:K//3]
    idx=ix.copy()
    best=None
    while len(idx)<K:
        left=features[idx if best is None else new]
        _,d=assign(features,left)
        best=d if best is None else torch.minimum(best,d)
        mass=weight*best.cpu().numpy()
        mass[idx]=0
        new=rng.choice(unique,min(128,K-len(idx)),p=mass/mass.sum(),replace=False)
        idx=np.r_[idx,new]
    c=features[idx].clone()
    weights=torch.as_tensor(weight,device=device,dtype=torch.float32)
    for i in range(steps):
        labels,d=assign(features,c)
        n=torch.zeros(K,device=device).index_add_(0,labels,weights)
        updated=torch.zeros_like(c).index_add_(0,labels,features*weights[:,None])
        c=torch.where(n[:,None]>0,updated/n[:,None].clamp_min(1.e-6),c)
        if i in (0,steps//2,steps-1):
            print('Lloyd',i,'feature loss',float((weights*d).sum()/weights.sum()),'occupied',int((n>0).sum()),flush=True)
    labels,_=assign(features,c)
    labels=labels.cpu().numpy()
    # Supervised categorical decoder fitted only to train assignments.
    votes=np.zeros((K,rows.shape[-1],len(pal)),dtype='float64')
    for p in range(rows.shape[-1]):np.add.at(votes[:,p],(labels,rows[:,p]),count)
    output=votes.argmax(2).astype('uint8')
    return c.cpu().numpy(),output,labels.astype('uint16')
def encode(img,centroids,pal,device):
    x=torch.as_tensor(rgb_features(pal)[img].reshape(len(img),-1),device=device)
    return assign(x,torch.as_tensor(centroids,device=device))[0].cpu().numpy().astype('uint16')
def report(original,recon,pal):
    mae=hits=total=0
    edge=np.zeros(3,'int64')
    for n in range(0,len(original),128):
        left=original[n:n+128];right=recon[n:n+128]
        mae+=np.abs(pal[left].astype('int16')-pal[right]).sum(dtype='int64')
        hits+=int((left==right).sum());total+=left.size
        for axis in (1,2):
            a=np.diff(left,axis=axis)!=0
            b=np.diff(right,axis=axis)!=0
            edge+=np.array([(a&b).sum(),a.sum(),b.sum()])
    return dict(images=len(original),correct=hits,cells=total,agreement=hits/total,rgbMAE=float(mae)/(total*3),edgeF1=float(2*edge[0]/sum(edge[1:])))
def run(a):
    t=time.time()
    rows,train,pal,data=corpus(a.input)
    b=a.block
    patches=chunks(data,b)
    tr,counts=np.unique(distinct(patches[train]),return_counts=True)
    test=np.unique(distinct(patches[~train]))
    print('Training and test',train.sum(),(~train).sum(),'unique patches',len(tr),len(test),flush=True)
    tokens=max(1,min(a.codes,len(tr)))
    arr=tr.view('uint8').reshape(len(tr),-1)
    if len(tr)<=tokens:
        centers=rgb_features(pal)[arr].reshape(tokens,-1)
        decoder=arr
        labels=np.arange(tokens,dtype='uint16')
    else:
        centers,decoder,labels=cluster(arr,counts,pal,tokens,a.device,a.iters)
    testids=encode(test.view('uint8').reshape(len(test),-1),centers,pal,a.device)
    z=np.zeros(patches.shape[:-1],dtype='uint16')
    for indices,keys,codes in [(train,tr,labels),(~train,test,testids)]:
        z[indices]=codes[np.searchsorted(keys,distinct(patches[indices]))].reshape(-1,64//b,96//b)
    recon=rebuild(z,decoder)
    result={'width':96,'height':64,'block':b,'codes':tokens,'latentsPerImage':6144//(b*b),'palette':pal.tolist(),
        'inputRows':digest(a.input/'rows.jsonl'),'inputScenes':digest(scene_path(a.input)),'torch':str(torch.__version__),
        'train':report(data[train],recon[train],pal),'test':report(data[~train],recon[~train],pal),
        'codeBits':int((tokens-1).bit_length()),'colorBits':int((len(pal)-1).bit_length())}
    a.out.mkdir(exist_ok=True,parents=True)
    np.savez_compressed(a.out/'encoder.npz',centroids=centers)
    decoder.tofile(a.out/'decoder.u8')
    z.astype('<u2').tofile(a.out/'codes.u16')
    write(a.out/'codec.json',result)
    print('Codebook',tokens,'entries',result['latentsPerImage'],'ids/image,',round(time.time()-t,2),'s',result['test'],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--block',type=int,choices=(1,2,4,8),default=4)
    p.add_argument('--codes',type=int,default=1024)
    p.add_argument('--iters',type=int,default=24)
    p.add_argument('--device',default='cuda' if torch.cuda.is_available() else 'cpu')
    torch.set_num_threads(1);torch.backends.cuda.matmul.allow_tf32=False
    run(p.parse_args())
