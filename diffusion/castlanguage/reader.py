"""Frozen panel scoring, independent conditional decisions, and font parity."""
import argparse, csv, json, sys, os, random, time
from pathlib import Path
from collections import Counter
import numpy as np
import uharfbuzz as hb
from learn import HERE, NAMES, A, ACTIONS, BASE, readrows, verify, digest, morphology
sys.path.insert(0,str(HERE.parent/'latent'))
from grammar import Parse
from infer import Sampler

PRIORS=BASE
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
            values=self.actors.setdefault(actor,{})
            values[ACTIONS.index(x['action'])]=i
            if x['action']=='driving':
                for form in x['forms']:
                    if form.endswith(' driving a car'):
                        self.actors[form[2:-len(' driving a car')]]=values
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
        phrase=prompt.removeprefix('a ').removeprefix('an ').removeprefix('the ').removeprefix('lonely ')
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
    from hashlib import sha256
    transcript=sha256()
    for s in source['subjects']:
        for form in s['forms']:
            for article in source['articles']:
                prefix=article+form[2:]
                for suffix in ['']+[' '+word for e in source['settings'] for word in e['forms']]:
                    text=prefix+suffix
                    seed=n%32
                    a,b=base.ids(text,seed),model.ids(text,seed)
                    assert len(a)==2 and a==b,(text,seed,a,b)
                    transcript.update(bytes([seed])+np.array(b,dtype='<u2').tobytes())
                    n+=1
        if n%332500==0:print(n,'exact spellings',flush=True)
    assert n==1995000,n
    write(folder/'canonical.json',dict(n=n,transcript=transcript.hexdigest(),format='uint8 seed, two uint16LE relative selector IDs',seed='row index modulo 32',reference=digest(BASE/'Selector.ttf'),candidate=digest(folder/'Selector.ttf')))
    print('All',n,'accepted spellings retained both selector fields.',flush=True)
