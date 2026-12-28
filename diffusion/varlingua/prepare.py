"""Freeze spelling families, typo augmentations and control words without loading a model."""
from pathlib import Path
import ast,collections,hashlib,json,os,random,re,zipfile

HERE=Path(__file__).resolve().parent
DATA=HERE.parent
OUT=HERE/'out'
OUT.mkdir(exist_ok=True)
STRICT=DATA/'varwords/out/strict.jsonl'
BLOCKED=DATA/'varwords/out/aliases.json'
LEX=DATA/'latent/varfree.py'
WN=DATA/'atlas/data/wordnet.zip'
SEED='varlingua-v1-20261228'
def digest(b):return hashlib.sha256(b).hexdigest()
def sha(p):return digest(p.read_bytes())
def key(*items):
    return int(digest((' '.join([SEED,*map(str,items)])).encode())[:16],16)
def line(d):
    return (json.dumps(d,ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def write(p,d):
    p.write_bytes((json.dumps(d,ensure_ascii=True,indent=1,allow_nan=False)+'\n').encode())
def rows(p):return [json.loads(row) for row in p.read_bytes().splitlines()]
def emit(path,items):path.write_bytes(b''.join(line(d) for d in items))
def spaced(text):return bool(re.fullmatch('[a-z]+',text))
def label(t):
    return dict(id=int(t[1:])) if t[0]=='n' else dict(action=t[1:])
def snapshot():
    p=HERE/'source.json'
    if p.exists():return json.loads(p.read_bytes())
    # Parse constants without importing project training modules.
    tree=ast.parse(LEX.read_text(encoding='utf8'))
    const={node.targets[0].id:ast.literal_eval(node.value) for node in tree.body if isinstance(node,ast.Assign)
           and isinstance(node.targets[0],ast.Name) and node.targets[0].id in ('ACTS','PLACE','COLS','LIGHT')}
    assert len(const)==4
    keys={k:sorted({s for t in vals.values() for s in t.split('|') if spaced(s)}) for k,vals in const.items()}
    acts={k:[s for s in v.split('|') if spaced(s)] for k,v in const['ACTS'].items()}
    rec=dict(sha=sha(LEX),acts=acts,reserved=sorted(set().union(*keys.values())))
    write(p,rec)
    return rec

def lexicon():
    cfg=snapshot()
    verbs={s:'v'+a for a,vals in cfg['acts'].items() for s in vals}
    reserves=set(cfg['reserved'])
    words={};excluded=[]
    for r in rows(STRICT):
        w=r['term']
        if not spaced(w):continue
        if w in reserves:
            excluded.append(w);continue
        words[w]=dict(label='n'+str(r['id']),origin=r['origin'],base=r['base'])
    for w,a in verbs.items():
        # Known typo variants in the hand inventory remain reserved but supply no labels.
        if w in {'dirving','drivin','drving','chopsticks'}:continue
        words[w]=dict(label=a,origin='verb',base=w)
    reserved=set(json.loads(BLOCKED.read_bytes()))|reserves
    return words,reserved,excluded

def close(a,b):
    if a==b:return True
    if abs(len(a)-len(b))>1:return False
    if len(a)!=len(b):
        if len(a)>len(b):a,b=b,a
        return any(a==b[:i]+b[i+1:] for i in range(len(b)))
    d=[i for i,(x,y) in enumerate(zip(a,b)) if x!=y]
    return len(d)<=1 or (len(d)==2 and d[1]==d[0]+1 and a[d[0]]==b[d[1]] and a[d[1]]==b[d[0]])
def stems(w):
    r={w}
    for tail in ('ing','es','er','ed','s','ies','ers','ly','y','ie','ed','let'):
        if w.endswith(tail) and len(w)>len(tail)+2:
            k=w[:-len(tail)];r.update([k,k+'e'])
            if tail=='ies':r.add(k+'y')
            if len(k)>3 and k[-1]==k[-2]:r.add(k[:-1])
    return r

def split(words):
    # Connect irregular base forms and simple spelling variants *within* each label.
    classes=collections.defaultdict(list)
    for w,d in words.items():classes[d['label']].append(w)
    selected={}
    for tag,lex in classes.items():
        pool=set(lex);families=[]
        while pool:
            first=min(pool);fam={first};pool.remove(first)
            while True:
                more={b for b in pool for a in fam if words[a]['base']==words[b]['base'] or
                      close(a,b) or stems(a)&stems(b) or min(len(a),len(b))>=4 and (a in b or b in a)}
                if not more:break
                fam.update(more);pool-=more
            families.append(sorted(fam))
        # A family trial requires at least one known family of the same class.
        held=set()
        if len(families)>1 and key('family',tag)%4<3:
            held=set(min(families,key=lambda f:key('choose',tag,*f)))
        for w in lex:
            if w in held:role='root'
            elif words[w]['origin']=='plural' and words[w]['base'] in words and key('inflect',w)%5==0:role='inflection'
            else:role='train'
            selected[w]={**words[w], 'split':role}
    train={w for w,r in selected.items() if r['split']=='train'}
    assert {selected[w]['label'] for w in train}==set(classes)
    assert all(r['base'] in train for w,r in selected.items() if r['split']=='inflection')
    return dict(sorted(selected.items()))

def dictionary():
    # Use the local WordNet list solely to protect real words and create unrelated controls.
    words=set()
    with zipfile.ZipFile(WN) as f:
        for kind in ['noun','verb','adj','adv']:
            for ext in ['index.'+kind,kind+'.exc']:
                for l in f.read('wordnet/'+ext).decode('ascii').splitlines():
                    if not l or l[0]==' ':continue
                    word=l.split(' ',1)[0].lower()
                    if spaced(word):words.add(word)
    return words

KEYS=('qwertyuiop','asdfghjkl','zxcvbnm')
ADJ={c:line[max(0,i-1):i]+line[i+1:i+2] for line in KEYS for i,c in enumerate(line)}
def forms(w):
    d={}
    def put(v,k):
        if v!=w and len(v)>=3:d.setdefault(v,k)
    for i,c in enumerate(w):
        if i and w[i-1]!=c:put(w[:i-1]+c+w[i-1]+w[i+1:],'transpose')
        put(w[:i]+w[i+1:],'deletion')
        put(w[:i]+c+w[i:],'repeat')
    for i,c in enumerate(w):
        for x in ADJ[c]:put(w[:i]+x+w[i+1:],'adjacent')
    return d
def nonwords(n,mode,avoid):
    rng=random.Random(key('nonce',mode))
    result=set()
    while len(result)<n:
        length=rng.randint(4,12)
        letters='abcdefghijklmnopqrstuvwxyz';v='aeiou';c='nrstlmdpkbfgwzvx'
        w=''.join(rng.choice(letters if mode=='random' else (c,v)[i%2]) for i in range(length))
        if w not in avoid:result.add(w)
    return sorted(result)
def prepare():
    words,reserved,excluded=lexicon();p=split(words);wn=dictionary()
    tags=collections.Counter(d['split'] for d in p.values())
    base=sorted(w for w,d in p.items() if d['split']=='train')
    candidates=collections.defaultdict(list)
    for w in base:
        if not 4<=len(w)<=16:continue
        for typo,method in forms(w).items():
            if typo not in reserved:candidates[typo].append((w,method))
    clean=[];familiar=[];collisions=[];challenge=[];protected=[];training=[]
    bybase=collections.defaultdict(list)
    for typo,records in sorted(candidates.items()):
        labels={p[w]['label'] for w,k in records}
        if typo in wn:protected.append(typo);continue
        if len(labels)!=1:collisions.append(typo);continue
        w,k=min(records,key=lambda x:(p[x[0]]['origin']=='plural',x))
        if len(typo)<4:continue
        bybase[w].append((typo,k))
    for w in base:
        label=p[w]['label']
        clean.append([w,label])
        options=sorted(bybase[w],key=lambda x:key('aug',x[0]))
        for j,(term,k) in enumerate(options):
            pair=[term,label,w,k]
            if j<min(7,len(options)//3):training.append(pair)
            elif key('proposal',term)%7==0:familiar.append(pair)
            else:challenge.append(pair)
    # The decoder never receives a target in the proposal pool. Parent root metadata
    # only determines controlled benchmark truth after the scorer has run.
    known={r[0] for r in training}|reserved
    qknown=known|set(candidates)|wn
    stress=[]
    for t,tag,w,k in sorted(familiar,key=lambda z:key('two',z[0])):
        choices=sorted(o for o in forms(t) if not close(w,o) and o not in qknown)
        if choices:
            j=key('edit',w,t)%len(choices)
            stress.append([choices[j],tag,w,'double']);qknown.add(choices[j])
        if len(stress)>=700:break
    # No support or training claim is made for the discarded multiword classes.
    tests=collections.defaultdict(list)
    for w,d in p.items():
        if d['split']!='train':tests[d['split']].append([w,d['label'],d['base'],d['origin']])
    tests['one_edit']=sorted(familiar,key=lambda z:key('single',z[0]))[:1800]
    tests['two_edit']=stress
    tests['real_neighbor']=[[w,None,None,'real'] for w in sorted(protected,key=lambda s:key('near',s))[:750]]
    tests['real_far']=[[w,None,None,'real'] for w in sorted((w for w in wn-reserved-set(candidates) if 4<=len(w)<=12),key=lambda s:key('far',s))[:1000]]
    for mode in ['random','pronounceable']:
        nonce=nonwords(1000,mode,qknown);qknown.update(nonce)
        tests[mode]=[[w,None,None,mode] for w in nonce]
    tests['ambiguous']=[[w,None,None,'ambiguous'] for w in sorted(collisions,key=lambda s:key('amb',s))[:500]]
    hold=[t[0] for suite in tests.values() for t in suite]
    assert len(hold)==len(set(hold))
    for left,right in [(training,challenge),(training,clean),(challenge,clean)]:
        assert not set(x[0] for x in left)&set(y[0] for y in right)
    assert not set(t[0] for t in training+challenge+clean)&set(hold)
    # Bound the proposed words by root and prefer realistic omissions and swaps.
    limited=[]
    rootCounts=collections.Counter()
    for item in sorted(challenge,key=lambda r:({'transpose':0,'deletion':1,'repeat':2,'adjacent':3}[r[3]],key('order',r[0]))):
        cap=14 if item[1].startswith('v') else 6
        if rootCounts[item[2]]<cap:
            limited.append(item);rootCounts[item[2]]+=1
    files={'base.jsonl':[[w,v] for w,v in p.items()],'clean.jsonl':clean,'augmented.jsonl':training,'proposals.jsonl':limited,
           'tests.jsonl':[[k,*r] for k in sorted(tests) for r in tests[k]]}
    hashes={k:digest(b''.join(line(r) for r in v)) for k,v in files.items()}
    meta=dict(seed=SEED,sources={k:sha(path) for k,path in {'strict':STRICT,'blocklist':BLOCKED,'wordnet':WN,'snapshot':HERE/'source.json'}.items()},
      hashes=hashes,classes=len({r[1] for r in clean}),counts=dict(tags),excludedReserved=sorted(excluded),trainingAugmentations=len(training),
      protected=len(protected),competing=len(collisions),proposalCount=len(limited),testSizes={k:len(v) for k,v in tests.items()})
    freeze=HERE/'freeze.json'
    if not freeze.exists():write(freeze,meta)
    assert meta==json.loads(freeze.read_bytes())
    for name,items in files.items():emit(OUT/name,items)
    print(json.dumps(meta,indent=1))
if __name__=='__main__':prepare()
