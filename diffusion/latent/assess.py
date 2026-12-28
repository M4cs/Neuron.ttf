"""Three distinct estimands: bottleneck fidelity, masked log score given a
coarse oracle code, and free generation from a prompt with independent noise.
The latter is compared against every held-out image in the matching group.
No held-out state or source image is sent to the generation program."""
from collections import Counter
from pathlib import Path
from itertools import combinations
import os,json,sys,time,statistics,platform
import numpy as np
import uharfbuzz as hb
import torch
from denoise import reload,contexts
from roots import oracle,purity
from codec import read,write,digest,corpus,report
from infer import Sampler,decode,HOME
from panels import MODELS
torch.set_num_threads(1)
@torch.no_grad()
def logscore(bank,folder,ids,selected,total):
    meta,d,net=reload(folder)
    codes=np.memmap(bank/'codes.u16',dtype='<u2',mode='r',shape=(total,meta['h'],meta['w']))
    Q=32;T=read(folder/'fit.json')['steps']
    # Precompute exact conditional probabilities for all finite contexts,
    # including those never observed on the training or validation set.
    ctx=contexts(meta,'cpu')
    full=[]
    for r in torch.arange(meta['R']).split(64):
        full.append(net(r.repeat_interleave(81),ctx.repeat(len(r),1)).softmax(1).reshape(-1,81,meta['top']).numpy())
    full=np.concatenate(full)
    emp=net.prior.softmax(1).numpy()
    rank=np.full((meta['R'],meta['K']),-1,'int16')
    rr,cc=np.nonzero(d['counts'])
    rank[rr,d['support'][rr,cc]]=cc
    compact=np.memmap(folder/'transition.u16',mode='r',dtype='<u2',shape=(meta['R'],81,Q))
    prior=np.memmap(folder/'independent.u16',mode='r',dtype='<u2',shape=(meta['R'],Q))
    rng=np.random.default_rng(91047)
    # Uniform floor for comparing the *same* off-support targets. Also
    # include actual mass coverage and exact NLL on the common support.
    acc=[]
    for i in range(0,len(ids),32):
        idx=ids[i:i+32];truth=codes[idx].astype('int64')
        key=d['assignments'][selected[idx]]
        b=np.pad(d['classes'][truth],[(0,0),(1,1),(1,1)])
        t=np.pad(rng.integers(0,T,truth.shape,dtype='uint8'),[(0,0),(1,1),(1,1)],constant_values=T)
        u=t[:,1:-1,1:-1]
        c=b[:,1:-1,:-2]*(t[:,1:-1,:-2]<u)+3*b[:,1:-1,2:]*(t[:,1:-1,2:]<u)+9*b[:,:-2,1:-1]*(t[:,:-2,1:-1]<u)+27*b[:,2:,1:-1]*(t[:,2:,1:-1]<u)
        order=rank[key,truth]
        use=order>=0
        cols=[emp[key,order]*use,full[key,c,order]*use,(prior[key]==truth[...,None]).mean(-1),(compact[key,c]==truth[...,None]).mean(-1)]
        x=np.stack([use,*cols],axis=-1)
        acc.append(x.reshape(len(idx),-1,5))
    x=np.concatenate(acc)
    keep=x[:,:,0].astype(bool)
    out={'conditionedOn':'held-out pooled root and corrupted true neighbor codes','cells':int(keep.size),'retained':float(keep.mean()),'smoothing':.01}
    for i,key in enumerate(['empirical','neural','quantizedEmpirical','quantizedNeural'],1):
        p=x[:,:,i]
        dest=dict(support=float((p>0).mean()),nllSmoothed=float(-np.log(.99*p+.01/meta['K']).mean()))
        if i<3:dest['nllCommon']=float(-np.log(p[keep]).mean())
        out[key]=dest
    # Block by prompt to avoid naïve independence over nearby cells.
    d=np.log(.99*x[:,:,1]+.01/meta['K'])-np.log(.99*x[:,:,2]+.01/meta['K'])
    q=d.mean(1).reshape(12,-1).mean(1)
    boots=rng.choice(q,(4000,len(q))).mean(1)
    out['neuralMinusEmpiricalNLL']=dict(mean=float(q.mean()),bootstrapByPrompt95=np.quantile(boots,[.025,.975]).tolist())
    return out
def texture(x,block=4):
    # Strict isolated pixels in uniform four-neighbor surroundings, plus
    # boundary disagreements along and inside a fixed 4px grid.
    a=x[:,1:-1,1:-1];up=x[:,:-2,1:-1]
    out={'isolated':float(((a!=up)&(up==x[:,2:,1:-1])&(up==x[:,1:-1,:-2])&(up==x[:,1:-1,2:])).sum()/len(x))}
    seam=0;inner=0
    for dim in [1,2]:
        edge=np.moveaxis(np.diff(x,axis=dim)!=0,dim,-1)
        ix=np.arange(1,edge.shape[-1]+1)%block==0
        seam+=float(edge[:,:,ix].mean())*.5
        inner+=float(edge[:,:,~ix].mean())*.5
    out['edgeRateGrid4']=seam;out['edgeRateInside4']=inner
    return out
def pairs(images):
    x=np.asarray(images)
    i,j=np.triu_indices(len(x),1)
    pool=x.reshape(len(x),8,8,12,8).transpose(0,1,3,2,4).reshape(len(x),96,64)
    counts=np.array([(pool==k).sum(2) for k in range(32)]).argmax(0)
    return float((x[i]!=x[j]).mean()),float((counts[i]!=counts[j]).mean())
def speed(model,lines):
    timings=[]
    model.font.hb.set_variations({'PLAY':model.steps})
    for i in range(4+len(lines)):
        buf=hb.Buffer();buf.add_str(lines[i%len(lines)]);buf.guess_segment_properties()
        start=time.perf_counter_ns();hb.shape(model.font.hb,buf);elapsed=(time.perf_counter_ns()-start)/1e6
        if i>=4:timings.append(elapsed)
    return dict(bytes=model.font.path.stat().st_size,lookups=model.meta['lookups'],glyphs=model.meta['glyphs'],passes=model.meta['passes'],medianMs=float(np.median(timings)),p95Ms=float(np.percentile(timings,95)),n=len(timings),outputGlyphs=len(buf),shaper=hb.version_string())
def test(bank,folder,rows,pal,data,masks,idx,selected):
    m=Sampler(bank,folder,False,False);ind=Sampler(bank,folder,True,False)
    train=np.load(folder/'training.npz')
    assert np.array_equal(selected[train['rows']],train['groups'])
    assert np.array_equal(train['assignments'],m.r)
    modes=train['support'][:,0]
    outputs={key:[] for key in ['mode','independent','neural']}
    allLines=[];observed=[];seeds=[];unique=[]
    fixed=[]
    for p,prompt in enumerate(m.meta['prompts']):
        raw=[];local=[];codes=[]
        for s in range(10):
            line=m.text(prompt,s);allLines.append(line)
            prefix,tape=line.split('|')
            if not s:root=tape[0]
            label=m.prior['root'][p][m.alphabet.index(tape[0])]
            codes.append(label);seeds.append(label)
            choices=idx[selected[idx]==label]
            sample=list(m.sample(line))[-1][1]
            raw.append(sample)
            local.append(list(m.sample(prefix+'|'+root+tape[1:]))[-1][1])
            if len(choices):
                observed.append(choices)
                outputs['mode'].append(decode(modes[m.r[label]],m.decoder))
                outputs['independent'].append(list(ind.sample(line))[-1][1])
                outputs['neural'].append(sample)
        unique.append(len(set(codes)))
        fixed.append((*pairs(raw),*pairs(local)))
    # Compare a generated sample with the whole validation group, never
    # pick the best matching target. Only this metric uses assignment.
    out=dict(seedsPerPrompt=10,avgUniqueGlobal=float(np.mean(unique)),generated=len(seeds),withReference=len(observed),meanPairChange=dict(zip(['allPixels','allCoarse','fixedRootPixels','fixedRootCoarse'],np.mean(fixed,0).tolist())))
    out['neuralVsIndependentChanged']=float((np.array(outputs['neural'])!=np.array(outputs['independent'])).mean())
    ix=np.concatenate(observed);which=np.repeat(np.arange(len(observed)),list(map(len,observed)))
    truth=data[ix]
    keep=masks[ix]>0
    out['reference']=texture(truth)
    for name,images in outputs.items():
        x=np.stack(images)
        y=x[which]
        score=report(truth,y,pal)
        score['foregroundAgreement']=float((truth[keep]==y[keep]).mean())
        score.update(texture(x))
        if name!='mode':
            model=m if name=='neural' else ind
            score['shape']=speed(model,allLines)
            score['fontHash']=digest(model.font.path)
        out[name]=score
    return out
def main(path):
    root=HOME/path
    lock=read(root/'global.json')
    rows,train,pal,data=corpus(HOME/'pilot')
    assert digest(HOME/'pilot/rows.jsonl')==lock['records']
    testids=np.flatnonzero(~train)
    masks=np.memmap(HOME/'pilot/masks.u8',dtype='uint8',mode='r',shape=data.shape)
    mult=lock.get('grid',1)
    selected=oracle(rows,HOME/'b4k2048',lock,4*mult,6*mult)
    out=dict(trainGroups=purity(rows,lock['g'],lock['ids']),conditionalTestGroups=purity(rows,selected[testids],testids),training=len(lock['g']),heldOut=len(testids),models={})
    for name,bank in MODELS:
        folder=root/name;bank=HOME/bank
        x=out['models'][name]={'codec':read(bank/'codec.json')['test']}
        x['masked']=logscore(bank,folder,testids,selected,len(rows))
        x['free']=test(bank,folder,rows,pal,data,masks,testids,selected)
        print(path,name,*(round(x['masked'][k]['nllCommon'],6) for k in ('empirical','neural')),'MAE/F1/isolated/fg/HB ms',*(round(x['free']['neural'][k],5) for k in ('rgbMAE','edgeF1','isolated','foregroundAgreement')),round(x['free']['neural']['shape']['medianMs'],3),flush=True)
        write(root/'metrics.json',out)
if __name__=='__main__':
    for d in sys.argv[1:]:main(d)
