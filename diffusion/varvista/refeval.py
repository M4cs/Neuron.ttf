"""Paired continuation proof, locked test panels and source resemblance checks."""
from metrics import BASE,sha,dump,read,classes,frozen,ref,summary,pool,np,os
from proof import board,HERE,display,panels
from refdata import REF,TARGETS,child,audit_source
import argparse,datetime,json,math,subprocess,time
from pathlib import Path
import model as p
import torch
from postfit import interval,TIMES,K,GUIDE,SEEDS
from refine import hashes,shape_error
from train import gpu,utc
ARM=('base','focus1','control1')
PAIRED=child('paired')
FILES=('refeval.py','refboard.mjs','metrics.py','copies.py','postfit.py','proof.py','refchecks.py','refinputs.py')
PLAN=PAIRED/'protocol.json'
def digest(path):
    from hashlib import sha256
    h=sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(4<<20),b''):h.update(block)
    return h.hexdigest()
def code():return {**hashes(),**{k:digest(HERE/k) for k in FILES}}
def plan():
    PAIRED.mkdir(exist_ok=True,parents=True)
    assert not PLAN.exists() and all(not child(k).exists() for k in ARM[1:])
    inputs=read(child('inputs-focused')/'audit.json')
    rec=dict(utc=utc(),inputs=inputs,arms=ARM,dataset='focused',targets=TARGETS,seed=626142,batch=56,steps=12000,
       drop=.14,mask='Training target viewScore >= 0.7, weight by focusWeight before 3/n cap',
       control='Same train hashes, sample plan, initial weights, optimizer and noise. Focus1 adds both shape and feature terms.',
       primary='Held velocity MSE on target rows at t=.3,.5,.7 and paired difference by source groups',
       checks=['Frozen indexed test order and pixel hashes','Changes on flowers and non-targets',
          'Paired label swaps and null at t=.1,.3,.5,.7,.9','Fixed 32 seeds at three CFG values',
          'Exhaustive 12-transform source resemblance against all exposed unique crops for the four target classes'],
       caution='Repeated holdout. Classifier features are an optimization target so class-probe agreement is not independent.',
       config=dict(t=TIMES,sampleSteps=K,guide=GUIDE,seeds=SEEDS.tolist()),code=code())
    dump(PLAN,rec)
    print('Locked',PLAN,digest(PLAN))
def validate():
    rec=read(PLAN)
    assert rec['code']==code()
    state=frozen()
    entries={'base':state};data={}
    for k,mode in zip(ARM[1:],('features','control')):
        d=child(k)
        m=read(d/'provenance.json')
        f=read(d/'frozen.json')
        assert rec['utc']<f['timestamp']
        assert f['teacher']==digest(d/'teacher.pt') and f['parentSha']==state['teacher']
        assert f['step']==12000 and f['classes']==state['classes']
        assert m['config']['mode']==mode and m['config']['dataset']==rec['dataset']
        assert m['config']['seed']==rec['seed'] and m['config']['batch']==rec['batch']
        assert m['config']['drop']==rec['drop']
        assert m['sourceHashes']==hashes()
        data[k]=m;entries[k]=f
    a,b=data.values()
    assert a['data']==b['data']
    assert a['data']['planSHA256']==rec['inputs']['schedule']
    assert a['data']['commons']['trainHash']==rec['inputs']['teacherInputs']
    assert all(a['config'][k]==v for k,v in b['config'].items() if k!='mode')
    assert entries['focus1']['draws']==entries['control1']['draws']
    assert entries['focus1']['streamHash']==entries['control1']['streamHash']
    assert read(BASE/'postfit.json')['frozen']==state
    return entries,a['data']
def emit(k,**arrays):
    fn=PAIRED/(k+'.npz')
    with fn.with_suffix('.tmp').open('wb') as z:np.savez(z,**arrays)
    os.replace(fn.with_suffix('.tmp'),fn)
def render(folder,*boards):
    subprocess.run(['node','refboard.mjs',folder],cwd=HERE,input=json.dumps(boards).encode(),check=True)
def preview(name):
    run=child(name);path=sorted(run.glob('panel-*.npz'))[-1]
    key,a,step,n,labels=panels(path)
    assert tuple(labels)==classes()
    _,base,_,_,_=panels(sorted(BASE.glob('panel-*.npz'))[-1])
    names=list(map(display,labels))
    targets=[labels.index(k) for k in TARGETS]
    merged=np.stack([base[2,targets],a[2,targets]],2)
    render(name,board(key+'-paired','Vista / '+name+' / '+str(step),
        'PRIVATE / OFFLINE / CFG 2.5 / 32 DDIM STEPS / SEED 41 903 18910 / IDENTICAL NOISE IN EACH PAIR',
        ['BASE',name]*3,list(TARGETS),merged))
    cols=['CFG '+str(c)+' / '+str(s) for c in GUIDE for s in (41,903,18910)]
    for i in range(0,len(labels),7):
        z=a[:,i:i+7].transpose(1,0,2,3,4,5)
        render(name,board(key+'-'+str(1+i//7),'Vista / '+name+' / '+str(step),
            'PRIVATE / OFFLINE / SAME SEEDS DOWN COLUMNS / 96 X 64 RGB / 32 DDIM STEPS',
            cols,names[i:i+7],z))
    print('Private comparison',run/(key+'-paired.png'))

@torch.no_grad()
def denoise(net,labels,x):
    assert labels.shape==(len(x),) and len(x)>527
    values=np.empty((len(labels),len(TIMES),3),dtype='f')
    geometry=np.empty((len(labels),len(TIMES)),dtype='f')
    # Exactly the same batch boundaries, wrong labels and perturbations as postfit.py.
    for first,last,offset,count in [(0,527,0,5),(527,len(labels),5,len(net.classes)-5)]:
        for j in range(first,last,24):
            sl=slice(j,min(last,j+24));num=len(x[sl])
            eps=p.initial_noise(515000+np.arange(j,j+num),'cuda')
            y=torch.as_tensor(labels[sl],device='cuda')
            wrong=(y-offset+1+(torch.arange(j,j+num,device='cuda')%max(1,count-1)))%count+offset
            cond=torch.cat([y,wrong,torch.full_like(y,net.null)])
            clean=torch.as_tensor(x[sl],device='cuda').permute(0,3,1,2)/127.5-1
            for ti,t in enumerate(TIMES):
                a=math.cos(math.pi*.5*t);s=math.sin(math.pi*.5*t)
                noisy=a*clean+s*eps;target=a*eps-s*clean
                v,_,_=p.estimate(net,noisy.repeat(3,1,1,1),t,cond)
                geometry[sl,ti]=shape_error((a*noisy-s*v[:num]).clamp(-1,1),clean).cpu().numpy()
                v=v.view(3,num,3,64,96)
                values[sl,ti]=((v-target[None])**2).mean((2,3,4)).transpose(0,1).cpu().numpy()
    return values,geometry
def sheet(pred,y,seeds,g):
    names=classes()
    for scope in (TARGETS,('daisy','sunflowers','panda','train','airplane','forest','sunset')):
        for tag in (1.7,2.5):
            arr=[]
            for k in scope:
                ids=np.flatnonzero((y==names.index(k))&(g==tag))[:3]
                assert np.array_equal(seeds[ids],SEEDS[:3])
                arr.append(np.stack([samples[ids] for samples in pred],1))
            label='targets' if scope==TARGETS else 'retention'
            render('paired',board(label+'-'+str(int(tag*10)),'Vista / '+label+' / same seeds',
                'PRIVATE / OFFLINE / DDIM 40 / CFG '+str(tag)+' / THREE MATCHED SEEDS 318100 318101 318102 / IN ORDER',
                ['BASE','FOCUS','CONTROL']*3,list(map(display,scope)),np.array(arr)))
@torch.no_grad()
def sample():
    if (PAIRED/'generated.json').exists():raise RuntimeError('Samples were already frozen')
    states,meta=validate()
    gpu()
    names=classes()
    with np.load(BASE/'samples.npz',allow_pickle=False) as z:
        x,y,seeds,g=(z[k] for k in ('pix','labels','seeds','guidance'))
        assert tuple(z['classes'])==names and int(z['steps'])==K
    assert sha(x)==read(BASE/'postfit.json')['generated']['samples']
    with np.load(BASE/'denoise.npz') as z:base_mse=z['mse'][1].copy()
    hold,yh,hx=ref('test')
    metrics=[];shapes=[];pred=[]
    for k in ARM:
        d=BASE if k=='base' else child(k)
        net=p.load(d/'teacher.pt')
        assert net.classes==names
        e,b=denoise(net,yh,hx)
        if k=='base':
            if not np.allclose(e,base_mse,atol=1.e-6,rtol=1.e-5):
                raise RuntimeError('Baseline mismatch. Do not mix batch conventions.')
            new=x
        else:
            chunks=[]
            for j in range(0,len(y),32):
                sl=slice(j,j+32)
                assert np.all(g[sl]==g[j])
                chunks.append(p.draw(net,y[sl],seeds[sl],steps=K,cfg=float(g[j])))
            new=np.concatenate(chunks)
        metrics.append(e);shapes.append(b);pred.append(new)
        print('Frozen samples',k,sha(new),'held MSE',e[:,:,0].mean(),flush=True)
    sheet(pred,y,seeds,g)
    emit('samples',pix=np.stack(pred),arms=ARM,labels=y,seeds=seeds,guidance=g,steps=K,classes=names)
    emit('test',mse=np.stack(metrics),shape=np.stack(shapes),heldLabels=yh,arms=ARM,t=TIMES)
    dump(PAIRED/'generated.json',dict(teacher={k:st['teacher'] for k,st in states.items()},
        hashes=[sha(z) for z in pred],streamHash=states['focus1']['streamHash'],plan=meta['planSHA256'],
        primaryGuide=1.7,peakMiB=int(torch.cuda.max_memory_reserved()/2**20),utc=utc()))
def outcomes(data,groups):
    assert data.shape==(3,len(groups))
    return dict(base=float(data[0].mean()),focus=float(data[1].mean()),control=float(data[2].mean()),
      focusMinusControl=interval(data[1]-data[2],groups),focusMinusBase=interval(data[1]-data[0],groups),
      controlMinusBase=interval(data[2]-data[0],groups))
def held_summary():
    with np.load(PAIRED/'test.npz') as z:
        mse,zshape,y=z['mse'],z['shape'],z['heldLabels']
        assert tuple(z['arms'])==ARM and tuple(z['t'])==TIMES
    rows,labels,_=ref('test')
    assert np.array_equal(y,labels)
    groups=np.array([r['cluster'] for r in rows])
    names=classes()
    target=np.isin(labels,[names.index(k) for k in TARGETS])
    scopes={'target':target,'flowers':y<5,'otherNew':(~target)&(y>=5),'all':y>=0}
    scopes.update({k:y==i for i,k in enumerate(names)})
    out={}
    for key,j in scopes.items():
        groups_here=groups[j]
        if not len(groups_here):continue
        x=mse[:,j]
        score=lambda v:outcomes(v,groups_here)
        out[key]=dict(n=int(j.sum()),midVelocity=score(x[:,:,1:4,0].mean(2)),allVelocity=score(x[:,:,:,0].mean(2)),
             wrongMinusCorrect=score((x[:,:,:,1]-x[:,:,:,0]).mean(2)),
             absentMinusCorrect=score((x[:,:,:,2]-x[:,:,:,0]).mean(2)),
             midGeometry=score(zshape[:,j,1:4].mean(2)))
    return out

def train_union(meta):
    from refdata import ROOT
    train,_,x=ref('train')
    known={r['resized'] for r in train}
    source=Path(meta['path'])
    assert digest(source/'rows.json')==meta['commons']['rows']
    selected={int(i) for i in meta['commons']['trainIds']}
    additional=[r for r in read(source/'rows.json') if r['index'] in selected and r['resized'] not in known]
    assert all(r['split']=='train' for r in additional)
    if not additional:return train,x
    raw=np.load(source/'pixels.npy',allow_pickle=False,mmap_mode='r')
    extra=[]
    for i in range(0,len(additional),96):
        batch=additional[i:i+96]
        im=raw[[r['index'] for r in batch]]
        assert all(sha(img)==r['resized'] for img,r in zip(im,batch))
        extra.append(pool(im,2))
    return train+additional,np.concatenate([x,*extra])
def resemblance(meta):
    from copies import transformed
    rows,train=train_union(meta)
    with np.load(PAIRED/'samples.npz') as z:
        target=np.isin(z['labels'],[classes().index(k) for k in TARGETS])
        y=z['labels'][target];guide=z['guidance'][target];seeds=z['seeds'][target]
        gen=z['pix'][:,target]
    groups,_,hx=ref('test')
    q=np.concatenate([pool(z,4) for z in gen]+[pool(hx,4)])
    best,peak,codes,runner=transformed(q,train,verbose=True)
    n=len(y)
    assert len(best)==3*n+len(groups)
    held=peak[3*n:];threshold=float(np.quantile(held,.99))
    emit('neighbors',top=best,score=peak,code=codes,runner=runner,arms=ARM,targets=TARGETS,
         sampleKeys=np.array([r['resized'] for r in rows]),labels=y,guidance=guide,seeds=seeds)
    def stats(z):
        return dict(n=len(z),p50=float(np.median(z)),p99=float(np.quantile(z,.99)),peak=float(z.max()),
                 aboveHeld99=int((z>threshold).sum()),above095=int((z>.95).sum()),above099=int((z>.99).sum()))
    result=dict(bank=len(train),allHeld=stats(held))
    names=classes()
    for i,k in enumerate(ARM):
        score=peak[i*n:(i+1)*n]
        result[k]=dict(all=stats(score),byClass={t:stats(score[y==names.index(t)]) for t in TARGETS})
    return result
def compare():
    state,meta=validate()
    generated=read(PAIRED/'generated.json')
    assert generated['teacher']=={k:x['teacher'] for k,x in state.items()}
    with np.load(PAIRED/'samples.npz') as z:
        assert [sha(q) for q in z['pix']]==generated['hashes']
    metrics=held_summary()
    print('Target velocity',metrics['target']['midVelocity'],flush=True)
    print('Target geometry',metrics['target']['midGeometry'],flush=True)
    out=dict(held=metrics,copies=resemblance(meta),generated=generated,
      interpretation='No new held cohort. Geometry is a training objective in focus1. Matching scores and low-level cues alone cannot establish recognizable subjects.')
    dump(PAIRED/'comparison.json',out)
def audit():
    state,metadata=validate()
    raw=np.load(Path(metadata['path'])/'pixels.npy',mmap_mode='r',allow_pickle=False)
    assert sha(raw)==metadata['commons']['pixelHashFromSource']
    report=read(PAIRED/'comparison.json')
    assert report['generated']==read(PAIRED/'generated.json')
    assert report['held']['all']['n']==1212
    assert all(report['copies'][k]['all']['n']==384 for k in ARM)
    paths=sorted(f for f in REF.rglob('*') if f.is_file() and f.name not in ('evidence.json',) and not f.name.endswith('.tmp'))
    out=dict(artifacts={p.relative_to(REF).as_posix():digest(p) for p in paths},
          verifiedAt=utc(),teachers={k:v['teacher'] for k,v in state.items()},sourceHashes=code(),
          matchedNoiseHash=state['focus1']['streamHash'],matchedScheduleHash=metadata['planSHA256'])
    if (PAIRED/'evidence.json').exists():assert out['artifacts']==read(PAIRED/'evidence.json')['artifacts']
    else:dump(PAIRED/'evidence.json',out)
    print('Matched teachers and',len(paths),'private artifacts verified.')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--preview')
    for key in ('plan','sample','compare','audit'):mode.add_argument('--'+key,action='store_true')
    a=parser.parse_args()
    if a.preview:preview(a.preview)
    elif a.plan:plan()
    elif a.sample:sample()
    elif a.compare:compare()
    else:audit()
