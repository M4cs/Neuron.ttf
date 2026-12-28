"""CPU part votes using only six query symbols. No drawing or evaluation imports."""
from __future__ import annotations
import os
for k in ['MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[k]='1'
import json
from pathlib import Path
from functools import lru_cache
from collections import defaultdict
from dataclasses import dataclass
import numpy as np
ROOT=Path(__file__).resolve().parent
TRAIN=ROOT/'trainonly'
H,W=128,192
SIZE=H*W
VOID=16
BRANCHES=['body','prop','arm','hands','dress','face','styledArm','styledDress','carriedArm','empty']
REFS=['hip','face','mouth','eye','nearFoot','farFoot','neck']
WRISTS=['nearGrip','farGrip']
ALL=REFS+WRISTS+['nearShoulder','farShoulder','nearElbow','farElbow']
FLAT=np.arange(SIZE)
@dataclass(frozen=True,slots=True)
class Query:
    actor:str
    design:str
    action:str
    color:str
    gesture:int
    canvas:str|None=None

def query(row):
    if isinstance(row,Query):return row
    # Read only the whitelist. No record ID, anatomy, code, pixels, pose labels or anchors.
    return Query(row['actor'],row['design'],row.get('action',row.get('verb')),row['color'],int(row['gesture']),row.get('canvas'))

def shift(arr,d):
    x,y=map(int,d)
    if x==y==0:return arr
    out=np.zeros_like(arr)
    if abs(x)<W and abs(y)<H:
        out[max(0,y):H+min(0,y),max(0,x):W+min(0,x)]=arr[max(0,-y):H-max(0,y),max(0,-x):W-max(0,x)]
    return out

class Bank:
    """Only the prefiltered train directory is ever opened here."""
    def __init__(self,path=TRAIN):
        meta=json.loads((path/'train.json').read_bytes())
        self.ids=meta['parts']
        self.roles=np.asarray(meta['roles'],dtype=np.uint8)
        self.palette=np.asarray(meta['palette'],dtype=np.uint8)
        self.idx=np.load(path/'idx.npy',mmap_mode='r',allow_pickle=False)
        self.parts=np.load(path/'parts.npy',mmap_mode='r',allow_pickle=False)
        self.rows=meta['controls']
        self.sha=meta['idxSHA256']
        self.q=[query(r) for r in self.rows]
        self.index={q:i for i,q in enumerate(self.q)}
        assert len(self.index)==len(self.q)==1400 and all(0<=q.gesture<=6 for q in self.q)
        self.xy={k:np.array([r['anchors'][k] for r in self.rows],dtype=np.float64)*2 for k in ALL}
        self.actors=list(dict.fromkeys(q.actor for q in self.q))
        self.pairs=list(dict.fromkeys((q.actor,q.action) for q in self.q))
        self.designs=list(dict.fromkeys(q.design for q in self.q))
        self.actions=list(dict.fromkeys(q.action for q in self.q))
        self.downer={q.design:q.actor for q in self.q}
        self.colors={k:tuple(dict.fromkeys(q.color for q in self.q if q.actor==k)) for k in self.actors}
        parts=lambda names:np.isin(np.arange(len(self.ids)),[self.ids[s] for s in names])
        self.hand={k:parts([k+'Hand']) for k in ['near','far']}
        self.arm=parts(['nearArm','farArm'])
        self.side={k:parts([k+'Arm']) for k in ('near','far')}
        self.body=(self.roles==1)&~(self.arm|self.hand['near']|self.hand['far'])
        self.prop=(self.roles==2)|(self.roles==3)
        self.dress=parts(['coat','scarf','apron','strap','mouth'])
        self.face=parts(['fur','eye','head','beard','hat','metal'])
        self.body=self.body&~self.face
        self.sleeve=parts(['nearArm','farArm','coat'])
        self.signature=np.zeros((len(self.q),17*3),dtype='f4')
        self.prop_mass=np.zeros((len(self.q),2))
        for i,p in enumerate(self.parts):
            y,x=np.where(self.prop[p]);self.prop_mass[i]=[x.mean(),y.mean()]
            for j,part in enumerate(['coat','nearArm','farArm']):
                raw=np.bincount(self.idx[i][p==self.ids[part]],minlength=17)
                self.signature[i,j*17:(j+1)*17]=raw/max(raw.sum(),1)

class Geometry:
    """Learn translations from training annotations, never target annotations.

    A two-factor fit joins a design offset to an action offset separately per
    gesture. For wrists and props use the lowest-dispersion local reference
    for that action. Only training observations contribute to fitting.
    """
    def __init__(self,bank,indices):
        self.by={}
        self.attach={}
        for g in range(7):
            idx=[i for i in indices if bank.q[i].gesture==g]
            rows={bank.q[i].design+'|'+bank.q[i].action:i for i in idx}
            idx=list(rows.values())
            X=np.asarray([[int(bank.q[i].design==d) for d in bank.designs]+[int(bank.q[i].action==v) for v in bank.actions] for i in idx],dtype=np.float64)
            Y=np.column_stack([bank.xy[k][idx] for k in REFS])
            coefs=np.linalg.lstsq(X,Y,rcond=None)[0]
            for d in bank.designs:
                for v in bank.actions:
                    u=coefs[bank.designs.index(d)]+coefs[len(bank.designs)+bank.actions.index(v)]
                    self.by[d,v,g]=dict(zip(REFS,2*np.rint(u.reshape(-1,2)/2).astype(int)))
            for v in bank.actions:
                active=[i for i in idx if bank.q[i].action==v]
                for k in ALL[len(REFS):]:
                    residuals=[bank.xy[k][active]-bank.xy[ref][active] for ref in REFS]
                    # Learn each coordinate independently. Reaching can follow a
                    # character feature horizontally but a shared rail vertically.
                    jj=np.argmin([np.var(e,axis=0) for e in residuals],axis=0)
                    delta=2*np.rint(np.array([np.median(residuals[j][:,z]) for z,j in enumerate(jj)])/2).astype(int)
                    for design in bank.designs:
                        p=self.by[design,v,g];p[k]=np.array([p[REFS[j]][z] for z,j in enumerate(jj)])+delta
                scoring=[np.var(bank.prop_mass[active]-bank.xy[ref][active],axis=0).sum() for ref in ALL]
                self.attach[v,g]=ALL[int(np.argmin(scoring))]
    def points(self,q):return self.by[q.design,q.action,q.gesture]

@dataclass(slots=True)
class Vote:
    ink:np.ndarray
    part:np.ndarray
    support:np.ndarray
    strength:np.ndarray

def empty():
    z=np.zeros((H,W),dtype='u1')
    return Vote(z+VOID,z,z,z)

class Field:
    """Empirical aligned votes and learned visibility ordering."""
    def __init__(self,b,hidden=()):
        self.b=b
        self.hidden=set(hidden)
        self.indices=[i for i,q in enumerate(b.q) if (q.actor,q.action) not in self.hidden]
        self.geo=Geometry(b,self.indices)
        self.appearance=defaultdict(list);self.action=defaultdict(list)
        signatures=defaultdict(list)
        for i in self.indices:
            q=b.q[i]
            self.appearance[q.design,q.gesture,q.color].append(i)
            self.action[q.action,q.gesture,q.canvas].append(i)
            signatures[q.design,q.action].append(i)
        styles={key:b.signature[ids].mean(axis=0) for key,ids in signatures.items()}
        self.distance={}
        for d in b.designs:
            for t in b.designs:
                common=[act for act in b.actions if (d,act) in styles and (t,act) in styles]
                self.distance[d,t]=float(np.mean([np.abs(styles[d,act]-styles[t,act]).sum() for act in common])) if common else 8.

    def votes(self,indices,ok,anchor,points):
        if not indices:return empty()
        b=self.b
        labels=[]
        for i in indices:
            d=points[anchor]-b.xy[anchor][i]
            part=b.parts[i]
            image=(part.astype('u2')<<5)|b.idx[i]
            labels.append(shift(np.where(ok[part],image,0),d))
        return self.ballot(labels)

    @staticmethod
    def ballot(labels):
        st=np.stack(labels)
        # Each source contributes at most one exact (part, color) ballot.
        n=st.shape[0]
        if n==1:
            choice=st[0]
            sup=conf=(choice!=0).astype('u1')*100
        else:
            counts=(st!=0).sum(axis=0,dtype=np.uint8)
            best=np.zeros_like(counts)
            choice=np.zeros_like(st[0])
            for x in st:
                hits=(st==x).sum(axis=0,dtype=np.uint8)
                update=(x!=0)&(hits>best)
                np.copyto(choice,x,where=update);np.copyto(best,hits,where=update)
            sup=(counts.astype('u2')*100//n).astype('u1')
            conf=(best.astype('u2')*100//n).astype('u1')
        return Vote(np.where(choice!=0,choice&31,VOID).astype('u1'),(choice>>5).astype('u1'),sup,conf)

    def carry(self,indices,points):
        """Transport training arm labels between predicted relative frames.

        Each two-segment support is registered by its terminal landmarks.
        No reference path, limb size or target drawing is supplied.
        """
        b=self.b;maps=[np.zeros((H,W),dtype='u2') for _ in indices]
        for prefix in ('far','near'):
            fields=[prefix+k for k in ('Shoulder','Elbow','Grip')]
            ref=np.stack([points[k] for k in fields]).astype('f4')+.5
            x0,y0=np.maximum((ref.min(axis=0)-12).astype(int),0)
            x1,y1=np.minimum((ref.max(axis=0)+13).astype(int),[W,H])
            yy,xx=np.mgrid[y0:y1,x0:x1]
            x=xx.ravel().astype('f4');y=yy.ravel().astype('f4')
            options=[]
            for j in (0,1):
                dx,dy=ref[j+1]-ref[j];length=max(np.hypot(dx,dy),1)
                nx=dx/length;ny=dy/length
                along=(x-ref[j,0])*nx+(y-ref[j,1])*ny
                right=-(x-ref[j,0])*ny+(y-ref[j,1])*nx
                fraction=(along/length).clip(0,1)
                spill=along-fraction*length
                options.append((fraction,right,spill,spill**2+right**2))
            local=(options[1][3]<options[0][3]).astype('u1')
            fraction,right,spill=[np.where(local,options[1][j],options[0][j]) for j in range(3)]
            for k,i in enumerate(indices):
                src=np.stack([b.xy[f][i] for f in fields]).astype('f4')+.5
                axes=src[1:]-src[:-1]
                axes/=np.maximum(np.linalg.norm(axes,axis=1,keepdims=True),1)
                uv=src[local]+(src[local+1]-src[local])*fraction[:,None]
                nx,ny=axes[local].T
                px=np.rint(uv[:,0]+spill*nx-right*ny).astype(int).clip(0,W-1)
                py=np.rint(uv[:,1]+spill*ny+right*nx).astype(int).clip(0,H-1)
                part=b.parts[i][py,px]
                mask=b.side[prefix][part]
                encoded=(part[mask].astype('u2')<<5)|b.idx[i][py[mask],px[mask]]
                maps[k][yy.ravel()[mask],xx.ravel()[mask]]=encoded
        return self.ballot(maps)

    def gather(self,q):
        b=self.b;points=self.geo.points(q)
        if q.actor!=b.downer[q.design]:raise ValueError('Unknown design for this actor')
        if q.color not in b.colors[q.actor]:raise ValueError('Unknown color')
        look=self.appearance[q.design,q.gesture,q.color]
        # A duplicated painting canvas must not count twice toward a body vote.
        look=list({b.q[i].action:i for i in look}.values())
        all_donors=self.action[q.action,q.gesture,q.canvas]
        donors=list({b.q[i].design:i for i in all_donors}.values())
        if not donors or not look:raise ValueError('Unsupported control or fold')
        colored=[i for i in all_donors if b.q[i].color==q.color]
        # Find compatible appearance families from shared training verbs.
        # Do not use a held design's color or any manually chosen correspondence.
        distances={i:self.distance[q.design,b.q[i].design] for i in all_donors}
        best=min(distances.values())
        chosen={b.q[i].design:i for i in all_donors if distances[i]<=best+.20}
        for i in colored:
            if b.q[i].design in chosen:chosen[b.q[i].design]=i
        styled=list(chosen.values())
        # Fit the tool at the observed grasp span, then translate to its learned origin.
        grip=points['nearGrip']-points['farGrip']
        span={i:np.linalg.norm((b.xy['nearGrip'][i]-b.xy['farGrip'][i])-grip) for i in donors}
        minimum=min(span.values())
        props=[i for i in donors if span[i]<=minimum+.1]
        hands=empty()
        for k in ['near','far']:
            present=self.votes(look,b.hand[k],k+'Grip',points)
            for col in ['ink','part','support','strength']:
                np.copyto(getattr(hands,col),getattr(present,col),where=present.part!=0)
        votes=[
            self.votes(look,b.body,'hip',points),
            self.votes(props,b.prop,self.geo.attach[q.action,q.gesture],points),
            self.votes(colored or donors,b.arm,'hip',points),
            hands,
            self.votes(colored or donors,b.dress,'hip',points),
            self.votes(look,b.face,'face',points),
            self.votes(styled,b.arm,'hip',points),
            self.votes(styled,b.dress,'hip',points),
            self.carry(look,points),
            empty()
        ]
        return votes

    def features(self,q,votes):
        # Input votes and local consistency only. No absolute pixel positions.
        neighbors={self.b.q[i].design for i in self.action[q.action,q.gesture,q.canvas]}
        likeness=min(self.distance[q.design,t] for t in neighbors)
        return np.column_stack([getattr(v,k).ravel() for v in votes[:-1] for k in ('part','ink','support','strength')]+[np.full(SIZE,min(255,round(likeness*50)),dtype='u1')])

    def original(self,q,votes):
        # Fixed approximate visibility order, retained as a baseline.
        result=np.full((H,W),VOID,dtype='u1')
        for k in (0,5,2,1,3):
            layer=votes[k]
            np.copyto(result,layer.ink,where=layer.support>=50)
        return result

    def training_examples(self,q,i,rand):
        votes=self.gather(q)
        features=self.features(q,votes)
        labels=np.stack([v.ink.ravel() for v in votes],axis=1)
        names=np.stack([v.part.ravel() for v in votes],axis=1)
        coverage=np.stack([v.strength.ravel() for v in votes],axis=1).astype('f4')*.001
        obs=self.b.idx[i].ravel()
        parts=self.b.parts[i].ravel()
        fit=(labels==obs[:,None]).astype('f4')*3+(names==parts[:,None]).astype('f4')+coverage
        fit[labels==VOID]=-1
        fit[obs==VOID,-1]=4
        target=fit.argmax(axis=1).astype('u1')
        active=np.any(labels[:,:-1]!=VOID,axis=1)
        options=np.flatnonzero(active)
        indexes=rand.choice(options,size=min(len(options),3000),replace=False)
        return features[indexes],target[indexes]

def fit_visibility(bank):
    """Hide complete training actor/action pairs for fitting the shared selector."""
    from sklearn.tree import DecisionTreeClassifier
    rand=np.random.default_rng(95107)
    X=[];y=[]
    for actor,action in bank.pairs:
        temp=Field(bank,[(actor,action)])
        rows=defaultdict(list)
        for i,q in enumerate(bank.q):
            if (q.actor,q.action)==(actor,action):rows[q.design].append(i)
        for ds,ids in rows.items():
            for i in rand.choice(ids,size=3,replace=False):
                x,t=temp.training_examples(bank.q[i],i,rand)
                X.append(x);y.append(t)
    tree=DecisionTreeClassifier(max_depth=12,min_samples_leaf=64,random_state=481)
    tree.fit(np.concatenate(X),np.concatenate(y))
    return tree

def fit(bank=None,path=None):
    if bank is None:bank=Bank()
    out=ROOT/'selector.npz' if path is None else Path(path)
    clf=fit_visibility(bank)
    t=clf.tree_
    probabilities=np.zeros((t.node_count,len(BRANCHES)),dtype='f4')
    probabilities[:,clf.classes_]=t.value[:,0,:]/t.value[:,0,:].sum(axis=1,keepdims=True)
    np.savez_compressed(out,feature=t.feature,threshold=t.threshold,lo=t.children_left,hi=t.children_right,
             probabilities=probabilities,source=bank.sha)
    print('Visibility selector',t.node_count,'nodes, trained on',int(t.n_node_samples[0]),'sampled training pixels')

class Model(Field):
    def __init__(self,root=ROOT):
        root=Path(root)
        super().__init__(Bank(root/'trainonly'))
        with np.load(root/'selector.npz',allow_pickle=False) as data:
            if str(data['source'])!=self.b.sha:raise ValueError('Mismatched selector and training bank')
            self.tree={k:data[k] for k in ('feature','threshold','lo','hi','probabilities')}

    def probabilities(self,row,diagnostics=False):
        q=query(row)
        votes=self.gather(q)
        feats=self.features(q,votes)
        f,s,l,h,p=[self.tree[k] for k in ('feature','threshold','lo','hi','probabilities')]
        node=np.zeros(SIZE,dtype='i4')
        active=np.flatnonzero(np.any(feats[:,:-1:4]!=0,axis=1))
        while len(active)>0:
            j=node[active]
            node[active]=np.where(feats[active,f[j]]<=s[j],l[j],h[j])
            active=active[l[node[active]]>=0]
        selected=p[node]
        score=np.zeros((SIZE,17),dtype='f4')
        for k,v in enumerate(votes):score[FLAT,v.ink.ravel()]+=selected[:,k]
        prob=score.reshape(H,W,17)
        return (prob,self.original(q,votes),votes) if diagnostics else prob

    def predict(self,row):
        p=self.probabilities(row)
        return p.argmax(axis=2).astype('u1'),p.max(axis=2)

if __name__=='__main__':fit()
