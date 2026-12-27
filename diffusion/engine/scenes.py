"""Fit new scene embeddings and keep all previous neural weights fixed."""
import sys,argparse,json
import numpy as np
from pathlib import Path
from grow import read,save,optimize
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scenic'))
import fields,supplement
settings={**fields.settings,**supplement.settings}

def scene_data(name,index,spec):
    w,h,b=spec['w'],spec['h'],spec['block']
    count=128
    rng=np.random.default_rng(26171+index)
    source=supplement if name in supplement.settings else fields
    seq=np.stack([source.sample(name,272123+257*index+i,w,h,rng) for i in range(count)])
    votes=np.stack([(seq==q).sum(0) for q in range(8)])
    target=((.14*seq.mean(0)+.86*votes.argmax(0))*12+4).astype('float32')
    return target.reshape(h//b,b,w//b,b).transpose(0,2,1,3).reshape(-1,b*b)

def extend(dst,selected):
    spec=read(dst,'spec')
    language=read(dst,'language')
    notes=read(dst,'training')
    base=len(spec['scenes'])
    assert not any(name in spec['scenes'] for name in selected)
    z=np.concatenate([scene_data(name,base+i,spec) for i,name in enumerate(selected)])
    pr=dict(np.load(dst/'projection.npz',allow_pickle=False))
    values,metrics=optimize(pr,z,spec,3)
    checkpoint=dict(np.load(dst/'weights.npz',allow_pickle=False))
    assert np.array_equal(checkpoint['projection.embedding'],pr['embedding'])
    pr['embedding']=np.concatenate([pr['embedding'],values])
    checkpoint['projection.embedding']=pr['embedding']
    np.savez_compressed(dst/'projection.npz',**pr)
    np.savez_compressed(dst/'weights.npz',**checkpoint)
    np.packbits(pr['embedding'],axis=1,bitorder='little').tofile(dst/'learned.bin')
    inks=language.setdefault('sceneInks',{})
    for name in selected:
        row=settings[name]
        slot='s'+str(len(language['scenes']))
        spec['scenes'].append(name)
        language['scenes'].append(name)
        inks[name]=row['palette']
        for alias in row['aliases']:
            if alias not in language['words'] or language['words'][alias][0][0]=='s' or language['words'][alias][1]==2:
                language['words'][alias]=[slot,0]
        language['words']['scene of '+name.replace('-',' ').replace('_',' ')]=[slot,0]
    notes['classes'][1]+=len(selected)
    notes['params']+=values.size
    notes['additionalScenery' if 'newScenery' in notes else 'newScenery']={'settings':len(selected),**metrics}
    save(dst,'training',notes)
    save(dst,'spec',spec);save(dst,'language',language);save(dst,'scenes',spec['scenes'])
    print('New totals',notes['classes'],notes['params'],flush=True)
if __name__=='__main__':
    selected=sys.argv[2:]
    if selected==['--supplement']:selected=supplement.extra
    extend(Path(sys.argv[1]),selected or fields.extra)
