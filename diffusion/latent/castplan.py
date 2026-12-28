"""Stratify the foreground and environment control banks on training data only."""
from castdata import *
from castgrammar import make, template
from hdproject import NativeField, calibrate, restore_centers, factor, prior
import torch

def counts_key(values):
    return sorted(Counter(values).items(),key=lambda p:(-p[1],p[0]))

def quantile(rows,key,p=.5):
    v=sorted(r[key] for r in rows)
    return v[min(int(len(v)*p),len(v)-1)]

class Planner:
    def __init__(self,m,rows):
        self.m=m
        self.rows=rows
        self.skeleton={}
        self.styles={}
        self.centers={}
        for action in PLAN['actions']:
            sample=[r for r in rows if r['action']==action]
            self.centers[action]={k:quantile(sample,k) for k in ['hipX','hipY']}
            self.centers[action]['pose']=counts_key(r['pose'] for r in sample)[0][0]
            keys=POSE+['wings']
            observed=counts_key(tuple(r[k] for k in keys) for r in sample)
            # A set of frequent training postures. Spread seed slots across
            # measured gestures and postures. Never sample a held-out pose.
            bank=[]
            for i in range(16):
                def preference(item):
                    x,n=item
                    repeated=sum(x==p for p in bank)
                    prev=sum(x[5]==p[5] for p in bank)
                    tilt=sum(x[0]==p[0] for p in bank)
                    prop=sum((x[6],x[7],x[8])==(p[6],p[7],p[8]) for p in bank)
                    return np.log1p(n)-12*repeated-.65*prev-.55*tilt-.27*prop
                mode=max(observed,key=preference)[0]
                bank.append(mode)
            self.skeleton[action]=[dict(zip(keys,p)) for p in bank]
        for actor,spec in PLAN['actors'].items():
            for design in spec['train']:
                sample=[r for r in rows if r['actor']==actor and r['design']==design]
                assert sample
                self.styles[design]={k:[v for v,n in counts_key(r[k] for r in sample)] for k in ['outfit','eyeColor','scarf','trim','tailLift']}
        self.paint={k:[v for v,n in counts_key(r[k] for r in rows if r[k]!='none')] for k in ['carPaint','keyboardPaint','hood']}

    def plan(self,head,i):
        actor=head['actor'];act=head['action']
        spec=PLAN['actors'][actor]
        family=spec['train'][i%3]
        color=head['color'] or spec['colors'][i%4]
        style={k:options[(i//3 + j*(i%3))%len(options)] for j,(k,options) in enumerate(self.styles[family].items())}
        p=dict(actor=actor,design=family,action=act,color=color,**self.skeleton[act][i],**style,
               **self.centers[act],setting='pine lake',light='sunset',
               sunX=self.m['vocab']['sunX'][0],sunY=self.m['vocab']['sunY'][0],horizon=self.m['vocab']['horizon'][0])
        for k in self.paint:
            p[k]='none'
            if (act=='driving' and k!='keyboardPaint') or (act=='playing keys' and k=='keyboardPaint'):
                options=sorted(self.paint[k])
                p[k]=options[i%len(options)]
        return p

    def banks(self,grammar):
        actors=[self.plan(s,i) for s in grammar['subjects'] for i in range(16)]
        facing=[i>=10 for s in grammar['subjects'] for i in range(16)]
        worlds=[];mirror=[]
        climate={(s['setting'],s['light']):[r for r in self.rows if r['setting']==s['setting'] and r['light']==s['light']] for s in grammar['settings']}
        for act in grammar['actions']:
            for setting in grammar['settings']:
                sky=climate[setting['setting'],setting['light']]
                for i in range(4):
                    row=self.plan(dict(actor='robot',color=None,action=act),0)
                    row.update(setting=setting['setting'],light=setting['light'])
                    for k,p in [('sunX',.81),('sunY',.23),('horizon',.74)]:
                        row[k]=quantile(sky,k,p if i>=2 else .5)
                    worlds.append(row);mirror.append(i%2==1)
        return (actors,facing),(worlds,mirror)

def named(m):
    with np.load(FIELDS/'controls.npz') as a:tags=a['tags']
    return [dict(zip(m['columns'],[m['vocab'][k][v] for k,v in zip(m['columns'],row)])) for row in tags]

def bank_controls():
    m=get(FIELDS/'settings.json')
    c,cases=make()
    planner=Planner(m,named(m))
    a,w=planner.banks(c)
    # All controls encode against vocabularies observed on the training split.
    def encode(records):return np.array([[m['vocab'][k].index(r[k]) for k in m['columns']] for r in records],dtype='int64')
    actors=encode(a[0]),np.asarray(a[1])
    worlds=encode(w[0]),np.asarray(w[1])
    assert len(actors[0])==2880 and len(worlds[0])==384
    put(CAST/'plan.json',dict(training=digest(FIELDS/'controls.npz'),poses=planner.skeleton,styles=planner.styles,
                              featured=[[a[0][p['subject']*16+i] for i in range(16)] for p in cases]))
    np.savez_compressed(CAST/'banks.npz',actor=actors[0],world=worlds[0],right=actors[1],skyRight=worlds[1])
    return actors,worlds

def run(a):
    actors,worlds=bank_controls()
    if a.controls:return
    torch.set_num_threads(1);torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
    folder=OUT/a.name
    folder.mkdir(exist_ok=True,parents=True)
    f=NativeField(OUT/a.fields,a.device)
    assert f.meta['selection']==LEDGER and f.world=='street'
    if (folder/'field-change.json').exists():
        centers=restore_centers(f,folder)
    else:
        centers=calibrate(f,folder,a.samples,a.experts)
    if not get(folder/'field-change.json').get('factors'):
        factor(f,folder,centers,actors,worlds,a.mixed,samples=a.mix_samples,pool=a.boundary_pool)
    prior(folder,OUT/a.bank,template(),f.train)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--name',default='cast')
    p.add_argument('--fields',default='cast-model')
    p.add_argument('--bank',default='castbank')
    p.add_argument('--device',default='cuda')
    p.add_argument('--samples',type=int,default=960)
    p.add_argument('--experts',type=int,default=3392)
    p.add_argument('--mixed',type=int,default=1800)
    p.add_argument('--mix-samples',type=int,default=1680)
    p.add_argument('--boundary-pool',type=int,default=0)
    p.add_argument('--controls',action='store_true')
    run(p.parse_args())
