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

NAMES=['drive','keys','fish','fly','read','guitar','none']
A=len(NAMES)-1
BASE=HERE.parent/'latent/detail/cast'
ACTIONS=['driving','playing keys','fishing','flying','reading','playing guitar']
ENDINGS=['ies','ied','ing','es','ed','s','']
HELPERS={
    'aux':'is was has had will would can could may might keeps starts begins enjoys loves wants'.split(),
    'adv':'quietly gently slowly quickly calmly carefully happily silently gracefully peacefully patiently eagerly softly lazily high'.split(),
    'prep':'to in into through over across above along around for at from on with up down out off past'.split(),
    'det':'a an the his her its their some this that'.split(),
    'adj':'little old new fast shiny small large tiny big open good favorite favourite acoustic electric wooden paper blue red golden green purple silver rose bronze'.split()
}
RESERVED=set(sum(HELPERS.values(),[]))|set('not never no without neither nor or and robot fox toad cat owl rabbit automaton frog kitten bunny'.split())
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

def check_partition(z,fit):
    used={w for part in fit.values() for w in part}
    known=set().union(*(z.family(w) for w in used))
    splits={'fit':len(used)}
    for name,n in [('dev.psv',60),('test.psv',120)]:
        lines=readrows(name)
        assert len(lines)==n
        for _,root,words in lines:
            assert root in z.family(words.split()[0]),(name,root,words)
            assert not z.family(root).intersection(known),(name,root)
            known.update(z.family(root))
        splits[name]=n
    return splits

def score(z,fit,part,values,archive):
    roots=sorted(fit[part])
    terms=sorted(set(roots)|set(values))
    byname={w:i for i,w in enumerate(terms)}
    ids=[byname[w] for w in roots]
    y=np.array([[float(i in fit[part][w])/len(fit[part][w]) for i in range(A+1)] for w in roots])
    x=z.matrix(terms) if part=='v' else sparse(noun_features(z,w) for w in terms)
    scores,beta=predict(x,ids,y)
    archive[part+'Roots']=np.array(roots)
    archive[part+'Beta']=beta
    return terms,scores,ids,y

def target_words(z,fit,archive):
    import support
    terms,scores,_,_=score(z,fit,'n',(w for w in z.nouns if re.fullmatch('[a-z]{3,18}',w)),archive)
    hints=support.noun_clues(z,fit)
    words={}
    roots=0
    for term,raw in zip(terms,scores):
        if term in RESERVED|STOP:continue
        i=int(raw[:A].argmax())
        if term in fit['n']:
            if A in fit['n'][term]:continue
            i=next(iter(fit['n'][term]))
        elif raw[i]>=.23 and raw[i]-max(np.delete(raw,i))>=.14:pass
        elif term in hints:i=hints[term]
        else:continue
        variants=[term]
        if term.endswith(('s','x','sh','ch')):variants.append(term+'es')
        elif re.search('[^aeiou]y$',term):variants.append(term[:-1]+'ies')
        else:variants.append(term+'s')
        for form in variants:
            if form not in RESERVED|STOP:words.setdefault(form,i)
        roots+=1
    print('Nouns',len(terms),'roots,',roots,'admitted,',len(words),'surface forms',flush=True)
    return words

def signatures(fit,term,s,params):
    # Output row is [no target, car, keys, fish, sky, book, guitar].
    # A target cannot override a strong domain conflict or rejection.
    cutoff,domain,veto,spread,unaryMin=params
    if term in fit['v']:
        labels=fit['v'][term]
        choices=labels-{A}
        no_object=next(iter(choices)) if len(choices)==len(labels)==1 else -1
        return (no_object,*(i if i in choices else -1 for i in range(A)))
    if s is None:return (-1,)*(A+1)
    raw,cue,affinity=s
    direct=raw[:A]+.32*cue
    i=int(direct.argmax())
    runner=max(raw[A],np.delete(direct,i).max())
    unary=i if direct[i]>=unaryMin and direct[i]>=runner+.11 else -1
    topic=(affinity[:A]>=domain)&(affinity[:A]>=1.45*affinity[A])
    candidate=(direct>=cutoff)|(topic&(raw[A]<.13))
    conflicts=(raw[A]>veto)&(raw[A]>direct+.1)
    valid=[i if candidate[i] and not conflicts[i] and direct.max()<=direct[i]+spread else -1 for i in range(A)]
    return (unary,*valid)

def policy(fit,features,roots,nouns):
    # Global thresholds only. The decision surface receives no word IDs.
    import itertools
    dev=readrows('dev.psv')
    def assess(params):
        correct=failed=wrong=0
        for label,_,text in dev:
            first,*tail=text.split()
            root=roots.get(first)
            row=signatures(fit,root,features.get(root),params)
            if not tail:pred=row[0]
            elif tail[-1] in nouns:pred=row[1+nouns[tail[-1]]]
            else:pred=-1
            if label=='none':failed+=int(pred!=-1)
            elif pred==NAMES.index(label):correct+=1
            elif pred!=-1:wrong+=1
        return dict(correct=correct,falseAccept=failed,wrong=wrong,params=params,
                    objective=correct-2*failed-2*wrong)
    base=assess((.05,.09,.22,.3,.28))
    grid=[assess(p) for p in itertools.product([.04,.08,.14,.22],[.065,.09,.13,.2],[.16,.25],[.25,.45],[.24,.32])]
    best=max([base,*grid],key=lambda p:(p['objective'],-p['falseAccept'],-p['wrong'],p['correct']))
    print('Development default',base,'selected',best,flush=True)
    return best['params'],{'default':base,'selected':best,'trials':grid}

def train(folder):
    verify()
    folder.mkdir(exist_ok=True)
    import support
    z=Lexicon()
    fit={part:defaultdict(set) for part in ('v','n')}
    for part,label,terms in readrows('fit.psv'):
        for root in terms.split():fit[part][root].add(NAMES.index(label))
    splits=check_partition(z,fit)
    print('Verified disjoint label roots',splits,flush=True)
    archive={}
    nouns=target_words(z,fit,archive)
    terms,scores,ids,y=score(z,fit,'v',z.single,archive)
    domain=sparse(domains(z,w) for w in terms)
    pooled,affinity,prob=support.support(z,fit,terms,domain,ids,y)
    archive['domainProb']=prob
    features=dict(zip(terms,zip(scores,pooled,affinity)))
    roots={}
    for w in terms:
        if w in RESERVED|STOP:continue
        for form in support.inflections(z,w):
            if form not in RESERVED|STOP and re.fullmatch('[a-z]+',form):
                roots.setdefault(form,w)
    params,calibration=policy(fit,features,roots,nouns)
    output(folder/'calibration.json',calibration)
    rows={}
    verbs={}
    unary=multi=0
    for form,root in sorted(roots.items()):
        row=signatures(fit,root,features[root],params)
        if max(row)<0:continue
        unary+=row[0]>=0
        multi+=sum(i>=0 for i in row[1:])>1
        verbs[form]=rows.setdefault(row,len(rows))
    table=lexicon(verbs,nouns)
    table.update(actions=ACTIONS,classes=NAMES,decisions=list(rows))
    output(folder/'model.json',table)
    np.savez_compressed(folder/'weights.npz',**archive)
    details=dict(splits=splits,params=params,verbLabels=len(fit['v']),nounLabels=len(fit['n']),
                 compatibleRoots=len({roots[w] for w in verbs}),verbs=len(verbs),unary=unary,
                 ambiguous=multi,nouns=len(nouns),roles=len(table['roles']),decisions=len(rows),
                 stems=len(table['stems']),terminals=len(table['terminal']),words=table['words'],
                 model=digest(folder/'model.json'),sources={f:digest(f) for f in ['learn.py','support.py','freeze.json']})
    output(folder/'training.json',details)
    print('Training',details,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',default='sense',nargs='?')
    args=p.parse_args()
    assert re.fullmatch('[a-zA-Z0-9_-]+',args.folder)
    train(HERE/args.folder)
