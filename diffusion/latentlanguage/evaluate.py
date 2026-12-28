"""Frozen panel scoring, independent conditional decisions, and font parity."""
import argparse, csv, json, sys, os, random, time
from pathlib import Path
from collections import Counter
import numpy as np
import uharfbuzz as hb
from fit import HERE, NAMES, readrows, verify, digest, morphology
sys.path.insert(0,str(HERE.parent/'latent'))
from grammar import Parse, ACTIONS
from infer import Sampler

BASE=HERE.parent/'latent/detail/context'
PRIORS=HERE.parent/'latent/design/fit/split'
def read(p):return json.loads(p.read_bytes())
def write(p,x):p.write_bytes((json.dumps(x,indent=2,sort_keys=True)+'\n').encode())
def shape(font,text,step=None):
    font.set_variations({'PLAY':step} if step is not None else {})
    buf=hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font,buf)
    return tuple(i.codepoint for i in buf.glyph_infos)

class Selector:
    def __init__(self,path):
        self.hb=hb.Font(hb.Face((path/'Selector.ttf').read_bytes()))
        self.meta=read(path/'Selector.json')
        self.first,self.a,self.w=(self.meta[k] for k in ('first','a','w'))
    def ids(self,prompt,seed):
        alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZ234567'
        ids=shape(self.hb,prompt+'|'+alpha[seed&31])
        return tuple(k-self.first for k in ids)
    def __call__(self,prompt,seed):
        ids=self.ids(prompt,seed)
        if len(ids)!=2:return None
        a,b=ids
        if not (0<=a<self.a and self.a<=b<self.a+self.w):return None
        assert a%16==seed%16 and (b-self.a)%4==int(seed%16>=10)+2*int(seed%32>=16)
        return a//16,(b-self.a)//4

class Reference:
    """Reference parser from learned role IDs and a frozen syntax."""
    def __init__(self,path):
        self.model=m=read(path/'model.json')
        self.stems=dict(m['stems'])
        self.grammar=g=read(BASE/'Latent.json')['composition']
        self.canonical=Parse(g)
        self.settings={form:i for i,x in enumerate(g['settings']) for form in x['forms']}
        self.order=sorted(self.settings,key=len,reverse=True)
        self.actors={}
        self.defaults=[]
        for i,x in enumerate(g['subjects']):
            actor=' '.join(p for p in (x['color'],x['actor']) if p)
            self.actors.setdefault(actor,{})[ACTIONS.index(x['action'])]=i
            self.defaults.append(g['defaults'][x['phrase']])
    def role(self,word):
        root,idx=morphology(word)
        state=self.stems.get(root)
        if state is None:return None
        role=self.model['terminal'][state][idx]
        return self.model['roles'][role] if role>=0 else None
    def predict(self,predicate):
        roles=[self.role(w) for w in predicate.split(' ')]
        if None in roles:return None
        for kind in ('aux','adv'):
            if roles and roles[0][2]==kind:roles.pop(0)
        if not roles:return None
        v=roles.pop(0)[0]
        if v<0:return None
        row=self.model['decisions'][v]
        if not roles:return row[0] if row[0]>=0 else None
        for kind in ('prep','det','adj'):
            if roles and roles[0][2]==kind:roles.pop(0)
        if len(roles)!=1:return None
        n=roles[0][1]
        if n<0:return None
        return row[n+1] if row[n+1]>=0 else None
    def __call__(self,prompt):
        try:return self.canonical(prompt)
        except ValueError:pass
        phrase=prompt.removeprefix('a ').removeprefix('the ').removeprefix('lonely ')
        setting=None
        for word in self.order:
            if phrase.endswith(' '+word):
                setting=self.settings[word]
                phrase=phrase[:-len(word)-1]
                break
        for actor,subjects in self.actors.items():
            if phrase.startswith(actor+' '):
                action=self.predict(phrase[len(actor)+1:])
                if action is None:return None
                i=subjects[action]
                return i,action*16+(self.defaults[i] if setting is None else setting)
        return None
    def text(self,pair):
        subject,world=pair
        return self.grammar['subjects'][subject]['phrase']+' '+self.grammar['settings'][world%16]['phrase']

def canonical(folder):
    source=read(BASE/'Latent.json')['composition']
    base,model=Selector(BASE),Selector(folder)
    n=0
    for s in source['subjects']:
        for form in s['forms']:
            for article in ('a ','the ',''):
                prefix=article+form[2:]
                for suffix in ['']+[' '+word for e in source['settings'] for word in e['forms']]:
                    text=prefix+suffix
                    seed=n%32
                    a,b=base.ids(text,seed),model.ids(text,seed)
                    assert len(a)==2 and a==b,(text,seed,a,b)
                    n+=1
    assert n==331650,n
    write(folder/'canonical.json',dict(n=n,seed='row index modulo 32',reference=digest(BASE/'Selector.ttf'),candidate=digest(folder/'Selector.ttf')))
    print('All',n,'accepted spellings retained both selector fields.',flush=True)

def evaluate(folder,replication=False):
    verify()
    model=Selector(folder)
    base=Selector(BASE)
    ref=Reference(folder)
    scores={};tests=[];examples=[]
    variants=[('a purple fox ','',0),('the silver robot ',' by the canal at dusk',14),
              ('green toad ',' at the harbor at night',31)]
    filename='replication.psv' if replication else 'test.psv'
    prefix='fresh-' if replication else ''
    if replication:
        for name,expected in read(HERE/'replication.json').items():
            assert digest(name)==expected,(name,'changed')
        family={row[2] for row in readrows(filename)}
        assert len(family)==48 and not family.intersection(row[2] for row in readrows('test.psv'))
        assert not family.intersection(' '.join(r[2] for r in readrows('fit.psv')).split())
    for i,(track,expected,root,predicate) in enumerate(readrows(filename)):
        for j,(subject,place,seed) in enumerate(variants):
            text=subject+predicate+place
            prediction=ref(text)
            result=model(text,seed)
            old=base(text,seed)
            assert prediction==result,(text,prediction,result)
            canon=subject+ACTIONS[NAMES.index(expected)]+place if expected!='none' else ''
            target=ref.canonical(canon) if canon else None
            if j==0:
                actual=NAMES[result[1]//16] if result else 'none'
                tests.append(dict(track=track,root=root,predicate=predicate,expected=expected,actual=actual,
                                  baseline=NAMES[old[1]//16] if old else 'none',correct=result==target))
                key=track
                for key in [track]+(['rootWithoutObject' if ' ' not in predicate else 'rootWithObject'] if track=='root' else []):
                    row=scores.setdefault(key,Counter())
                    row['total']+=1
                    row['baseline']+=int(old==target)
                    row['correct']+=int(result==target)
                    row['abstained']+=int(result is None)
                    row['wrongAction']+=int(result is not None and result!=target)
            examples.append(dict(text=text,seed=seed,actual=ref.text(result) if result else None,correct=result==target,expected=canon))
    with (folder/(prefix+'predictions.csv')).open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,list(tests[0]))
        w.writeheader()
        w.writerows(tests)
    write(folder/(prefix+'examples.json'),examples)
    if replication:
        write(folder/'fresh-scores.json',dict(panel=scores,selectorAgreement=len(examples)))
        print('New verb families',json.dumps(scores),flush=True)
        return
    rng=random.Random(517033)
    nonsense=[]
    for i in range(5000):
        word=''.join(rng.choice('aeiou' if j%2 else 'bcdfghjklmnpqrstvwxyz') for j in range(rng.randint(5,12)))
        text='a robot '+word+['',' a book',' the guitar',' a fish',' through the sky'][i%5]
        result=model(text,i)
        assert result==ref(text),(text,result,ref(text))
        if result:nonsense.append([text,ref.text(result)])
    write(folder/'nonce.json',dict(total=5000,seed=517033,matches=nonsense))
    write(folder/'scores.json',dict(panel=scores,selectorAgreement=len(examples),syntheticMatches=len(nonsense)))
    print(json.dumps(scores),len(nonsense),'synthetic matches',flush=True)

def fresh(folder):evaluate(folder,True)

def images(folder):
    ref=Reference(folder)
    legacy=Sampler(BASE,BASE,source=PRIORS)
    model=Sampler(folder,folder,source=PRIORS)
    checked=Counter()
    colored=set(model.meta['symbols'])
    examples=read(folder/'examples.json')
    if (folder/'fresh-examples.json').exists():examples+=read(folder/'fresh-examples.json')
    for j,x in enumerate(examples):
        sentence=model.text(x['text'],x['seed'])
        if x['actual'] is None:
            # Reject invalid conditionals without painting a random fallback.
            ids=shape(model.font.hb,sentence,8)
            assert not colored.intersection(ids),x
            checked['blank']+=1
            continue
        expected=legacy.text(x['actual'],x['seed'])
        for step,(z,pixels) in enumerate(legacy.sample(expected)):
            trace=shape(model.trace,sentence,step)
            assert len(trace)==model.n+1
            assert np.array_equal(trace[:-1],model.symbols[z.ravel()]),(x,step)
            model.font.test(sentence,pixels,step)
            if step==8:legacy.font.test(expected,pixels,step)
            checked['latent']+=model.n
            checked['pixels']+=pixels.size
        checked['drawn']+=1
    write(folder/'images.json',checked)
    print('All nine native stages',dict(checked),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('task',choices=['canonical','evaluate','images','fresh'])
    p.add_argument('out',default='primary',nargs='?')
    a=p.parse_args()
    folder=(HERE/a.out).resolve()
    assert folder.is_relative_to(HERE) and folder!=HERE
    globals()[a.task](folder)
