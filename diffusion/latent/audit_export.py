"""Verify the entire compiled categorical decision table using NumPy only.

This code does not import PyTorch, the model class or the font compiler.
It consumes the learned arrays in a separate order using float64 arithmetic
and counts thresholds with a strict less-than in the inverse CDF.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['MKL_NUM_THREADS']='1'
from pathlib import Path
import sys,hashlib,json
import numpy as np
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def classify(logits,idx,temp,levels=32):
    a=logits/temp
    a=np.exp(a-a.max(-1,keepdims=True))
    p=a/a.sum(-1,keepdims=True)
    cdf=np.round(np.cumsum(p,axis=-1)*2**40)/2**40
    assert np.allclose(cdf[...,-1],1.)
    q=((np.arange(32)*levels//32)+.5)/levels
    ix=np.stack([(cdf<value).sum(-1) for value in q],axis=-1)
    return np.take_along_axis(idx,ix,axis=-1)
def score(d,target=None):
    m=read(d/'prior.json');fit=read(d/'sampler.json')
    stats=d/'training.npz'
    if not stats.is_file():
        stats=d/'head.npz'
        evidence=read(d/'freeze.json')
        assert evidence['histogram']==sha(stats) and evidence['fittedFrom']==m['training']
    else:
        assert sha(stats)==m['training']
    assert sha(d/'weights.npz')==fit['weights']
    with np.load(stats,allow_pickle=False) as data:
        ct=data['counts'].astype('float64')
        ids=data['support']
    w={k:v.astype('float64') for k,v in np.load(d/'weights.npz',allow_pickle=False).items()}
    write=target is not None
    if write:
        table=np.empty((m['R'],81,32),dtype='<u2')
        independent=np.empty((m['R'],32),dtype='<u2')
    else:
        table=np.fromfile(d/'transition.u16','<u2').reshape(m['R'],81,32)
        independent=np.fromfile(d/'independent.u16','<u2').reshape(m['R'],32)
    ctx=np.array([[i%3,i//3%3,i//9%3,i//27%3] for i in range(81)])
    one=np.eye(3)[ctx].reshape(81,12)
    with np.errstate(divide='ignore'):
        base=np.log(ct/ct.sum(1,keepdims=True))
    errors=0
    for i in range(0,m['R'],48):
        j=slice(i,min(i+48,m['R']))
        inp=np.repeat(w['r.weight'][j,None,:],81,axis=1)
        x=np.concatenate([inp,np.broadcast_to(one,(len(inp),*one.shape))],axis=2)
        for k in [0,2,4]:
            x=x@w[f'net.{k}.weight'].T+w[f'net.{k}.bias']
            if k!=4:x=x/(1+np.exp(-x))
        out=classify(base[j,None,:]+x,ids[j,None,:],fit['temperature'],fit.get('levels',32))
        if write:table[j]=out
        else:errors+=int(np.count_nonzero(table[j]!=out))
    expected=classify(base,ids,fit['temperature'],fit.get('levels',32))
    if write:
        seal=read(d/'export-check.json')
        for name,array,tag in [('transition.u16',table,'transition'),('independent.u16',expected,'baseline')]:
            data=array.tobytes()
            assert hashlib.sha256(data).hexdigest()==seal[tag],('Frozen decision mismatch',d,name)
            (target/name).write_bytes(data)
        print(target,table.size+expected.size,'categorical decisions reproduced from fitted weights and counts',flush=True)
        return
    prior=int(np.count_nonzero(independent!=expected))
    result=dict(checkpoint=sha(d/'weights.npz'),temperature=fit['temperature'],full=table.size,independent=independent.size,
      differences=errors,independentDifferences=prior,transition=sha(d/'transition.u16'),baseline=sha(d/'independent.u16'))
    print(str(d),table.size,errors,'differences, independent',independent.size,prior,'differences',flush=True)
    assert not errors and not prior,result
    (d/'export-check.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
    return result
if __name__=='__main__':
    for directory in sys.argv[1:]:score(Path(directory))
