"""Transfer a learned grip correction across designs. Factorized lexical roles.
No direct-object-conditioned artwork, completed images or per-triple tables.
"""
from varbind import *
from varhandling.correction import offsets,translate
import base64
def unpack(text):
    return np.frombuffer(base64.b64decode(text),'<u2')
def center(x,h,w,scale):
    x=x.repeat(scale,1).repeat(scale,2)
    y=np.full((len(x),h,w),16,'u1')
    l=(w-x.shape[2])//2;t=(h-x.shape[1])//2
    y[:,t:t+x.shape[1],l:l+x.shape[2]]=x
    return y
def minify(x):
    # Half-size conditions for two- and three-object requests. Use one
    # shared 2x2 categorical reducer irrespective of the identity.
    u=x.reshape(-1,24,2,24,2).transpose(0,1,3,2,4).reshape(-1,24,24,4)
    eq=(u[...,None,:]==u[...,None]).sum(-1)
    order=eq*4+np.array([0,2,3,1])
    dark=np.where(u==0,1,0)
    order+=dark
    return np.take_along_axis(u,order.argmax(-1)[...,None],-1)[...,0]
class Joint(Binding):
    def __init__(self,name,source='picnic'):
        super().__init__(name,source)
        self.c['edition']='Neuron Assembly'
    def insert(self,table,fields):
        d,b,g=self.d,self.b,self.g
        ids=sorted(set(r['legacyId'] for r in table if r['legacyId']>=b['count']))
        if not ids:return
        start=FIRST+b['count']
        assert ids==list(range(b['count'],b['count']+len(ids)))
        shift=lambda k:k+(len(ids) if k>=start else 0)
        # The lexical range must remain dense. Route and artwork IDs are
        # in different spaces, and must not be renumbered.
        for row in d['lex'].values():
            row[0]=shift(row[0])
            if len(row)>6:row[6]=shift(row[6])
        d['combine']=[[shift(i),j,k,shift(h)] for i,j,k,h in d['combine']]
        d['empty']=shift(d['empty'])
        for record in d['relations']+b['relations']:record['index']=shift(record['index'])
        d['motion']=list(map(shift,d['motion']))
        d['bodyTable']=[list(map(shift,t)) for t in d['bodyTable']]
        b['templates']={k:shift(h) for k,h in b['templates'].items()}
        groups={item['legacyId']:item for item in varsnacks.ALL_GROUPS}
        solo=[];home=g['defaults'][self.head[FIRST+929]['phrase']]
        for i in ids:
            group=groups[i];word=group['prompt'];phrase='a '+word
            assert group.get('new') and phrase not in g['defaults']
            row=dict(actor=group['noun'],action='show table',phrase=phrase,forms=[phrase],noun=i,color='base')
            g['defaults'][phrase]=home
            self.head.insert(FIRST+i,row)
            designs=[v for v,t in zip(fields,table) if t['legacyId']==i]
            solo.append(designs[0])
            actors=[]
            for j,x in enumerate(self.actor(center(np.stack(designs),128,192,2))):
                actors.append(len(self.a))
                self.a.append(dict(kind='noun',actor=group['noun'],action=row['action'],color='base',noun=i,gesture=j,slot=j,view='profile'))
                self.extra.append(x)
            self.r['actorIds'].insert(FIRST+i,self.acts(actors))
            d['groups'].append(d['groups'][929])
            b['profiles'].append(['stock','-',[]])
        for key,h,w in [('object',64,96),('portraits',72,80)]:
            codes=self.actor(center(np.stack(solo),h,w,1)).reshape(-1)
            b[key]=pack(np.concatenate((unpack(b[key]),codes)))
        d['count']=b['count']=len(b['profiles'])
        self.group=archetypes(g)
        assert len(self.r['actorIds'])==len(self.head)
        assert all(self.head[FIRST+k]['noun']==k for k in range(b['count']))
    def profiles(self):
        import varsages
        rows,x=varsages.load('train')
        teacher=Teacher('sages')
        assert teacher.d['keysHash']==hashrow([{k:r[k] for k in teacher.d['keys']} for r in rows])
        v=teacher.predict(rows)[:,0,12:84,56:136].argmax(-1).cpu().numpy().astype('u1')
        assert v.shape==(3,72,80) and len(set(k.tobytes() for k in v))==3
        b=self.b;label=rows[0]['legacyId'];k=b['custom'].index(label)
        assert self.head[FIRST+label]['actor']=='person-mage'
        faces=unpack(b['portraits']).reshape(-1,36,40).copy()
        alts=unpack(b['alternates']).reshape(-1,2,36,40).copy()
        q=self.actor(v)
        faces[label]=q[0];alts[k]=q[1:]
        b.update(portraits=pack(faces),alternates=pack(alts))
        # Use the same inferred face bank for the isolated subject.
        solo=[]
        for j,z in enumerate(self.actor(center(v,128,192,1))):
            solo.append(len(self.a))
            self.a.append(dict(kind='noun',actor='person-mage',action='show ground',color='base',noun=label,gesture=j,slot=j,view='profile'))
            self.extra.append(z)
        self.r['actorIds'][FIRST+label]=self.acts(solo)
        put(self.root/'faces.json',dict(teacher=teacher.d['checkpoint'],train=[r['source'] for r in rows],inference=sha256(v).hexdigest(),codeHash=sha256(q).hexdigest()))
    def objects(self):
        table,x=predict_prop(self.source)
        self.profiles()
        self.insert(table,x)
        delta=offsets(x,release='hand')
        shifted=translate(x,delta)
        q=self.actor(shifted)
        bins=defaultdict(dict)
        for r,z in zip(table,q):bins[r['legacyId']][r['layout']]=z
        custom=sorted([i for i,k in bins.items() if len(k)>1])
        indices=range(self.b['count'])
        base=np.stack([bins[i][0] for i in indices])
        alts=np.stack([bins[i][j] for i in custom for j in [1,2]])
        order={r['legacyId']:k for k,r in enumerate(table) if not r['layout']}
        tiny=self.actor(minify(x[[order[i] for i in indices]]))
        assert len(base)==len(set(a.tobytes() for a in base))
        self.tools=dict(first=len(self.a),masks={},tools=pack(base),variants=pack(alts),custom=custom,mini=pack(tiny))
        self.b.update(handling=self.tools)
        put(self.root/'grip.json',dict(predictor=digest(ROOT.parent/'varhandling/correction.json'),fields=len(x),training='varhandling',changed=int((delta!=0).any(1).sum()),
            registered=digest(DATA/self.source/'teacher.npz'),distinct=len(base),designs=len(table),loss=int((x!=16).sum()-(shifted!=16).sum())))
        print('Registered',len(base),'independent object codes, adjusted',int((delta!=0).any(1).sum()),'of',len(table),'placements',flush=True)
    def grammar(self):
        super().grammar()
        d=self.d;words=d['lex'];cfg=d['binding'];role=len(d['relations'])
        def omit(k):
            words.pop(k,None);d['tags'].pop(k,None)
        def putword(k,v,t):
            if not re.fullmatch('[a-z ]+',k):return
            words[k]=v;d['tags'][k]=t
        # Remove indivisible character + action scenes for any action now
        # covered by this model. Otherwise e.g. 'cat reading' eats the
        # subject and the verb before a following object can bind.
        merged=[]
        for term,v in list(words.items()):
            if v[0]>=0 and self.head[v[0]]['action'] in WORDS:
                merged.append(term)
                omit(term)
        for phrase in ['with a book','having ramen','enjoying noodles','enjoying ramen','holding a fishing rod','with a crystal','looking at a book']:
            omit(phrase)
        for item in varsnacks.ALL_GROUPS:
            i=FIRST+item['legacyId']
            for term in [item['prompt'],*item['aliases']]:
                if term not in words or item.get('new') and words[term][0]<0:
                    putword(term,[i,-1,-1,-1,-1],'noun')
        for i,s in {929:'black berries|black berry|blackberry fruit',296:'ramen|noodles|noodle|noodle bowl|bowl of ramen|bowl of noodles|ramen bowl|bowl of ramen noodles|noodle soup|ramen noodles',
            394:'story|story book|storybook|storybook page|textbook|comic book|open book',1091:'bone|bones|dog bone',1092:'sword|swords|broadsword|blade',
            224:'juice|soft drink|cola|pop',54:'present|gift|package',1006:'lemonade',1002:'water|plain water',1085:'magic orb|orb',
            665:'coffee|coffee mug|cup of coffee',303:'tea|cup of tea'}.items():
            for term in s.split('|'):putword(term,[FIRST+i,-1,-1,-1,-1],'noun')
        for a,terms in {'eating':'enjoying|eats some|having some|chomping|chomping on|having a taste of',
            'drinking':'swigging|taking a drink of|drinking from a bottle of','reading':'reading from|leafing through|looking at the pages of','holding':'holding on to|holding onto|looking at|clasping'}.items():
            for k in terms.split('|'):putword(k,[-1,d['actions'].index(a),-1,-1,-1,role],'action')
        # Explicit counts are a separate compositional feature.
        for term,n in [('two',2),('a pair of',2),('a couple of',2),('three',3),('four',4)]:
            putword(term,[-1,-1,-1,-1,-1,-1,-1,n],'count')
        cfg.update(amounts=[2,3,4])
        cfg.update(implicit=[{'eating':283,'drinking':665,'holding':356,'reading':394,'throwing':44,'catching':44,'carrying':54,'lifting':54}.get(k,-1) for k in d['actions']])
        put(self.root/'factored.json',dict(merged=len(merged),counts=cfg['amounts'],removed=sorted(merged),actions=cfg['actions']))
        assert not any(v[0]>=0 and self.head[v[0]]['action'] in WORDS for v in words.values())
        print('Removed',len(merged),'inseparable action phrases.',flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('name');ap.add_argument('--source',default='picnic')
    Joint(**vars(ap.parse_args())).run()
