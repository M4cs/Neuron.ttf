"""Lock the offline evaluation protocol before training ends and verify private outputs after fit."""
from metrics import *
from pathlib import Path
import argparse,datetime
from proof import HERE

CODE=('__init__.py','model.py','train.py','data.py','postfit.py','metrics.py','copies.py','proof.py','board.mjs','gallery.py','checks.py','probe.py','audit.py')
PLAN=BASE/'protocol.json'
CHECK=BASE/'evidence.json'
def filehash(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        while b:=f.read(4<<20):h.update(b)
    return h.hexdigest()
def code():
    return {k:filehash(HERE/k) for k in CODE}
def plan():
    assert not (BASE/'frozen.json').exists() and not (BASE/'postfit.json').exists()
    if PLAN.exists():raise FileExistsError('The evaluation protocol is already frozen')
    now=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
    fit=read(BASE/'provenance.json')
    assert all(filehash(HERE/n)==h for n,h in fit['sourceHashes'].items())
    progress=json.loads((BASE/'train.jsonl').read_bytes().splitlines()[-1])
    out=dict(plannedAt=now,trainingProgress=progress,codeSHA256=code(),
             selection='Last checkpoint only. No early stopping based on holdouts. No tuning of held metrics.',
             fixedExploration=dict(seeds=[41,903,18910],ddim=32,cfg=[1.,1.7,2.5]),
             frozen=dict(seeds=[318100,318131],closedInterval=True,ddim=40,cfg=[1.,1.7,2.5],classes=fit["classes"],
                         generated=96*len(fit["classes"]),unconditional=32,primaryGuidance=1.7),
             comparisons=['Velocity MSE on every test photograph and a random matched training photo at t=0.1,0.3,0.5,0.7,0.9',
                          'Secondary controls for mismatched and absent labels with identical noise',
                          'Class agreement from fixed nearest-neighbor color and gray-gradient descriptors, calibrated on real held',
                          'Distances to nearest train and held at 24x16 and 96x64, plus mirrored controls',
                          'Offset and contrast normalized correlation over twelve views per source, known exact and perturbed controls',
                          'Natural 99th-percentile similarity and raw 0.95 and 0.99 flags, for review only'],
             probe='Randomly initialized CPU classifier trained only on training photos, 1800 steps of 64. Normal, grayscale and tile-order controls.',
             uncertainty='2000 cluster resamples by held source group for real comparisons, by common noise seed for free-sample probe cases')
    dump(PLAN,out)
    print('Evaluation plan locked',filehash(PLAN),progress['step'])
def weights(end,names):
    import torch
    torch.set_num_threads(1)
    path=BASE/('ema-%06d.pt'%end)
    load=lambda loc:torch.load(loc,map_location='cpu',weights_only=True)
    a,b,r=load(BASE/'teacher.pt'),load(path),load(BASE/'resume.pt')
    assert list(a['classes'])==names and end==a['step']==b['step']==r['step']
    assert all(torch.equal(p,b['ema'][name]) and torch.equal(p,r['ema'][name]) and torch.isfinite(p).all()
               for name,p in a['ema'].items())
    return sum(t.numel() for k,t in a['ema'].items() if k!='freq')
def audit():
    state=frozen();n=state['step'];names=state['classes'];count=96*len(names)
    plan=read(PLAN);prov=read(BASE/'provenance.json')
    assert plan['plannedAt']<state['timestamp'] and plan['codeSHA256']==code()
    assert plan['frozen']['classes']==prov['classes']==names
    assert all(filehash(HERE/k)==v for k,v in prov['sourceHashes'].items())
    assert state['parentSha']==filehash(PETALS/'teacher.pt')
    assert state['parentSha']==prov['parentSha']
    for key,folder in [('flowers',FLOWERS),('commons',COMMONS)]:
        sub=prov['training'][key]
        assert all(filehash(folder/(k+'.json'))==sub[k] for k in ('rows','index'))
        rows=read(folder/'rows.json')
        assert sub['trainIds']==[r['index'] for r in rows if r['split']=='train']
        assert sha(np.load(folder/'pixels.npy',mmap_mode='r',allow_pickle=False))==sub['pixelHashFromSource']
        for f,digest in sub['credits'].items():
            target=BASE/(('tf-' if key=='flowers' else 'commons-')+f)
            assert filehash(folder/f)==filehash(target)==digest
    post=read(BASE/'postfit.json');review=read(BASE/'analysis.json')
    assert state==post['frozen'] and state['teacher']==review['teacher']
    assert review['count']==count and review['steps']==40 and len(post['generated']['seeds'])==32
    assert post['generated']['replayFirstBatch']
    assert post['denoising']['held']==review['testCount'] and len(read(BASE/'examples.json'))==count
    assert read(BASE/'probe-test.json')['teacher']==state['teacher']
    assert read(BASE/'probe-test.json')['probe']==read(BASE/'probe-fit.json')['probe']==filehash(BASE/'probe.pt')
    assert post['denoising']['flowers']['rows']==527
    training=[json.loads(v) for v in (BASE/'train.jsonl').read_bytes().splitlines()]
    peak=max(z.get('peakMiB',0) for z in training)
    steps=[z['step'] for z in training if z.get('event')=='sample']
    assert steps[-1]==state['step']
    assert 0<peak<10240 and post['peakReservedMB']<10240
    params=weights(n,names)
    assert params==7321292+(len(names)-5)*256
    assert len(read(BASE/'search.json')['generated'])==count
    assert (BASE/'report.html').is_file()
    files=sorted(p for p in BASE.iterdir() if p.is_file() and p!=CHECK and not p.name.endswith('.tmp'))
    out=dict(teacher=state['teacher'],parentSha=state['parentSha'],classes=names,parameters=params,
             steps=n,held=len(read(BASE/'search.json')['held']),peakMiB=peak,examples=count,
             reportSource=filehash(HERE/'report.py'),artifacts={p.name:filehash(p) for p in files})
    if CHECK.exists():assert out==read(CHECK)
    else:dump(CHECK,out)
    print('Verified',len(files),'private artifact hashes and',params,'teacher parameters')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--plan',action='store_true')
    if parser.parse_args().plan:plan()
    else:audit()
