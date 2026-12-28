"""Small max-margin multiclass classifier for character spelling, trained offline."""
from prepare import *
import math
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
os.environ['MKL_NUM_THREADS']='1'
import numpy as np
from functools import lru_cache

# Freeze thresholds before inspecting any prediction. These are margins, not
# calibrated probabilities. The word veto is for deployment only.
SETTINGS=dict(epochs=4,C=.65,seed=6821,minScore=.57,minMargin=.28,minCoverage=.57,
              minLength=4,maxLength=16,capacity=2400,actionCap=280,perNoun=5,perVerb=40)
def atoms(word):
    w='^'+word+'$'
    for n in (2,3,4):
        for i in range(len(w)+1-n):
            yield w[i:i+n]
    for i in range(len(w)-2):yield w[i]+'.'+w[i+2]
    for c in sorted(set(word)):yield ':'+c

def scale(k):
    if k[0]==':':return .31
    if '.' in k:return .50
    return (1,.87,.63)[len(k)-2]
class Model:
    def __init__(self,data,clean):
        self.tags=sorted({row[1] for row in clean});self.index={k:i for i,k in enumerate(self.tags)}
        freq=collections.Counter()
        for w,*_ in data:freq.update(set(atoms(w)))
        whole={k for w,*_ in clean for k in atoms(w)}
        vocab=sorted(k for k in freq if freq[k]>=3 or k in whole)
        self.features={k:i for i,k in enumerate(vocab)}
        self.idf=np.asarray([scale(k)*math.sqrt(1+math.log((len(data)+1)/(1+freq[k]))) for k in vocab],'f')
        self.W=np.zeros([len(vocab),len(self.tags)],'f')
        self.history=[]
    def vector(self,w):
        keys=sorted(set(atoms(w)))
        index=np.array([self.features[k] for k in keys if k in self.features],dtype=np.int32)
        v=self.idf[index]
        return index,v/max(1e-8,float(np.sqrt((v*v).sum()))),len(index)/max(1,len(keys))
    def fit(self,data,clean):
        # The same training word occurs twice per epoch to keep its clean boundary.
        samples=[(*self.vector(w)[:2],self.index[label]) for w,label,*_ in data+clean]
        perm=np.arange(len(samples));rng=np.random.default_rng(SETTINGS['seed'])
        W=self.W
        for step in range(SETTINGS['epochs']):
            updates=mistakes=0;rng.shuffle(perm)
            for rec in perm:
                ii,x,y=samples[int(rec)]
                scores=x@W[ii]
                pos=float(scores[y]);scores[y]=-np.inf
                neg=int(scores.argmax());diff=pos-float(scores[neg])
                if diff<=0:mistakes+=1
                if diff<1:
                    delta=x*min(SETTINGS['C'],(1-diff)/2)
                    W[ii,y]+=delta;W[ii,neg]-=delta
                    updates+=1
            self.history.append(dict(epoch=step+1,mistakes=mistakes,updates=updates,samples=len(samples)))
        return self
    def read(self,w):
        ii,v,coverage=self.vector(w)
        score=v@self.W[ii]
        i=int(score.argmax());first=float(score[i]);score[i]=-np.inf
        return self.tags[i],first,first-float(score.max()),coverage
    def info(self):
        return dict(features=len(self.features),classes=len(self.tags),bytes=int(self.idf.nbytes+self.W.nbytes),
             epochs=self.history,array_sha256=digest(self.W.astype('<f4').tobytes()))
    def dump(self):
        # Reproducible raw checkpoint. Archive timestamps need not leak into a digest.
        import zlib
        raw=self.W.astype('<f4').tobytes()+self.idf.astype('<f4').tobytes()
        (OUT/'weights.f32.z').write_bytes(zlib.compress(raw,6))
        write(OUT/'model.json',dict(config=SETTINGS,info=self.info(),featureOrder=list(self.features),classOrder=self.tags))
    @classmethod
    def load(cls):
        import zlib
        x=cls.__new__(cls)
        meta=json.loads((OUT/'model.json').read_bytes())
        x.tags=meta['classOrder'];x.index={k:i for i,k in enumerate(x.tags)}
        x.features={k:i for i,k in enumerate(meta['featureOrder'])}
        buf=np.frombuffer(zlib.decompress((OUT/'weights.f32.z').read_bytes()),dtype='<f4')
        count=len(x.features)*len(x.tags)
        x.W=buf[:count].reshape(len(x.features),len(x.tags));x.idf=buf[count:]
        x.history=meta['info']['epochs']
        return x

def guard(score):
    _,peak,gap,coverage=score
    return peak>=SETTINGS['minScore'] and gap>=SETTINGS['minMargin'] and coverage>=SETTINGS['minCoverage']

class Gate:
    def __init__(self,clean):
        self.safety=dictionary()
        self.near=collections.defaultdict(set)
        for w,tag in clean:
            for q in forms(w):self.near[q].add(tag)
        # Protect common function words that may not have a WordNet part of speech.
        self.safety.update('the you are and you your yours their they them this with then down that when what where whenever about there would were should these those above below around before after while even going being under want love wish look very little much really maybe thank please hello okay another than anything however just right left each every still made been some from into onto idea does again show somebody please need almost make draw cool looking bright night artist something scene place small near portrait here feel fun scene show way only through actually fine help like other was your from along actually never early usual guess feel sorry could him her them awesome lovely beautiful both also outside better amazing best side have done now away working okay hope yeah doing which next much more know about wish with all anything there now they how some being asked making while main went'.split())
        cfg=snapshot()
        self.safety.update(cfg['reserved'])
        self.training={w for w,t in clean}
    def decide(self,w,y,raw):
        if not SETTINGS['minLength']<=len(w)<=SETTINGS['maxLength']:return 'length'
        if not guard(raw):return 'confidence'
        if w in self.safety:return 'ordinary_word'
        if not self.near.get(w):return 'distant'
        if len(self.near[w])>1:return 'ambiguous'
        if y not in self.near[w]:return 'disagree'
        return 'accepted'

def frozen():
    state=json.loads((HERE/'freeze.json').read_bytes())
    for path,value in state['hashes'].items():assert sha(OUT/path)==value
    return rows(OUT/'clean.jsonl'),rows(OUT/'augmented.jsonl')
if __name__=='__main__':
    clean,aug=frozen()
    clf=Model(clean+aug,clean).fit(clean+aug,clean)
    clf.dump()
    print(clf.info())
    restored=Model.load()
    assert restored.info()==clf.info() and np.array_equal(restored.W,clf.W)
