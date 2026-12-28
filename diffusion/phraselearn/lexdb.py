"""Minimal static reader for the local Princeton WordNet 3.0 data archive."""
from pathlib import Path
from zipfile import ZipFile
from collections import defaultdict, Counter
from functools import lru_cache
import re,hashlib
import numpy as np
from scipy.sparse import csr_matrix

SOURCE=Path('../atlas/data/wordnet.zip')
# Closed-class words do not contribute to lexical semantics.
STOP=set('''a an the this that these those his her him she he its their them our my your its you i we me itself himself herself themselves
am is are was were be being been do doing does did done have has had having can could may might must should will would ought
above after along alongside across apart around as at away against among between beside by down for from in into it of off on onto or over out past per through throughout to towards toward under up upon via with without within where when while who which what why how
and if nor than then there here but not no yes non both either each several some much many whole one other same two new also another all very more less together again just first next now own still straight right left
'''.split())
AUX={'be','do','have','want','like','let','seem','get','take','make','give','go','come','try','use'}
BAD=re.compile('[^a-z ]')
def words(s):return BAD.sub(' ',s.lower()).split()
def norm(s):return ' '.join(words(s))
def readrows(path):
 return [s.split('|') for s in Path(path).read_text(encoding='utf-8-sig').splitlines() if s.strip() and not s.startswith('#')]

class Lexicon:
 def __init__(self):
  self.verbs={};self.exc={};self.node={};self.nouns={};self.nounexc={};self.nounraw={}
  with ZipFile(SOURCE) as z:
   def read(n):
    return z.read('wordnet/'+n).decode('ascii',errors='replace').splitlines()
   self.license=hashlib.sha256(z.read('wordnet/LICENSE')).hexdigest()
   self.lexnames={int(x.split()[0]):x.split()[1] for x in read('lexnames')}
   for x in read('index.verb'):
    if x.startswith(' '):continue
    p=x.split();self.verbs[p[0]]=tuple(map(int,p[-int(p[2]):]))
   for f,D in [('verb.exc',self.exc),('noun.exc',self.nounexc)]:
    for line in read(f):
     p=line.split();D[p[0]]=p[1:]
   for line in read('data.verb'):
    if line.startswith(' '):continue
    a,_,b=line.partition('|');p=a.split()
    n=int(p[3],16)
    lemmas=tuple(p[4:4+2*n:2]);off=4+2*n
    refs=defaultdict(list)
    for k in range(int(p[off])):
     q=off+1+4*k
     if p[q+2]=='v':refs[p[q]].append(int(p[q+1]))
    self.node[int(p[0])]=(int(p[1]),lemmas,dict(refs),tuple(words(b.split(';')[0])))
   for line in read('data.noun'):
    if line.startswith(' '):continue
    p=line.split('|')[0].split();i=int(p[0]);n=int(p[3],16);off=4+2*n
    parents=tuple(int(p[off+2+4*t]) for t in range(int(p[off])) if p[off+1+4*t] in ('@','@i') and p[off+3+4*t]=='n')
    self.nounraw[i]=(int(p[1]),p[4],parents)
   for line in read('index.noun'):
    if line.startswith(' '):continue
    p=line.split();self.nouns[p[0]]=int(p[-int(p[2])])
  self.single=sorted(s for s in self.verbs if re.fullmatch('[a-z]{3,18}',s))
  self.phrasal=sorted(s for s in self.verbs if re.fullmatch('[a-z]{2,17}_[a-z]{2,7}',s))
  self.irregular=defaultdict(set)
  for k,xs in self.exc.items():
   for x in xs:self.irregular[x].add(k)
 @lru_cache(None)
 def lemmas(self,w):
  candidates=[w]+list(self.exc.get(w,()))
  for suffix,sub in [('ies','y'),('ied','y'),('es',''),('s',''),('ed','e'),('ed',''),('ing','e'),('ing',''),('en','e')]:
   if w.endswith(suffix):
    root=w[:-len(suffix)]
    if len(root)>2:
     candidates.append(root+sub)
     if not sub and root[-1]==root[-2]:candidates.append(root[:-1])
  return tuple(dict.fromkeys(x for x in candidates if x in self.verbs))
 @lru_cache(None)
 def root(self,w):
  z=self.lemmas(w);return z[0] if z else w
 @lru_cache(None)
 def family(self,w):
  # An inclusive morphology test for train/test splitting. Avoid conflating
  # unrelated corpus labels that merely share a short spelling prefix.
  forms={w,*self.lemmas(w)}
  for suffix in ['s','es','ing','ed','er','ers','ies','ied','ly','ness']:
   if w.endswith(suffix) and len(w)-len(suffix)>2:
    b=w[:-len(suffix)]
    forms.add(b)
    if b.endswith(tuple('bcdfghjklmnpqrstvwxyz')):forms.add(b+'e')
    if suffix in ('ies','ied'):forms.add(b+'y')
    if b[-1]==b[-2]:forms.add(b[:-1])
  return frozenset(forms)
 def forms(self,root):
  base=root.split('_')[0]
  tail=root[len(base):].replace('_',' ')
  forms={base,*self.irregular[base]}
  if re.search('[^aeiou]y$',base):forms.add(base[:-1]+'ies')
  elif base.endswith(('s','sh','ch','x','z','o')):forms.add(base+'es')
  else:forms.add(base+'s')
  if base.endswith('ie'):forms.add(base[:-2]+'ying')
  elif base.endswith('e') and not base.endswith(('ee','ye','oe')):forms.add(base[:-1]+'ing')
  else:forms.add(base+'ing')
  if base.endswith('e'):forms.add(base+'d')
  elif re.search('[^aeiou]y$',base):forms.add(base[:-1]+'ied')
  else:forms.add(base+'ed')
  if re.fullmatch('[^aeiou]*[aeiou][bcdfgjklmnprstz]',base):
   forms.discard(base+'ed');forms.discard(base+'ing')
   forms.add(base+base[-1]+'ed');forms.add(base+base[-1]+'ing')
  return sorted(w+tail for w in forms if re.fullmatch('[a-z]{3,20}',w) and self.root(w)==base)
 @lru_cache(None)
 def noun(self,w):
  key=w.replace('-','_').replace(' ','_')
  names=[key,*self.nounexc.get(key,()),key.removeprefix('action_')]
  if '_' in key:names.extend([key.split('_')[-1],key.split('_')[0]])
  for x in names:
   y=self.nouns.get(x)
   if y is None:continue
   lemmas=set()
   current={y}
   for _ in range(14):
    nxt=set()
    for j in current:
     if j not in self.nounraw:continue
     _,nm,ps=self.nounraw[j]
     lemmas.add(nm);nxt.update(ps)
    current=nxt
    if not current:break
   return self.lexnames[self.nounraw[y][0]],frozenset(lemmas)
  return 'unknown',frozenset()

 def features(self,root):
  # Sparse, frequency-weighted WordNet graph features. Test words are never
  # supervised labels. Sharing WordNet synsets is an explicit semantic prior.
  node=self.node
  row=Counter()
  def setmax(k,x):
   if row[k]<x:row[k]=x
  for rank,i in enumerate(self.verbs.get(root,())[:12]):
   strength=1/(1+rank*.40)**.65
   dom,lemmas,edges,gloss=node[i]
   setmax('domain:'+str(dom),strength*.19)
   for lemma in lemmas:
    if lemma not in AUX|STOP:setmax('word:'+lemma,strength*.8)
   for w in gloss:
    if w in STOP or len(w)<=2:continue
    w=self.root(w)
    if w not in AUX:setmax('word:'+w,strength*.25)
   for rel,val in [('$',.78),('^',.47),('>',.22),('*',.18)]:
    for j in edges.get(rel,()):setmax('sense:'+str(j),val*strength)
   current={i}
   for dist,factor in enumerate([1,.59,.34,.18,.10]):
    nxt=set()
    for j in current:
     if j not in node:continue
     setmax('sense:'+str(j),strength*factor)
     if dist in {1,2}:
      for lemma in node[j][1]:
       if lemma not in AUX|STOP:setmax('word:'+lemma,strength*factor*.53)
     nxt.update(node[j][2].get('@',()))
    current=nxt
    if not current:break
  return row

 def matrix(self,terms):
  vocabulary={};idx=[];val=[];ptr=[0]
  for x in terms:
   v=self.features(x)
   for key,z in v.items():
    idx.append(vocabulary.setdefault(key,len(vocabulary)))
    val.append(z)
   ptr.append(len(idx))
  a=csr_matrix((np.asarray(val,float),idx,ptr),shape=(len(terms),len(vocabulary)))
  freq=np.asarray((a>0).sum(0)).ravel()
  w=np.clip(np.log((len(terms)+1)/(1+freq))**.48,1,3)
  a=a.multiply(w).tocsr()
  d=np.sqrt(np.asarray(a.multiply(a).sum(1)).ravel()+1e-12)
  return a.multiply((1/d)[:,None]).tocsr()
