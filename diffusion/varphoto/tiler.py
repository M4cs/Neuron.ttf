"""Spatial vocabulary fit for the conditioning stage. Before generation,
assign each 2x2 (or 4x4) prior patch an ID, shared by all descriptions.
No per-example tables of sampled output symbols.
"""
from encode import *
import argparse
def tiles(t,side):
    return t.reshape(len(t),64//side,side,96//side,side).transpose(2,3).reshape(len(t),-1,side*side)
def planes(t,side):
    return t.reshape(len(t),64//side,96//side,side,side).transpose(2,3).reshape(len(t),64,96)
def shrink(source,target,side=2,k=12288,samples=135000,steps=22,edition='Prism'):
    init(812829)
    assert side in (2,4,8) and k<=K
    elapsed=time.perf_counter()
    src=PH/source;out=PH/target;out.mkdir(exist_ok=True)
    assert not (out/'frozen.json').exists() and src!=out
    for item in ['codec.json','decoder.u8','world.u16','sampler.json','transition.u16','independent.u16','components.json','direction.u16','picks.json','TF-FLOWERS-CREDITS.txt']:
        if (src/item).is_file():shutil.copyfile(src/item,out/item)
    p=read(src/'prior.json')
    assert p['ring']['pack'] and p['ring']['byScene']
    position=torch.tensor(np.fromfile(src/'direction.u16','<u2').astype('i4'),device='cuda').reshape(1,64,96)
    fields=torch.tensor(np.fromfile(src/'clusters.u16','<u2').astype('i4'),device='cuda').reshape(-1,64,96)
    t=tiles(fields,side)
    assert torch.equal(planes(t,side),fields)
    loc=tiles(position,side)
    assert torch.all(loc==loc[:,:,:1])
    original=torch.as_tensor(np.load(PH/'centers.npy'),device='cuda').view(MAX_R,4,3)
    # Prioritize spatial edges; the last level has its own stochastic texture model.
    low=original.mean(dim=1,keepdim=True)
    feat=torch.cat([low*1.6,(original-low)*.35],1).flatten(1)
    data=tiles(torch.tensor(np.load(PH/'conditions.npy').astype('i4'),device='cuda'),side)
    train=data.reshape(-1,side**2)
    synth=t.reshape(-1,side**2)
    def sample(row,count):return row[torch.randint(len(row),(count,),device='cuda')]
    # Half real distributions and half distilled distributions.
    sourceIds=torch.cat([sample(train,samples//2),sample(synth,samples-samples//2)])
    x=feat[sourceIds].flatten(1)
    codes=clusters(x,k,steps=steps)
    priorIds=nearest(codes.reshape(-1,feat.shape[1]),feat).reshape(k,-1)
    discrete=feat[priorIds].flatten(1)
    sequence=[]
    for rows in synth.split(131072):
        sequence.append(nearest(feat[rows].flatten(1),discrete))
    z=torch.cat(sequence).reshape(t.shape[:2])
    recovered=planes(priorIds[z],side)
    true=recovered==fields
    eq=float(true.float().mean())
    counts=torch.bincount(z.flatten(),minlength=k).float()
    dist=counts[counts>0]/counts.sum()
    entropy=float(-(dist*dist.log2()).sum())
    delta=low[fields]-low[recovered]
    digest=dict(seed=812829,train=read(PH/'corpus.json')['conditions'],base=sha((src/'clusters.u16').read_bytes()),side=side,k=k,examples=samples,steps=steps,seconds=time.perf_counter()-elapsed,originalCells=fields.numel(),compressedCells=z.numel()+priorIds.numel(),
        uniquePriorCodes=int((counts>0).sum()),entropy=entropy,rmse=float(delta.square().mean().sqrt()),same=eq)
    for name,buf in [('tiled',z),('basis',priorIds),('clusters',recovered)]:
        val=buf.cpu().numpy().astype('<u2')
        val.tofile(out/(name+'.u16'))
        digest[name]=sha(val)
    meta=read(out/'codec.json');meta['edition']='Neuron '+edition;put(out/'codec.json',meta)
    p['ring']['tiles']={'side':side,'count':k}
    put(out/'prior.json',p)
    put(out/'compression.json',digest)
    print(digest,flush=True)
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('source');args.add_argument('target');args.add_argument('--side',type=int,default=2)
    args.add_argument('--k',type=int,default=K);args.add_argument('--steps',type=int,default=22)
    args.add_argument('--samples',type=int,default=135000);args.add_argument('--edition',default='Prism')
    shrink(**vars(args.parse_args()))
