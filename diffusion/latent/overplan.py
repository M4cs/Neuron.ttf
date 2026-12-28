"""Train pose-transfer regressions and learn controls from the fitting split.

Shared activity endpoints are learned from other actors. A fixed-size
ensemble of synthetic control vectors is a compiler approximation to
sampling the learned distributions. The writer receives no example IDs.
"""
from overworld import *
from overgrammar import dictionary,FEATURED,Parse,select
from collections import defaultdict,Counter
from itertools import product

def quant(a,q):
    return int(np.quantile(a,q,method='nearest'))
JOINTS=['farGrip','nearGrip','farFoot','nearFoot','farElbow','nearElbow','neck']
FEATURES=['pitch','bounce','reach','lean','steering','height','rodLength','rodHeight','drift','deep','cy']
def geometry(r):
    return np.array([1]+[r[k] for k in FEATURES],float)
def label(r):
    names=JOINTS+PLAN['endpoints'][r['action']]
    c=np.array([r['cx'],r['cy']])
    return np.array([r['anchors'][k]-c for k in names]).ravel()
def training(r):
    a=r.copy()
    a.update(rodLength=r['hands'][0][0]-r['rod'][0],rodHeight=r['hands'][0][1]-r['rod'][1],drift=r['float'][0]-r['rod'][0],deep=r['float'][1]+r['cy'])
    return a
def value(rows,k,q):
    return quant([r[k] for r in rows],q)
def mixed(rng,rows,k):
    # Stratified draws retain tails of rare actions in a compact bank.
    b=sorted(set(r[k] for r in rows))
    return [b[int(i)] for i in rng.permutation(len(b))]
class Planner:
    def __init__(self,rows,seed=3840):
        assert all(r['split']=='train' for r in rows)
        self.actors={};self.worlds={};self.motion={};self.history={}
        self.rows=rows
        self.rng=np.random.default_rng(seed)
        for act in PLAN['actions']:
            u=[training(r) for r in rows if r['action']==act]
            x=np.array([geometry(r) for r in u]);y=np.stack([label(r) for r in u])
            w=np.linalg.lstsq(x,y,rcond=1.e-7)[0]
            self.motion[act]=w
            self.history[act]=float(np.mean(np.abs((x@w).round()-y)))
            # No design-specific coordinates. Camera and hip centers stay
            # fixed within each action/view across worlds and characters.
            for view in PLAN['views']:
                ix=[r for r in u if r['view']==view]
                base={k:value(ix,k,.5) for k in ('cx','cy','floor','height')}
                opts={k:mixed(self.rng,u,k) for k in FEATURES if k not in base}
                for k in ['scarf','tailLift','eyeColor','paint','outfit']:opts[k]=mixed(self.rng,u,k)
                opts['coat']=[list(c) for c in sorted(set(tuple(r['coat']) for r in u))]
                self.rng.shuffle(opts['coat'])
                self.actors[act,view]=(base,opts,u)
        for place,light,view in product(PLAN['settings'],PLAN['lights'],PLAN['views']):
            self.worlds[place,light,view]=[r for r in self.rows if r['setting']==place and r['light']==light and r['view']==view]
    def figure(self,h,s,slot):
        action,actor=h['action'],h['actor']
        base,opts,u=self.actors[action,s['view']]
        # Independent cyclic banks expose different designs and poses.
        g=dict(actor=actor,color=h['color'],action=action,view=s['view'],light=s['light'],slot=slot,
               object=PLAN['objects'][action],pose=PLAN['poses'][action],facing='left',**base)
        g.update({k:b[(slot+slot//len(b))%len(b)] for k,b in opts.items()})
        g['design']=PLAN['actors'][actor]['train'][slot%3]
        g['bodyPaint']='none' if action=='fishing' else str(g['paint'])
        g['gesture']=Counter(r['gesture'] for r in u if all(g[k]==r[k] for k in [{'riding':'lean','driving':'steering','fishing':'pitch'}[action]])).most_common(1)[0][0]
        fit=geometry(g)@self.motion[action]
        a=np.rint(fit.reshape(-1,2)+[g['cx'],g['cy']]).astype(int)
        g['anchors']=dict(zip(JOINTS+PLAN['endpoints'][action],a.tolist()))
        g['anchors']['hip']=[g['cx'],g['cy']]
        # Center offset distributions are learned from training residuals.
        g['hx']=g['lean']+quant([r['hx']-r['lean'] for r in u],(.22,.52,.81)[slot%3])
        matches=[r for r in u if r['pitch']==g['pitch'] and r['view']==g['view']]
        g['hy']=value(matches,'hy',.5)
        return g
    def landscape(self,action,s,slot):
        base=self.actors[action,s['view']][0]
        data=self.worlds[s['setting'],s['light'],s['view']]
        # The Gaussian draw below is fresh; no rendering uses the posterior
        # of a training or evaluation example to generate a landscape.
        g=dict(action=action,view=s['view'],light=s['light'],setting=s['setting'],slot=slot,**base)
        for j,k in enumerate(('sunX','sunY','horizon','radius')):
            g[k]=value(data,k,(.24,.5,.76)[(slot+j*2)%3])
        g['style']=int(self.rng.integers(1,2**31))
        return g
    def build(self,g):
        m=g['routing']
        a=[self.figure(h,s,i) for h in g['subjects'] for s in g['settings'][:m['climates']] for i in range(m['slots'])]
        w=[self.landscape(action,s,i) for action in PLAN['actions'] for s in g['settings'] for i in range(m['worlds'])]
        return a,w
def describe(g,figures,worlds,prompt,seed):
    i,j=select(g,*Parse(g)(prompt),seed&31)
    r=figures[i];w=worlds[j]
    assert all(r[k]==w[k] for k in ('action','view','light','cx','cy'))
    a={k:r[k] for k in ('actor','action','object','color','light','view','design','posture','bodyPaint','gesture','pose','facing','slot') if k in r}
    return dict(**a,setting=w['setting'],prompt=prompt,actorRow=i,worldRow=j,heldAction=PLAN['held'][r['actor']]==r['action'])
if __name__=='__main__':
    planner=Planner(data_split('train')[0])
    d=dictionary()
    a,w=planner.build(d)
    print(planner.history,len(a),len(w))
    for p in FEATURED[:3]:print(describe(d,a,w,p,0))
