"""Read-only bridge contract, reserved-world guard and contact interventions."""
from pathlib import Path
from hashlib import sha256
import json,sys
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import varhare as v
def test():
    assert v.controls({})['color']=='blue'
    assert len(v.TRAIN_PAIRS)==12 and len(v.HELD_PAIRS)==4
    assert len({tuple(v.sample_controls(i).values()) for i in range(216)})==216
    result=sha256();n=0;interventions=0
    plans=map(json.loads,(HERE/'pilot/selection.jsonl').read_bytes().splitlines())
    try:
        for i,shot in enumerate(plans):
            row=shot['r'];rabbit=row['rabbit'];bike=row['bike']
            assert v.split_for(rabbit,bike)==row['split']
            assert v.split_for(rabbit,bike,'mountains')!='train'
            record={**row,'actor':'fox','identity':'rabbit'}
            c=v.controls(record,i,rabbit,bike);assert c['actor']=='rabbit'
            x,p,a=v.render(c,i,rabbit,bike)
            assert a==shot['anchors']==v.geometry(c,i,rabbit,bike)
            assert x.dtype==p.dtype==np.uint8 and x.shape==p.shape==(128,192)
            assert np.array_equal(x==16,p==0)
            assert all(v.contact(p,a).values())
            y,q,b=v.render({**row,'facing':'right'},i+11,bike=bike,rabbit=rabbit)
            assert np.array_equal(x[:,::-1],y) and np.array_equal(p[:,::-1],q)
            assert all(b[name]==[95-u,w] for name,(u,w) in a.items())
            result.update(x.tobytes());result.update(p.tobytes());n+=1
            if shot['name']=='pairs':
                for key,target in [('nearGrip','nearContact'),('farGrip','farContact'),('footpeg','footContact'),('seat','seatContact')]:
                    hidden=p.copy();hidden[hidden==v.PARTS[key]]=0
                    assert not v.contact(hidden,a)[target]
                    interventions+=1
        for g in v.FREEZE['worlds']:
            r={'setting':g['setting']}
            args=r,11,g['rabbit'],g['bike']
            eligible=g['split']=='train'
            try:v.render_train(*args)
            except ValueError:
                if eligible:raise
            else:
                if not eligible:raise AssertionError(g)
    finally:v.close()
    print(n,'proofs',interventions,'knockouts',len(v.WORLD_SPLITS),'world controls',result.hexdigest())
    return result.hexdigest()
if __name__=='__main__':test()
