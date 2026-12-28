"""Lock the offline evaluation protocol before training ends and verify private outputs after fit."""
from metrics import *
from pathlib import Path
import argparse,datetime
from proof import HERE

CODE=('__init__.py','model.py','train.py','teacher.py','check.py','postfit.py','metrics.py',
      'review.py','copies.py','proof.py','board.mjs','gallery.py','tests.py','audit.py')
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
             fixedExploration=dict(seeds=[41,903,5173,18910],ddim=32,cfg=[1.,1.7,2.5]),
             frozen=dict(seeds=[318100,318163],closedInterval=True,ddim=40,cfg=[1.,1.7,2.5],classes=C,
                         generated=960,unconditional=64,primaryGuidance=1.7),
             comparisons=['Velocity MSE on every test photograph and a random matched training photo at t=0.1,0.3,0.5,0.7,0.9',
                          'Secondary controls for mismatched and absent labels with identical noise',
                          'Class agreement from fixed nearest-neighbor color and gray-gradient descriptors, calibrated on real held',
                          'Distances to nearest train and held at 24x16 and 96x64, plus mirrored and matched-bank controls',
                          'Offset and contrast normalized correlation over twelve views per source, known exact and perturbed controls',
                          'Natural 99th-percentile similarity and raw 0.95 and 0.99 flags, for review only'],
             uncertainty='2000 cluster resamples by held photographer for real comparisons, by common noise seed for generated cases')
    dump(PLAN,out)
    print('Evaluation plan locked',filehash(PLAN),progress['step'])
def precheck():
    protocol=read(PLAN)
    assert protocol['codeSHA256']==code()
    prov=read(BASE/'provenance.json')
    assert all(filehash(HERE/n)==h for n,h in prov['sourceHashes'].items())
    assert filehash(SOURCE/'rows.json')==prov['rows'] and filehash(SOURCE/'index.json')==prov['index']
    assert filehash(BASE/'LICENSE.txt')==filehash(SOURCE/'LICENSE.txt')==prov['license']
    rows=read(SOURCE/'rows.json')
    assert prov['trainIndices']==[r['index'] for r in rows if r['split']=='train']
    assert len(prov['trainIndices'])==3125 and len(rows)==3652
    return rows,prov
def weights(end):
    import torch
    torch.set_num_threads(1)
    path=BASE/('ema-%06d.pt'%end)
    load=lambda loc:torch.load(loc,map_location='cpu',weights_only=True)
    a,b,r=load(BASE/'teacher.pt'),load(path),load(BASE/'resume.pt')
    assert tuple(a['classes'])==C and end==a['step']==b['step']==r['step']
    assert all(torch.equal(p,b['ema'][name]) and torch.equal(p,r['ema'][name]) and torch.isfinite(p).all()
               for name,p in a['ema'].items())
    return sum(t.numel() for k,t in a['ema'].items() if k!='freq')
def audit():
    state=frozen()
    rows,prov=precheck()
    assert read(PLAN)['plannedAt']<state['timestamp']
    assert filehash(SOURCE/'flowers.tgz')==prov['sourceArchive']
    assert sha(np.load(SOURCE/'pixels.npy',mmap_mode='r',allow_pickle=False))==read(SOURCE/'index.json')['pixelHash']
    post=read(BASE/'postfit.json');review=read(BASE/'review.json')
    assert state==post['frozen']==review['teacher']
    assert review['count']==960 and review['steps']==40 and review['seeds']==64
    assert post['generated']['replayFirstBatch']
    assert post['denoising']['rows']==527 and len(read(BASE/'held-neighbors.json'))==527 and len(read(BASE/'sample-neighbors.json'))==960
    training=[json.loads(v) for v in (BASE/'train.jsonl').read_bytes().splitlines()]
    peak=max(z.get('peakReservedMB',0) for z in training)
    steps=[z['step'] for z in training if z.get('event')=='sample']
    assert steps[-1]==state['step']
    assert 0<peak<10240 and post['peakReservedMB']<10240
    assert post['elapsed']+state['elapsed']<2700
    assert len(read(BASE/'monitor.json'))==3*len(steps)
    expected=['train.jsonl','provenance.json','LICENSE.txt','protocol.json','teacher.pt','resume.pt','frozen.json',
        'postfit.json','review.json','search.json','monitor.json','denoise.npz','samples.npz','unconditional.npz',
        'evolution.png','trajectory.png','free-0.png','free-1.png','free-2.png','sample-neighbors.json','held-neighbors.json']
    pictures=['closest-rgb','nearest-samples','nearest-aligned','real-vs-synthetic']
    for step in steps:
        q='%06d'%step
        expected+=['ema-'+q+'.pt','panel-'+q+'.npz','panel-'+q+'.png','four-'+str(step)+'.png','compare-'+q+'.json']
        assert read(BASE/('compare-'+q+'.json'))['panelSHA256']==filehash(BASE/('panel-'+q+'.npz'))
        pictures.append('compare-'+q)
    total=0
    for name in pictures:
        expected+=[name+'.png',name+'.credits.json']
        credits=read(BASE/(name+'.credits.json'))
        assert credits['licenseFile']=='LICENSE.txt'
        for ref in credits['references']:
            assert all(rows[ref['index']][key]==v for key,v in ref.items())
            total+=1
    assert len(set(expected))==len(expected)
    return dict(artifacts={n:filehash(BASE/n) for n in sorted(expected)},source=code(),
                creditReferences=total,parameters=weights(steps[-1]),peakReservedMiB=peak,
                snapshots=steps,trainingImages=3125,heldImages=527)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    g=p.add_mutually_exclusive_group()
    g.add_argument('--plan',action='store_true')
    g.add_argument('--precheck',action='store_true')
    g.add_argument('--seal',action='store_true')
    flags=p.parse_args()
    if flags.plan:plan()
    elif flags.precheck:
        precheck();print('Research paths and predeclared protocol verified.')
    else:
        q=audit()
        if flags.seal:
            if CHECK.exists():raise FileExistsError(CHECK)
            dump(CHECK,q)
        assert q==read(CHECK)
        print('Verified',len(q['source']),'source scripts,',len(q['artifacts']),'local artifacts,',q['creditReferences'],'credited references and',q['parameters'],'finite EMA parameters.')
