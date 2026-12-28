"""Exploratory sense pooling. No test strings or labels are read here."""
from collections import Counter
from zipfile import ZipFile
import re
import numpy as np
from lexdb import SOURCE, STOP

def cue_table(fit):
    cue={}
    for pos in ['n','v']:
        for w,labels in fit[pos].items():
            if len(labels)!=1 or 4 in labels:continue
            cue.setdefault(w,set()).update(labels)
    return {w:next(iter(ids)) for w,ids in cue.items() if len(ids)==1}

def noun_clues(z,fit):
    # The first WordNet sense can hide concrete objects. Follow all senses
    # for up to three hypernym links to a labeled ancestor, rejecting ties.
    labels=cue_table(fit)
    anchor={i:labels[parts[1]] for i,parts in z.nounraw.items() if parts[1] in labels and parts[1] in fit['n']}
    current={k:frozenset([v]) for k,v in anchor.items()}
    for _ in range(3):
        more={}
        for node,(_,_,parents) in z.nounraw.items():
            if node in current:continue
            options=frozenset().union(*(current.get(k,()) for k in parents))
            if options:more[node]=options
        current.update(more)
    out={}
    with ZipFile(SOURCE) as arc:
        for line in arc.read('wordnet/index.noun').decode('ascii',errors='replace').splitlines():
            if line.startswith(' '):continue
            parts=line.split()
            hits=set().union(*(current.get(int(k),()) for k in parts[-int(parts[2]):]))
            if len(hits)==1:out[parts[0]]=next(iter(hits))
    return out

def support(z,fit,terms,d,ids,target):
    # Per-action domain likelihoods are normalized within each action.
    # The background class has many more labeled words than each action.
    counts=np.asarray(d[ids].T@target)
    prob=(counts+.07)/(counts.sum(0,keepdims=True)+counts.shape[0]*.07)
    affinity=d@prob
    topic=(affinity[:,:4]>=.09)&(affinity[:,:4]>=1.45*affinity[:,4:])
    # Each graph sense gets an independent vote. A rare sense can support
    # a cue in the presence of a matching target without dominating alone.
    labels=cue_table(fit)
    lex={};freq=Counter()
    for i,(_,lemmas,edges,gloss) in z.node.items():
        row=Counter()
        for token in gloss:
            if token in STOP or len(token)<=2:continue
            key=z.root(token)
            if key not in labels and token.endswith('s'):key=token[:-1]
            if key in labels:row[key]=max(row[key],.83)
        for j in edges.get('@',[]):
            for word in z.node[j][1]:
                if word in labels:row[word]=max(row[word],.93)
        for word in lemmas:
            if word in labels:row[word]=max(row[word],1.0)
        lex[i]=row
        freq.update(row.keys())
    pooled=np.zeros((len(terms),4))
    for r,word in enumerate(terms):
        for rank,i in enumerate(z.verbs.get(word,())):
            vector=np.zeros(4)
            for cue,v in lex[i].items():
                vector[labels[cue]]+=v*min(1.,(24./freq[cue])**.5)
            pooled[r]=np.maximum(pooled[r],vector/(1.+.055*rank))
    return pooled,topic,prob

def verb_row(term,fit,raw,pooled,topic):
    if term in fit['v']:
        choices=fit['v'][term]-{4}
        if not choices:return None
        unary=next(iter(choices)) if len(fit['v'][term])==1 else -1
        return (unary,*(a if a in choices else -1 for a in range(4)))
    direct=raw[:4]+.32*pooled
    top=int(direct.argmax())
    runner=max(raw[4],np.delete(direct,top).max())
    unary=top if direct[top]>=.28 and direct[top]>=runner+.11 else -1
    plausible=(direct>=.05)|(topic&(raw[4]<.13))
    veto=(raw[4]>.22)&(raw[4]>direct+.10)
    valid=[a if plausible[a] and not veto[a] and direct[top]<=direct[a]+.30 else -1 for a in range(4)]
    if unary<0 and max(valid)<0:return None
    return tuple([unary,*valid])

def inflections(z,term):
    out=set(z.forms(term))|{term}
    # The earlier inverse lemmatizer excludes a two-letter stem after
    # stripping a suffix. Apply the forward rule to those roots as well.
    if re.search('[^aeiou]y$',term):out.add(term[:-1]+'ies')
    if z.irregular.get(term):
        out.discard(term+'ed')
    return sorted(out)
