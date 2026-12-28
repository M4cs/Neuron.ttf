"""Use training-only actor and gear indices to audit facing, floor placement and edge contrast. No composites are used for fitting."""
from review import *
from collections import defaultdict
from hashlib import sha256
def digest(p):return sha256(p.read_bytes()).hexdigest()
def clearance():
    scene=HERE.parent/'scenestudy/out2x'
    over=HERE.parent/'latent/detail/overparts/train.jsonl'
    split=HERE.parent/'latent/detail/unibank/split.json'
    data=json.loads(split.read_bytes())
    ids=set(data['index']['overland']['train'])
    lock=json.loads((scene/'manifest.json').read_bytes())
    for name in ['scenes.u8','masks.u8']:assert lock['hashes'][name]==digest(scene/name)
    frames=np.memmap(scene/'scenes.u8',dtype='u1',mode='r').reshape(-1,128,192)
    masks=np.memmap(scene/'masks.u8',dtype='u1',mode='r').reshape(-1,128,192)
    controls=[json.loads(x) for x in over.read_bytes().splitlines()]
    assert len(controls)==len(ids)==1728
    def paint(row,design,seed,setting=None):
        assert row['split']=='train' and row['id'] in ids
        cfg=dict(row,setting=setting or row['setting'])
        assert [row['actor'],row['action'],cfg['setting']] not in data['excluded']
        d=DESIGNS[cfg['setting']]['train'][design]
        new=render(cfg,seed,d)
        src=frames[row['id']]
        mask=masks[row['id']]
        if row['facing']=='right':src=src[:,::-1];mask=mask[:,::-1]
        keep=(mask==1)|(mask==2)
        return src,keep,np.where(keep,src,new)
    def border(frame,mask):
        count=0;seen=0
        for axis in (0,1):
            v=np.diff(mask,axis=axis)
            count+=int(v.sum())
            seen+=int(np.count_nonzero((np.diff(frame,axis=axis)!=0)&v))
        return seen/count
    measures=defaultdict(list)
    for row in controls:
        j=row['id']
        old,active,new=paint(row,j%5,732+j)
        values=[border(old,active),border(new,active)]
        for group in ['all',row['setting'],row['action']]:measures[group].append(values)
    records={}
    for k,v in measures.items():
        a=np.array(v)
        records[k]=dict(n=len(v),original=float(a[:,0].mean()),new=float(a[:,1].mean()),newP05=float(np.quantile(a[:,1],.05)))
    cases=[];captions=[]
    chosen=[
     ('fox','riding','mountains','sunset',0,7387),('robot','driving','sea cliffs','daylight',1,22),
     ('toad','riding','city','moonlight',0,22),('fox','fishing','cherry grove','daylight',2,8),
     ('toad','driving','cherry pond','sunset',2,133),('fox','riding','pine lake','daylight',2,31),
     ('robot','fishing','harbor','sunset',0,52),('robot','driving','canal','moonlight',4,60),
     ('robot','fishing','mountains','daylight',3,4),('toad','riding','sea cliffs','sunset',4,27),
     ('fox','riding','mountains','moonlight',2,339),('toad','driving','city','sunset',3,149)]
    for actor,action,place,light,design,seed in chosen:
        r=next(v for v in controls if v['actor']==actor and v['action']==action and v['view']=='profile' and v['light']==light and v['facing']=='left')
        original,active,frame=paint(r,design,seed,place)
        d=DESIGNS[place]['train'][design]
        cases.append((f'{actor} / {d} / {light}',frame))
        captions.append(dict(id=r['id'],design=d,seed=seed,setting=place))
    panel(cases,'clearance')
    report=dict(contrast=records,labels=captions,shots=digest(HERE/'clearance.png'),
        inputs={name:digest(path) for name,path in [('overland',over),('unibank',split),('scene',scene/'manifest.json')]})
    (HERE/'clearance.json').write_bytes((json.dumps(report,indent=2,sort_keys=True)+'\n').encode())
    print(records)
if __name__=='__main__':clearance()
