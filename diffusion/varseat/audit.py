"""Frozen source checks and all-pairs registration audit. CPU only."""
from preview import *
from hashlib import sha256
from scipy.ndimage import label
def sha(b):return sha256(b).hexdigest()
def digest(data):return sha(json.dumps(data,sort_keys=True,separators=(',',':')).encode())
def save(key,obj,check):
    data=(json.dumps(obj,indent=2,sort_keys=True)+'\n').encode()
    if check:assert (ROOT/key).read_bytes().replace(b'\r\n',b'\n')==data,key
    else:(ROOT/key).write_bytes(data)
def training(check=False):
    r,z=s.load(None)
    assert len(r)==55 and z.shape==(55,2,128,192) and z.dtype==np.uint8 and z.min()==0 and z.max()==16
    assert not (z[:,:,[0,-1]]!=16).any() and not (z[:,:,:,[0,-1]]!=16).any()
    assert len({sha(x.tobytes()) for x in z})==55
    for j,(v,pics) in enumerate(zip(r,z)):
        assert s.controls(v)==v and v['id']==j and not any(k%2 for k in v['face'])
        assert 36<=v['face'][0]<=156 and 32<=v['face'][1]<=96
        assert all(pics[1,y,x]!=16 for x,y in v['contacts'])
        assert all(label(q!=16,np.ones((3,3),bool))[1]==1 for q in pics)
    meta=dict(shape=list(z.shape),unique=55,rows=digest(r),pixels=sha(z.tobytes()),palette=s.PALETTE.tolist(),
        source={n:sha((ROOT/n).read_bytes().replace(b'\r\n',b'\n')) for n in ['__init__.py','art.py','ink.py','pose.py']},split={})
    for split in ('train','test'):
        rows,x=s.load(split)
        for item,t in zip(rows,x):
            assert item['split']==split and r[item['id']]==item and np.array_equal(z[item['id']],t)
        meta['split'][split]=dict(count=len(rows),gestures=sorted(set(q['gesture'] for q in rows)),
            shape=list(x.shape),pixels=sha(x.tobytes()),rows=digest(rows))
    assert meta['split']['train']['pixels']=='6b25d01714b6d2eeb751c8094eb9491b0be2b28210c53e847faf89286b7dfc2d'
    save('freeze.json',meta,check)
    return r,z
def stat(a):
    return dict(count=len(a),min=round(float(min(a)),6),mean=round(float(np.mean(a)),6),max=round(float(max(a)),6))
def review(check=False):
    rider,labels=training(check)
    rows,scenes=mounts.load(None)
    assert np.array_equal(mounts.PALETTE,s.PALETTE)
    heads_=heads()
    aggregate=dict(all=[],held=[],pose4=[],byType={q:[] for q in s.DESIGNS})
    zones=dict(hand=[],foot=[],saddleBack=[])
    faces=[];combinations=0;obscured=0;eyes=0;joined=0;minimum=[]
    for q,(rear,front) in zip(rider,labels):
        for k,pic in enumerate(heads_[q['design']]):
            head=stamp(q,pic)
            faces.append(100*np.mean(front[head!=16]!=16))
            assert np.count_nonzero((rear!=16)&(head!=16))>0
            for r,m in zip(rows,scenes):
                combinations+=1
                view=(front!=16)|(head!=16)
                ex,ey=r['eye']
                eyes+=int(view[ey,ex])
                obscured+=int(view[ey-2:ey+3,ex-2:ex+3].any())
                if k:continue
                assert all(q[key]==r[key] for key in zones)
                for key,a in zones.items():
                    u,v=q[key];a.append(int(np.sum((m[v-2:v+3,u-2:u+3]!=16)&(front[v-2:v+3,u-2:u+3]!=16))))
                visible=(m==16)&(rear!=16)
                overlap=int(np.count_nonzero(visible&(head!=16)))
                minimum.append(overlap)
                joined+=int(overlap>0)
                lost=100*float(np.mean(view[m!=16]))
                aggregate['all'].append(lost)
                aggregate['byType'][q['design']].append(lost)
                if q['split']=='test':
                    aggregate['pose4'].append(lost)
                    if r['split']=='test':aggregate['held'].append(lost)
    out=dict(mountSource=sha(scenes.tobytes()),mountRows=digest(rows),riders=len(rider),mounts=len(rows),pairs=len(minimum),
        contacts={k:stat(v) for k,v in zones.items()},bodyPortraitOverlap=stat(minimum),bodyAttached=joined,
        mouthAndEyeCaveat='5x5 around mount eye, and rider head area including any hat or beard.',
        pairsIncludingPortraitVariants=combinations,coveredMountEyeCenters=eyes,overlapEyeWindow=obscured,
        headOcclusionPct=stat(faces),mountOcclusionPct={k:stat(v) if k!='byType' else {d:stat(t) for d,t in v.items()} for k,v in aggregate.items()},
        portraits={d:sha(np.stack(p).tobytes()) for d,p in heads_.items()})
    assert all(min(a)>0 for a in zones.values()) and joined==len(minimum) and not eyes
    save('audit.json',out,check)
    print('matched',len(minimum),out['contacts'],'head',out['headOcclusionPct'],'eyes',eyes,obscured,combinations,'attach',out['bodyPortraitOverlap'])
    print('carrier occluded percent',out['mountOcclusionPct']['all'],out['mountOcclusionPct']['held'])
if __name__=='__main__':review('--check' in sys.argv)

