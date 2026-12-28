"""Small CPU reproduction of the trained varsemantic Concept field for inspection."""
from pathlib import Path
import os,json
for k in ('OPENBLAS','MKL','NUMEXPR','OMP'):os.environ[k+'_NUM_THREADS']='1'
import numpy as np
from hashlib import sha256
HERE=Path(__file__).resolve().parent
D=HERE.parent
CHECKPOINT=D/'latent/detail/vardata/nouns'
CHECKSUM='cfbc14ee1a3c88997debaa40ead96ee705bc5462bb51a358eae5ade38a9dd7bd'
def load():
    d=CHECKPOINT
    meta=json.loads((d/'noun.json').read_bytes())
    assert sha256((d/'noun.npz').read_bytes()).hexdigest()==meta['checkpoint']==CHECKSUM
    assert sha256((d/'lexicon.json').read_bytes()).hexdigest()==meta['labels']
    lex=json.loads((d/'lexicon.json').read_bytes())
    with np.load(d/'noun.npz') as pack:a={k:pack[k] for k in pack}
    def field(i):
        # Match varsemantic.Concept.forward and its 2x2 output permutation.
        attr=[a['coarse.weight'][i*384+a['cells']]]
        for key,idx in [('label',i),('category',a['context'][i])]:
            v=a[key+'.weight'][idx]
            attr.append(np.broadcast_to(v,(1536,len(v))))
        x=np.hstack([*attr,a['corner.weight'][a['side']],a['axis']])
        for j in (0,2,4,6):
            u='head.'+str(j)
            x=x@a[u+'.weight'].T+a[u+'.bias']
            if j<6:x=x/(1+np.exp(np.clip(-x,-80,80)))
        x=x.reshape(32,48,2,2,17).transpose(0,2,1,3,4).reshape(64,96,17)
        x=np.exp(x-x.max(-1,keepdims=True))
        return x/x.sum(-1,keepdims=True)
    return lex,field

