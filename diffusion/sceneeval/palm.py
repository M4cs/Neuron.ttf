"""Frozen local image-only sensitivity checks. Plans are never inputs here."""
from suite import suite,NAMES,groups,labels,inputs,tabulate,write_csv,ROOT,sha,save,read
from local import locate_local
from score import local,CLASS
from record import *
from fault import controlled

def centers(heat):
    b,h,w=heat.shape
    def top(z):
        ind=z.reshape(b,-1).argmax(-1)
        return np.stack([ind%w,ind//w],1)
    a=top(heat)
    dx=abs(np.arange(w)[None,None,:]-a[:,0,None,None])
    dy=abs(np.arange(h)[None,:,None]-a[:,1,None,None])
    b2=top(np.where((dx<=4)&(dy<=4),0,heat))
    return np.stack([a,b2],1)
def contact(s,action,mask,heat):
    points=centers(heat[:,0]);a,b=points.transpose(1,0,2);n=len(mask)
    score=heat[np.arange(n)[:,None],0,points[:,:,1],points[:,:,0]]
    strong=score.min(1)>=.5
    visible=local(mask==4,points,s).all(-1)
    close=local(mask==6,points,s,4,'any').all(-1)
    dx,dy=abs(a-b).T
    car=action=='driving';fish=action=='fishing';bike=action=='riding'
    center=np.rint((a+b)*.5).astype(int)
    hub=local(heat[:,1]>.35,center[:,None],1,2,'any')[:,0]
    span=(car&(abs(dx-10)<=2)&(dy<=6))|(bike&(abs(dx-8)<=2)&(abs(dy-3)<=2))|(fish&(abs(dx-8)<=2)&(abs(dy-4)<=2))
    touch=strong&visible&close
    stats=dict(two_peaks=strong,painted=visible,adjacent=close,local_span=span,paired_touch=touch,
        local_hub=np.where(fish,np.nan,hub),local_contact=touch&span&(hub|fish))
    return stats,points,score

def observations(s,images,action):
    pred=locate_local(s,images)
    a,b,c=pred['masks'];seg=np.where(b==c,b,a)
    stats,points,scores=contact(s,action,seg,pred['peaks'].mean(0))
    runs=[contact(s,action,mask,heat)[0] for mask,heat in zip(pred['masks'],pred['peaks'])]
    for k in ('two_peaks','paired_touch','local_contact'):
        values=np.stack([v[k] for v in runs])
        stats[k+'_agreement']=values.min(0)==values.max(0)
    metrics=list(stats)
    for j in range(2):
        stats[f'h{j}_x']=points[:,j,0];stats[f'h{j}_y']=points[:,j,1]
        stats[f'h{j}_score']=scores[:,j]
    return metrics,stats,points
def pck(points,target):
    error=np.minimum(abs(points-target).max((1,2)),abs(points[:,::-1]-target).max((1,2)))
    return {'pck'+str(k):float((error<=k).mean()) for k in (0,1,2)}

def control(s):
    spec=read(ROOT/'challenge.json');path=ROOT/f'challenge-{s}.u8'
    assert spec['calibration']==ids('calibration').tolist() and spec['scales'][str(s)]['sha256']==sha(path)
    mini=np.memmap(path,mode='r',dtype='u1',shape=tuple(spec['scales'][str(s)]['shape']))
    images=np.concatenate([controlled(s,'calibration'),mini],1).reshape(-1,64*s,96*s)
    conditions=CLASS+spec['order']
    status=np.tile(conditions,len(mini))
    rr=[r for r in records('calibration') for k in conditions]
    action=np.asarray([r['action'] for r in rr])
    keys,out,points=observations(s,images,action)
    _,(_,_,_,truth)=arrays(s,'calibration')
    quality=pck(points[status=='clean'],truth[:,2:4])
    categories={k:{t:tabulate(keys,out,((action==k)|(k=='all'))&(status==t)) for t in conditions} for k in ['all',*PLAN['actions']]}
    save(ROOT/f'palm-{s}.json',dict(groups=categories,quality=quality))
    write_csv(ROOT/f'palm-{s}.csv',rr,dict(treatment=status,**out))
    print(s,quality,{k:[v['paired_touch'],v['local_contact']] for k,v in categories['all'].items()},flush=True)
def panel(k,s):
    d=suite(k)/str(s*96)
    images,source=inputs(d,s)
    rr=labels(d,len(images))
    keys,out,points=observations(s,images,np.asarray([r['action'] for r in rr]))
    group={k:tabulate(keys,out,idx) for k,idx in groups(rr).items()}
    folder=ROOT/'panels'/k
    write_csv(folder/f'palm-{s}.csv',rr,out)
    save(folder/f'palm-{s}.json',dict(groups=group,source=source,code=sha(ROOT/'palm.py'),weights={p.name:sha(p) for p in sorted(ROOT.glob(f'local-{s}-*.pt'))}))
    print(s,k,[[key,*[g[f] for f in ('two_peaks','paired_touch','local_span','local_contact')]] for key,g in group.items() if key in ('all','held','seen','pair/robot/riding')],flush=True)
if __name__=='__main__':
    import sys
    if not sys.argv[1:] or 'control' in sys.argv:
        for s in [2,1]:control(s)
    for name in sys.argv[1:] or NAMES:
        if name!='control':
            for s in [2,1]:panel(name,s)
