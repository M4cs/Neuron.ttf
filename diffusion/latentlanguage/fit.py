"""Train WordNet kernel emissions, quantize and export lexical transducer states."""
from pathlib import Path
from collections import defaultdict, Counter
from hashlib import sha256
import re, json, os, sys, argparse
import numpy as np
from scipy.sparse import csr_matrix

HERE=Path(__file__).resolve().parent
os.chdir(HERE)
sys.path.insert(0,str(HERE.parent/'phraselearn'))
from lexdb import Lexicon, STOP, readrows

NAMES=['fish','fly','read','guitar','none']
ENDINGS=['ies','ied','ing','es','ed','s','']
HELPERS={
    'aux':'is was has had will would can could may might keeps starts begins enjoys loves wants'.split(),
    'adv':'quietly gently slowly quickly calmly carefully happily silently gracefully peacefully patiently eagerly softly lazily high'.split(),
    'prep':'to in into through over across above along around for at from on with up down out off past'.split(),
    'det':'a an the his her its their some this that'.split(),
    'adj':'little old new small large tiny big open good favorite favourite acoustic electric wooden paper blue red golden green purple silver rose bronze'.split()
}
RESERVED=set(sum(HELPERS.values(),[]))|set('not never no without neither nor or and robot fox toad'.split())
def output(path,data):
    path.write_bytes((json.dumps(data,ensure_ascii=True,separators=(',',':'),sort_keys=True)+'\n').encode())
def digest(path):return sha256(Path(path).read_bytes()).hexdigest()
def verify():
    for name,expected in json.loads(Path('freeze.json').read_bytes()).items():
        frozen=HERE/'frozen'/Path(name).name
        assert digest(frozen if frozen.exists() else name)==expected,(name,'source changed')

def noun_features(z,w):
    row=Counter({'lemma:'+w:1.0})
    node=z.nouns.get(w)
    for strength in [1.,.80,.47,.24]:
        if node not in z.nounraw:break
        group,lemma,parents=z.nounraw[node]
        row['sense:'+str(node)]=strength
        if strength==1.:row['domain:'+str(group)]=.13
        if not parents:break
        node=parents[0]
    return row

def sparse(rows):
    names={};values=[];ids=[];ptr=[0]
    for row in rows:
        for key,value in row.items():
            ids.append(names.setdefault(key,len(names)))
            values.append(value)
        ptr.append(len(values))
    x=csr_matrix((values,ids,ptr),shape=(len(ptr)-1,len(names)))
    n=np.sqrt(x.multiply(x).sum(1).A1+1.e-9)
    return x.multiply((1/n)[:,None]).tocsr()

def domains(z,term):
    row=Counter()
    for rank,sense in enumerate(z.verbs.get(term,())[:8]):
        row[z.node[sense][0]]+=1/(1.+rank)
    return row

def predict(x,indices,y,penalty=.25):
    train=x[indices]
    gram=(train@train.T).toarray()
    beta=np.linalg.solve(gram+np.eye(len(indices))*penalty,y)
    return (x@train.T)@beta,beta

def morphology(word):
    tail=next(e for e in ENDINGS if word.endswith(e) and len(word)>len(e))
    return word[:len(word)-len(tail)],ENDINGS.index(tail)

def lexicon(verbs,nouns):
    helpers={w:k for k,words in HELPERS.items() for w in words}
    words=sorted(set(verbs)|set(nouns)|set(helpers))
    roles={}
    pairs={}
    for word in words:
        state=(verbs.get(word,-1),nouns.get(word,-1),helpers.get(word,''))
        label=roles.setdefault(state,len(roles))
        stem,tail=morphology(word)
        variants=pairs.setdefault(stem,[-1]*len(ENDINGS))
        assert variants[tail]<0
        variants[tail]=label
    terminals={}
    stems=[]
    for stem,values in sorted(pairs.items()):
        row=terminals.setdefault(tuple(values),len(terminals))
        stems.append([stem,row])
    return dict(roles=list(roles),words=len(words),stems=stems,terminal=list(terminals),suffixes=ENDINGS)

def train(folder,enhanced=False):
    verify()
    folder.mkdir(exist_ok=True)
    z=Lexicon()
    fit={'n':defaultdict(set),'v':defaultdict(set)}
    for part,label,words in readrows('fit.psv'):
        for term in words.split():fit[part][term].add(NAMES.index(label))
    held={family for track,_,family,_ in readrows('test.psv') if track=='root'}
    assert len(held)==40 and not held.intersection(fit['v']) and not held.intersection(fit['n'])
    assert not set().union(*(z.family(w) for w in held)).intersection(fit['v'])
    archive={}
    if enhanced:import senses
    words={'v':{},'n':{}}
    rows={}
    details={}
    for part in ['v','n']:
        seeds=sorted(fit[part])
        terms=sorted(set(seeds)|set(z.single if part=='v' else (w for w in z.nouns if re.fullmatch('[a-z]{3,18}',w))))
        index={w:i for i,w in enumerate(terms)}
        ids=[index[w] for w in seeds]
        target=np.array([[float(i in fit[part][w])/len(fit[part][w]) for i in range(5)] for w in seeds])
        x=z.matrix(terms) if part=='v' else sparse(noun_features(z,w) for w in terms)
        score,beta=predict(x,ids,target)
        archive[part+'Seeds']=np.asarray(seeds)
        archive[part+'Beta']=beta
        if part=='v':
            d=sparse(domains(z,w) for w in terms)
            coarse,beta=predict(d,ids,target,2.)
            archive['domainBeta']=beta
            # WordNet semantic neighbors supply the main score. Coarse
            # domain evidence can only resolve a word with an object cue.
            verb_score=score.copy()
            score+=.34*coarse
            if enhanced:
                pooled,topic,prob=senses.support(z,fit,terms,d,ids,target)
                archive['domainProb']=prob
        elif enhanced:
            clues=senses.noun_clues(z,fit)
        quant=np.clip(np.rint(12*score),0,12).astype(np.int8)
        summary=Counter()
        for i,term in enumerate(terms):
            if term in STOP|RESERVED:continue
            q=quant[i].astype(int)
            top=int(q[:4].argmax())
            nextscore=int(np.max(np.delete(q,top)))
            if part=='v':
                raw=np.clip(np.rint(12*verb_score[i]),0,12).astype(int)
                unary=top if raw[top]>=3 and raw[top]-np.max(np.delete(raw,top))>=2 and q[top]>nextscore else -1
                # Support multiple compatible readings until the noun arrives.
                valid=[a if q[a]>=1 and q[a]>=max(q[4]-1,max(q[:4])-2) else -1 for a in range(4)]
                if enhanced:
                    signature=senses.verb_row(term,fit,verb_score[i],pooled[i],topic[i])
                    if signature is None:continue
                    unary,*valid=signature
                else:
                    if unary<0 and max(valid)<0:continue
                    signature=tuple([unary,*valid])
                token=rows.setdefault(signature,len(rows))
                forms=senses.inflections(z,term) if enhanced else sorted(set(z.forms(term))|{term})
                if unary>=0:summary['unary']+=1
                if sum(k>=0 for k in valid)>1:summary['ambiguous']+=1
                if term not in fit[part]:summary['unlabeled']+=1
            else:
                if enhanced and term in fit[part]:
                    if 4 in fit[part][term]:continue
                    token=next(iter(fit[part][term]))
                elif q[top]>=3 and q[top]-nextscore>=2:token=top
                elif enhanced and term in clues:token=clues[term]
                else:continue
                forms=[term]
                if term.endswith(('s','x','sh','ch')):forms.append(term+'es')
                elif re.search('[^aeiou]y$',term):forms.append(term[:-1]+'ies')
                else:forms.append(term+'s')
            for form in forms:
                if form not in STOP|RESERVED:words[part].setdefault(form,token)
            summary['roots']+=1
        summary.update(vocabulary=len(terms),labels=len(seeds),surfaces=len(words[part]))
        details[part]=dict(summary)
        print(part,dict(summary),flush=True)
    table=lexicon(words['v'],words['n'])
    table.update(classes=NAMES,decisions=list(rows))
    output(folder/'model.json',table)
    np.savez_compressed(folder/'weights.npz',**archive)
    details.update(decisions=len(rows),roles=len(table['roles']),terminals=len(table['terminal']),
                   stems=len(table['stems']),words=table['words'],model=digest(folder/'model.json'))
    output(folder/'training.json',details)
    print('Compiled word states',details)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--out',default='primary')
    ap.add_argument('--senses',action='store_true')
    a=ap.parse_args()
    assert re.fullmatch('[a-zA-Z0-9_-]+',a.out)
    assert not a.senses or a.out!='primary'
    train(HERE/a.out,a.senses)
