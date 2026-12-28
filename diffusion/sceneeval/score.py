"""Predeclared visual tests. Predictions use only pixels. Reference fields enter here."""
import csv
from predict import *
from shine import relit
CLASS=['clean','offset','front','depth']
CATEGORIES=['backdrop','actor body','equipment','foreground','hand','foot','control','eye']
def local(arr,points,s,radius=0,mode='center'):
    # B x H x W boolean image sampled around B x K x 2 native coordinates.
    span=np.arange(-s*radius,s*(radius+1))
    x=points[:,:,0,None,None]*s+span[None,None,None,:]
    y=points[:,:,1,None,None]*s+span[None,None,:,None]
    hit=arr[np.arange(len(arr))[:,None,None,None],y.clip(0,64*s-1),x.clip(0,96*s-1)]
    count=hit.sum((-2,-1))
    if mode=='any':return count>0
    if mode=='count':return count
    return 2*count>=hit.shape[-2]*hit.shape[-1]

def geometry(s,mask,points,action):
    # A palm must be visible, near an actual control and in the right
    # relative position. Gear includes wheels and controls, but not hands.
    role=ROLES[mask]
    palm=local(mask==4,points[:,2:4],s).all(-1)
    control=local(mask==6,points[:,2:4],s,4,'any').all(-1)
    anchors=local(role==2,points[:,9:11],s,1,'any').all(-1)
    eye,hip,near,far,nfoot,ffoot,neck,ne,fe,hub,tip=points.transpose(1,0,2)
    nx,ny=(near-hub).T;fx,fy=(far-hub).T
    dx,dy=(near-far).T
    sign=np.where(dx<0,-1,1)
    car=action=='driving';bike=action=='riding';fish=action=='fishing'
    align_car=(abs(abs(dx)-10)<=2)&(abs(nx+fx)<=3)&(abs(ny+fy)<=3)&(abs(dy)<=6)&(nx*fx<0)
    align_bike=(abs(abs(dx)-8)<=2)&(abs(dy-3)<=2)&(abs(nx+fx)<=3)&(abs(ny+fy-1)<=3)&(nx*fx<0)
    align_fish=(abs(abs(dx)-8)<=2)&(abs(dy-4)<=2)&(fx*sign>=15)&(fy>=7)&(abs(hub[:,0]-tip[:,0])<=5)&(hub[:,1]<tip[:,1])
    align=(align_car&car)|(align_bike&bike)|(align_fish&fish)
    joint=align&palm&control
    # Occlusion is evaluated independently using ownership of predicted
    # centers. Fishing adds a projected thigh/deck intersection test.
    under=local(role==2,points[:,[1,4,5]],s)
    visible=local(role==1,points[:,[4,5]],s)
    deck=hip.copy()
    deck[:,0]-=sign*2;deck[:,1]+=3
    thigh=local(role==1,deck[:,None],s,2,'count')[:,0]>=3*s*s
    depth_car=under.all(-1)
    depth_bike=under[:,2]&visible[:,0]
    depth_fish=visible.all(-1)&thigh
    depth=(depth_car&car)|(depth_bike&bike)|(depth_fish&fish)
    pose=((hip[:,1]-eye[:,1])>=9)&((hip[:,1]-eye[:,1])<=30)&((hip[:,1]-neck[:,1])>=6)&(near[:,1]<hip[:,1])&(far[:,1]<hip[:,1])
    return dict(palms=palm,near_control=control,gear_endpoints=anchors,grip_geometry=align,contact=joint,
                occlusion=depth,posture=pose,physical=joint&depth&pose&anchors)

def resolved(r):
    v={k:r.get(k) for k in FIELDS}
    if not v['object']:v['object']=PLAN['objects'][r['action']]
    if not v['pose']:v['pose']=PLAN['poses'][r['action']]
    if v['bodyPaint'] is not None:v['bodyPaint']=str(v['bodyPaint'])
    return v
def measurements(s,pix,rr,pred):
    truth=[resolved(r) for r in rr]
    out={};metrics=[];expected={}
    def add(k,x):
        assert x.shape==(len(rr),)
        metrics.append(k);out[k]=x
    def classify(k,values,target,keys):
        # Consensus by mean probability. Separate unanimity reports instability.
        label=values.mean(0).argmax(-1)
        out['read_'+k]=np.asarray(keys)[label]
        expected[k]=target
        keep=np.isin(target,keys)
        add(k,np.where(keep,out['read_'+k]==target,np.nan))
        add(k+'_agreement',(values.argmax(-1)==label[None]).all(0))
        out[k+'_prob']=values.mean(0).max(-1)
    head=np.split(pred['scores'],np.cumsum(SIZES)[:-1],axis=2)
    for k,values in zip(FIELDS,head):
        classify(k,values,np.asarray([r[k] for r in truth],object),VOCAB[k])
    highlights=relit(s,pix,pred['masks'])
    for j,k in enumerate(('actor_light','gear_light')):
        classify(k,highlights[:,:,j],expected['light'],VOCAB['light'])
    geo=[geometry(s,m,p,expected['action']) for m,p in zip(pred['masks'],pred['points'])]
    for k in geo[0]:
        values=np.stack([g[k] for g in geo])
        add(k,values.sum(0)>=2)
        add(k+'_agreement',values.min(0)==values.max(0))
    faults=pred['faults']
    winners=faults.mean(0).argmax(-1)
    out['read_control']=np.asarray(CLASS)[winners]
    for i,k in enumerate(CLASS):add('as_'+k,winners==i)
    add('control_agreement',(faults.argmax(-1)==winners[None]).all(0))
    out['p_clean']=faults.mean(0)[:,0]
    out['grip_peak']=pred['peak'][:,:,2:4].mean(0).min(1)
    for j,k in enumerate(PARTS):
        for axis,name in enumerate('xy'):out[k+'_'+name]=np.median(pred['points'][:,:,j,axis],axis=0).astype(int)
    for k,v in dict(character_object=['actor','object'],character_pose=['actor','action','pose'],
        subject_action_gear=['actor','action','object'],setting_light=['setting','light'],
        actor_and_gear_light=['actor_light','gear_light'],interacts=['actor','action','object','physical'],
        semantic=['actor','action','object','color','setting','light','view']).items():
        add(k,np.prod([out[item] for item in v],axis=0))
    return metrics,out

def tabulate(metrics,out,index):
    d={'n':int(np.asarray(index).sum())}
    for k in metrics:
        z=out[k][index]
        den=int(np.isfinite(z).sum())
        if den:
            d[k]=round(float(np.nanmean(z)),6)
            if den<d['n']:d[k+'_n']=den
    return d
def write_csv(path,rr,values):
    cols='id tape prompt parsed actor action object pose gesture color design bodyPaint facing setting light view'.split()
    with path.open('w',encoding='utf8',newline='') as fd:
        w=csv.writer(fd,lineterminator='\n')
        w.writerow(['target_'+k for k in cols]+list(values))
        for i,r in enumerate(rr):w.writerow([r.get(k,'') for k in cols]+[v[i] for v in values.values()])
