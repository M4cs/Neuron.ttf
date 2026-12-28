"""Compare the two outputs on the exact same prompt text and trace.
Cross-resolution overlap is an agreement measure, not agreement with truth."""
from data import *
import itertools,csv
PROTOCOL=read(ROOT/'protocol.json')
def error(low,high):
    b=high.reshape(-1,64,2,96,2)
    a,b1,c,d=(b[:,:,i,:,j] for i,j in [(0,0),(0,1),(1,0),(1,1)])
    mixed=(a!=b1)|(a!=c)|(a!=d)
    wrong=(low[:,:,None,:,None]!=b).mean(axis=(1,2,3,4))
    return dict(nonuniform=mixed.mean(axis=(1,2)),nearest_error=wrong)
def iou(a,b):
    return (a&b).sum(axis=(-2,-1))/np.maximum(1,(a|b).sum(axis=(-2,-1)))
def roles(s):
    runs=[]
    for seed in PROTOCOL['probe_seeds']:
        with np.load(ROOT/f'shaped-{s}-{seed}.npz') as f:runs.append(f['seg'])
    # Majority only. Never assume an actor when all three labels differ.
    votes=np.stack(runs)
    return [(votes==tag).sum(0)>=2 for tag in (1,2)]
def pose_disagreement(x):
    assert len(x)==32
    canonical=x.copy()
    for i in range(32):
        if i%16>=10:canonical[i]=x[i,:,::-1]
    paired=iou(canonical[:16],canonical[16:])
    across=np.array([1-float(iou(canonical[i+k],canonical[j+k])) for i,j in itertools.combinations(range(16),2) for k in (0,16)])
    return dict(across_pose_distance=float(across.mean()),same_pose_distance=float((1-paired).mean()))
def main():
    shape=read(ROOT/'shaped.json')
    assert shape['paired_numerical_trajectories']
    records=rows(ROOT/'shaped.jsonl')
    images=[np.memmap(ROOT/f'shaped-{s}.u8',dtype=np.uint8,mode='r',shape=tuple(shape['scales'][str(s)]['shape'])) for s in (1,2)]
    compare=error(*images)
    a,b=roles(1),roles(2)
    for k,lo,hi in zip(('actor','gear'),a,b):
        compare[k+'_mask_agreement_iou']=iou(lo.repeat(2,1).repeat(2,2),hi)
    scorers=[]
    for s in [1,2]:
        with (ROOT/f'scores-{s}.csv').open(encoding='utf8') as f:scorers.append(list(csv.DictReader(f)))
    for label in ('actor','pose','action','color','design','paint','fault'):
        compare[label+'_prediction_agreement']=np.array([x[label+'_pred']==y[label+'_pred'] for x,y in zip(*scorers)])
    groups={k:np.where([r['split']==k for r in records])[0] for k in ('held','seen')}
    groups.update({str(case):np.arange(case*32,(case+1)*32) for case in range(12)})
    results={}
    for name,subset in groups.items():
        r=results[name]={k:float(x[subset].mean()) for k,x in compare.items()}
        r['n']=len(subset)
        r['distinct_visible_low']=len({records[i]['visible_1'] for i in subset})
        r['distinct_visible_high']=len({records[i]['visible_2'] for i in subset})
        if len(subset)==32:
            r['actor_1x']=pose_disagreement(a[0][subset])
            r['actor_2x']=pose_disagreement(b[0][subset])
            r['planned_designs']=sorted({records[i]['design'] for i in subset})
    store(ROOT/'paired.json',results)
    print('Held',results['held'])
    print('Toad',results['0'])
if __name__=='__main__':main()
