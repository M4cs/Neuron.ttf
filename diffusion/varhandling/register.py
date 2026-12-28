"""Numerical registration pilot using only training hand profiles to center 48×48 objects.
Direct per-silhouette alignment is a source-aware capacity diagnostic. It does not run inside the font.
"""
from audit import *
import varsnacks as vs
SHIFT=np.array([(0,0),(4,0),(-4,0),(0,4),(0,-4),(-4,4),(4,4),(-4,-4),(4,-4)])
def bundle():
    body,imgs=h.load('all')
    fields=[];contacts=[];lip=[];held=[]
    for row,w in zip(body,imgs):
        if row['action']!='eating':continue
        x,y=np.subtract(row['prop'],24)
        fields.append(w[1,y:y+48,x:x+48]!=16)
        contacts.append(np.subtract(row['contacts'],[x,y]))
        lip.append(np.subtract(row['anchors']['mouth'],[x,y]))
        held.append(row['split']=='test')
    return map(np.array,(fields,contacts,lip,held))
def project(obj,fields,contacts,lip):
    xx,yy=np.meshgrid(np.arange(48),np.arange(48))
    finger=np.array([fields&((xx-x[:,None,None])**2+(yy-y[:,None,None])**2<=100) for x,y in contacts.transpose(1,2,0)])
    # Grip measurements are native visible pixels within 10 px of each contact point.
    occ=np.array([distance_transform_edt(~m) for m in obj])
    high=(xx>=(lip[:,0]-6)[:,None,None])&(yy<=(lip[:,1]-9)[:,None,None])
    stack=np.concatenate([finger,np.stack([fields,high])]).astype('f4').reshape(4*len(lip),-1)
    candidates=[]
    for dx,dy in SHIFT:
        w=np.pad(obj,[(0,0),(4,4),(4,4)])[:,4-dy:52-dy,4-dx:52-dx]
        overlap=(stack@w.reshape(len(w),-1).T.astype('f4')).reshape(4,len(lip),len(obj)).transpose(0,2,1)
        gap=occ[:,lip[:,1]-dy,lip[:,0]-dx]
        # The high penalty is for pixels reaching above and inward towards the eye.
        # No face portrait enters the rule.
        cost=(2*np.maximum(0.,8-overlap[:2].min(0))+np.minimum(gap,7.)+.10*overlap[3]+.08*(abs(dx)+abs(dy)))
        candidates.append(np.array([overlap[:2].min(0),gap,overlap[2]/obj.sum((1,2))[:,None],overlap[3],cost]))
    return np.array(candidates).transpose(2,0,3,1)
def score(samples):
    hit,gap,cover,high,_=samples.reshape(-1,5).T
    return dict(n=len(hit),bothHands=round(float(np.mean(hit>0))*100,4),
                minEightPx=round(float(np.mean(hit>=8))*100,4),
                hitLip=round(float(np.mean(gap==0))*100,4),meanGap=round(float(gap.mean()),4),
                worstGap=round(float(gap.max()),4),highPx=round(float(high.mean()),4),
                coverPct=round(float(100*cover.mean()),4))
def main():
    rows,img=vs.load(None);obj=img!=16
    test=np.array([r['split']=='test_design' for r in rows])
    fields,contacts,lip,held=bundle()
    q=project(obj,fields,contacts,lip)
    # Calibrate only with train gestures 0..4. Never optimize against the held gesture.
    cost=q[:,:,~held,-1].mean(-1)
    nouns=np.array([r['noun'] for r in rows])
    choices={}
    choices['center']=np.zeros(len(rows),'i4')
    choices['common']=np.full(len(rows),cost[~test].mean(0).argmin())
    choices['perNoun']=np.array([cost[(nouns==n)&~test].mean(0).argmin() for n in nouns])
    choices['perSilhouette']=cost.argmin(1)
    results={}
    for label,index in choices.items():
        a=q[np.arange(len(q)),index]
        results[label]={'trainingObjectsHeldPose':score(a[~test][:,held]),
                        'heldObjectsHeldPose':score(a[test][:,held]),
                        'shifts':[dict(offset=[int(x),int(y)],train=int(sum(index[~test]==i)),test=int(sum(index[test]==i)))
                                  for i,(x,y) in enumerate(SHIFT) if (index==i).any()]}
        print(label,results[label]['trainingObjectsHeldPose'],results[label]['heldObjectsHeldPose'])
    cal={str(row['id']):list(map(int,SHIFT[i])) for row,i in zip(rows,choices['perSilhouette']) if i and row['split']=='train'}
    pernoun={row['noun']:list(map(int,SHIFT[i])) for row,i in zip(rows,choices['perNoun']) if row['split']=='train'}
    save=dict(silhouettes=sha(img.tobytes()),trainOnlyCorrections=cal,trainOnlyByNoun=pernoun,accuracy=results)
    (ROOT/'registration.json').write_bytes((json.dumps(save,sort_keys=True,indent=2)+'\n').encode())
if __name__=='__main__':main()

