"""Recreate training regressands. Validation shifts are never used here."""
from pathlib import Path
import sys,json
import numpy as np
from grow import read,observations,HUB
import scenes
def targets(src):
    spec=read(src,'spec')
    W,H,B=spec['w'],spec['h'],spec['block']
    ref=HUB/('prism' if W==72 else 'ultra')/'out'
    train=read(ref,'training')['examplesPerClass']
    raw=HUB/'expand'/'out'
    prefix=read(ref,'subjects');settings=read(ref,'scenes')
    assert spec['subjects'][:len(prefix)]==prefix
    assert spec['scenes'][:len(settings)]==settings
    def pack(x):return x.reshape(-1,H//B,B,W//B,B).transpose(0,1,3,2,4).reshape(-1,B*B)
    def regress(part,levels,beta):
        data=np.load(ref/(part+'-data.npy'),mmap_mode='r')[:,:train]
        levels=np.array(levels,dtype=np.float32)
        blocks=[]
        for i in range(0,len(data),90):
            sample=data[i:i+90]
            counts=np.stack([(sample==k).sum(1,dtype=np.uint16) for k in range(len(levels))])
            avg=np.einsum('ityx,i->tyx',counts.astype('float32')/train,levels)
            mode=levels[counts.argmax(0)]
            blocks.append(pack(avg*beta+mode*(1-beta)))
        return np.concatenate(blocks)
    print('Computing base class targets',len(prefix),len(settings),flush=True)
    results=[regress('object',[0,12,23,34,45,56,67,78,89],.089 if W==72 else .055)]
    shapes=read(raw,'shapes' if W==72 else 'extra84')
    shapes.update({r['name']:r['shape'] for r in read(raw,'actions' if W==72 else 'actions84')})
    for j,key in enumerate(spec['subjects'][len(prefix):],len(prefix)):
        block,_=observations(j,shapes[key],spec)
        results.append(block)
        if j%250==0:print('Reconstructed',j+1,flush=True)
    results.append(regress('scene',[4,16,28,40,52,64,76,88],.185 if W==72 else .16))
    for j,name in enumerate(spec['scenes'][len(settings):],len(settings)):
        results.append(scenes.scene_data(name,j,spec))
    z=np.concatenate(results).astype(np.float32)
    assert z.shape==((len(spec['subjects'])+len(spec['scenes']))*spec['blocks'],B*B)
    return z
if __name__=='__main__':
    src=Path(sys.argv[1]);x=targets(src)
    np.save(sys.argv[2],x);print('Prepared',x.shape,x.min(),x.max())
