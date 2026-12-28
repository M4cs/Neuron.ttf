"""Supervised visual foreground study. Labels are fallible visual judgments
of 400 96x64 train-only thumbnails by the coding agent, never human MOS.
0 missing/fragment, 1 weak, 2 legible, 3 clear centered presentation.
"""
from focusstudy import *
from pathlib import Path
from scipy.stats import spearmanr
class Quality:
    def __init__(self,alpha=.22):
        assert sha((CAL/'rows.json').read_bytes())=='c5a520d9de4f57628c0b3d4e72a4361a22512e51020bfb3f02e4aa8cf793dafe'
        ids=read(CAL/'rows.json')
        pts=read(Path(__file__).with_name('ratings.json'))
        rows={r['record']:r for r in read(ROOT/'focused-pilot/rows.json')}
        vectors=[];grades=[];targets=[];prior=[];sources=[];self.labels={}
        for k in TAGS:
            assert len(ids[k])==len(pts[k])==100
            for q,item in enumerate(ids[k]):
                r=rows[item['id']]
                assert r['split']=='train' and r['resized']==item['digest'] and r['category']==k and r['crop']==item['crop']
                z,_=read_embed(r)
                vectors.append(z[r['crop']]);prior.append(r['focusWeight'])
                targets.append(k);sources.append(r['group'])
                grades.append(int(pts[k][q]))
                self.labels[(r['record'],r['crop'])]=grades[-1]
        self.z=np.stack(vectors).astype('d')
        self.k=np.array(targets)
        self.x=np.asarray(grades,dtype='d');self.alpha=alpha
        self.sources=np.asarray(sources);self.prior=np.asarray(prior)
        self.center=np.stack([self.z[self.k==k].mean(0) for k in TAGS])
        self.inp=self.z-np.repeat(self.center,100,axis=0)
        gram=self.kernel(self.z,self.k)
        self.A=gram+self.alpha*np.eye(len(gram))
        self.coef=np.linalg.solve(self.A,self.x-1.5)
    def kernel(self,z,k):
        # Shared shape quality and class-specific residuals. Predetermined ridge.
        k=np.asarray(k)
        shift=np.stack([self.center[TAGS.index(t)]for t in k])
        corr=(z-shift)@self.inp.T
        matches=k[:,None]==self.k[None]
        return .35*corr+(corr+.055+0.25*corr*corr)*matches
    def predict(self,z,k):
        return 1.5+self.kernel(z,[k]*len(z))@self.coef
    def check(self):
        # Exact leave-one-connected-training-group-out prediction via the
        # block residual identity for kernel ridge regression.
        iv=np.linalg.inv(self.A)
        y=np.zeros_like(self.x)
        for g in np.unique(self.sources):
            ok=self.sources==g
            y[ok]=self.x[ok]-np.linalg.solve(iv[np.ix_(ok,ok)],self.coef[ok])
        report={}
        for k in TAGS:
            sl=self.k==k;truth=self.x[sl]
            r={}
            for name,sc in [('initial',self.prior[sl]),('calibrated',y[sl])]:
                rank=spearmanr(sc,truth)
                top=np.argsort(-sc)[:30];base=np.argsort(sc)[:30]
                r[name]=dict(rho=round(float(rank.statistic),3),avgTop=round(float(truth[top].mean()),3),avgLow=round(float(truth[base].mean()),3))
            print(k,r,flush=True);report[k]=r
        put(CAL/'cv.json',dict(groups=len(set(self.sources)),n=len(y),testUsed=0,pred=y.tolist(),model='visual foreground quality, group cross validation, transductive centering',report=report))
if __name__=='__main__':Quality().check()
