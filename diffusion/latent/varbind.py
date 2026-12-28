"""Compile object-dependent verb arguments into one font.

This file never reads finished triple drawings. A body network, a learned
two-way landmark regressor, identity teachers and a common VQ posterior
supply independent factors. The language roles and fallback policy are authored.
"""
from varprop import *
import varcontact
import varhandling as vh
PARENT=OUT/'varfine'
WORDS={
'eating':'eating|eats|eat|ate|eaten|munch|munching|munches|munching on|munches on|taking a bite of|taking a bite out of|biting into|biting|bites into|bites|nibbling|nibbles|nibble|nibbling on|nibbles on|snacking on|snacks on|chewing|chews|chewing on|devouring|devours|gobbling|gobbling up|gobbles|swallowing|swallows|licking|tasting|tastes|having a bite of|eating some|feeding on',
'holding':'holding|holding onto|holding on to|holds|held|hold|grasping|grasps|grabbing|grabs|gripping|grips|cradling|clutching|clutches|hugging|hugs|hug|embracing|embraces|showing|shows|presenting|displaying|offering|offers|wielding|wields|handling|holding out|playing with|using|examining|inspecting|looking closely at|reaching for|getting|waving|giving|wearing gloves holding',
'drinking':'drinking|drink|drinks|drank|sipping|sips|sip|sipping on|drinking from|drinks from|chugging|gulps|gulping|slurping from|sipping from|taking a sip of|having a sip of|quaffing|quaffs|drinking some|drinking a cup of|sipping a cup of|having a cup of',
'carrying':'carrying|carry|carries|carried|carrying around|walking with|walking while holding|running with|bringing|brings|delivering|hauling|hauls|toting|walking carrying|transporting|fetching|fetches|walking around with',
'throwing':'throwing|throws|throw|threw|thrown|tossing|tosses|toss|tossed|pitching|flinging|flings|launching|launches|hurling|hurls|chucking|lobbing|juggling|juggles|releasing|casting away',
'catching':'catching|catches|catch|caught|receiving|receives|snatching|snatches|saving|blocking|trying to catch|about to catch',
'reading':'reading|reads|read|studying|study|studies|flipping through|leafing through|looking through|browsing|perusing|scanning|opening|opens|reading from',
'lifting':'lifting|lifts|lift|lifted|lifting up|raising|raises|raise|raised|holding above|holding up|holding high|picking up|picks up|hoisting|hoists|carrying overhead|raising up|showing off|holding aloft|brandishing|balancing'}
DEFAULT={'lifting':'mountains','throwing':'meadow','carrying':'autumn village','catching':'beach','reading':'workshop','eating':'cherry grove','drinking':'pine lake','holding':'meadow'}
def archetypes(g):
    ids=[]
    for i,(kind,shape,hues) in enumerate(g['stencil']['profiles']):
        s=g['subjects'][FIRST+i]['actor']
        if s in ['toad','frog','frog-face','lizard','turtle','crocodile','dinosaur']:key='toad'
        elif s in ['person-mage','mage','wizard','witch','elf','fairy','genie','vampire']:key='wizard'
        elif s=='pelican':key='pelican'
        elif s in ['robot','robot-face']:key='robot'
        elif s=='red-panda':key='red panda'
        elif kind=='feathers':key='bird'
        elif shape in vh.DESIGNS:key=shape
        elif shape=='hare':key='rabbit'
        elif shape=='raccoon':key='red panda'
        elif kind=='stock':key='robot'
        else:key='bear'
        ids.append(vh.DESIGNS.index(key))
    return ids
def masks(anchor,side,offset,visible):
    x,y=anchor
    assert x%2==0 and y%2==0
    left,top=x//2-side//2,y//2-side//2
    q=np.zeros((64,96),'u2');v=1+np.arange(side*side,dtype='u2').reshape(side,side)+offset
    i,j=max(top,0),max(left,0);s,t=min(64,top+side),min(96,left+side)
    q[i:s,j:t]=v[i-top:s-top,j-left:t-left]
    q[~visible]=0
    return q
def letters(n):
    return ''.join(chr(97+v) for v in divmod(n,26))
class Binding(Fine):
    def __init__(self,name,source):
        self.root=OUT/name;self.name=name;self.src=OUT/(name+'-source')
        self.source=source
        assert name.startswith('var') and self.root!=PARENT and not (self.root/'freeze.json').exists()
        self.root.mkdir(exist_ok=True);self.src.mkdir(exist_ok=True)
        self.p=get(PARENT/'prior.json')
        self.plan=get(OUT/(PARENT.name+'-source')/'plan.json')
        self.g=g=self.p['composition']
        self.head=g['subjects'];self.world=g['settings']
        self.d=g['loose'];self.b=g['stencil'];self.r=g['routing']
        self.a=self.plan['people']
        self.c=get(PARENT/'codec.json');self.c['edition']='Neuron Passage'
        self.nn=np.load(SITE/'motifs.npz')['conditions']
        self.tools={}
        self.group=archetypes(g)
        self.extra=[];self.routes={}
        torch.set_num_threads(1)
        torch.backends.cuda.matmul.allow_tf32=False
        torch.backends.cudnn.allow_tf32=False
    add=Hub.add
    place=Hub.place
    acts=Hub.acts
    expand=Hub.expand
    def objects(self):
        table,v=predict_prop(self.source)
        q=self.actor(v)
        bins=defaultdict(dict)
        for r,x in zip(table,q):bins[r['legacyId']][r['layout']]=x
        custom=sorted([i for i,k in bins.items() if len(k)>1])
        base=np.stack([bins[i][0] for i in range(SIZE)])
        alts=np.stack([bins[i][j] for i in custom for j in [1,2]])
        print('Distinct predicted tools',len(set(x.tobytes() for x in base)),'of',SIZE,'custom',len(custom),flush=True)
        self.tools=dict(first=len(self.a),masks={},tools=pack(base),variants=pack(alts),custom=custom)
        self.b.update(handling=self.tools)
    def hands(self):
        teacher=Teacher('handling')
        rows=list(vh.examples('train'))
        pos=varcontact.infer(rows)
        keys=teacher.d['keys']
        assert hashrow([{k:r[k] for k in keys} for r in rows])==teacher.d['keysHash']
        assert sha256(vh.load('train')[1].tobytes()).hexdigest()==teacher.d['corpus']
        for v in range(0,len(rows),16):
            batch=rows[v:v+16]
            bg,fg=teacher.predict(batch).unbind(1)
            a=bg*fg[...,16:];a[...,:16]+=fg[...,:16]
            # The learned hand foreground occludes both the head and item.
            ok=(fg[...,16].reshape(-1,64,2,96,2).mean((2,4))>.6).cpu().numpy()
            ink=self.actor(a.argmax(-1).cpu().numpy().astype('u1'))
            for j,(r,z,p) in enumerate(zip(batch,ink,ok)):
                face,prop=pos[v+j].tolist()
                f=r['gesture']%3
                mouth=self.mask(face[0]//2,face[1]//2,f,p)
                page=masks(prop,24,f*576,p)
                code=len(self.a)
                self.b['masks'][str(code)]=pack(mouth)
                self.tools['masks'][str(code)]=pack(page)
                tag=dict(action=r['action'],color=r['color'],gesture=r['gesture'],design=r['design'],kind='handling',view='profile',slot=r['gesture'],actor='scene',anchors=dict(face=face,prop=prop))
                self.a.append(tag)
                self.extra.append(z)
                self.routes.setdefault((r['design'],r['action']),[]).append(code)
        assert len(rows)==440 and len({int(i)%self.p['pages'] for i in self.b['masks']})==len(self.b['masks'])
    def grammar(self):
        d=self.d;words=d['lex'];role=len(d['relations'])
        # Add action classes independently of the noun list. A noun is
        # always an eligible grammatical object even when it is unusual.
        for act in WORDS:
            self.expand(act,'holding')
            if act not in d['actions']:
                d['actions'].append(act);d['motion'].append(-1)
                for row in d['bodyTable']:row.append(-1)
        poses=[]
        for i,design in enumerate(vh.DESIGNS):
            slots=[]
            for action in d['actions']:
                if action not in WORDS:
                    slots.append(-1);continue
                options=self.routes[(design,action)]
                home=self.place(DEFAULT[action],'daylight')
                index=template(self,action,options,home,['a gesture '+letters(i)+' '+action])
                slots.append(index)
            poses.append(slots)
        for term,values in list(words.items()):
            if values[1]>=0 and d['actions'][values[1]] in WORDS and values[0]<0:
                words[term]=[*values[:5],role]
        for phrase in ['holding a book','catching a fish','catching fish']:
            words.pop(phrase,None);d['tags'].pop(phrase,None)
        for act,variants in WORDS.items():
            for v in variants.split('|'):
                if v in words and words[v][0]>=0:continue
                words[v]=[-1,d['actions'].index(act),-1,-1,-1,role]
                d['tags'][v]='action'
        # Bare names of companies, people and scenes are never reverse
        # engineered. Use objects in the trained lexicon.
        catalog=get(DATA/'nouns/lexicon.json')
        names={r['name']:r['id'] for r in catalog}
        fixes={'water':'water-bottle','glass of water':'water-bottle','cup of water':'water-bottle','water bottle':'water-bottle',
         'coffee':'coffee-mug','mug of coffee':'coffee-mug','tea':'teacup-without-handle','milk':'glass-of-milk','soda':'cup-with-straw',
         'glass of milk':'glass-of-milk','crystals':'crystal-cluster','blackberries':'blackberry','noodle':'steaming-bowl',
         'ramen noodles':'steaming-bowl','a bowl of noodles':'steaming-bowl','bowl of ramen':'steaming-bowl','bowl of noodles':'steaming-bowl'}
        for phrase,key in fixes.items():
            if key not in names:continue
            words[phrase]=[names[key]+FIRST,-1,-1,-1,-1];d['tags'][phrase]='noun'
        stuff=get(ROOT.parent/'varsnacks/plan.json')['groups']
        for item in stuff:
            k=item['legacyId']+FIRST
            for phrase in [*item['aliases'],item['prompt']]:
                if not re.fullmatch('[a-z ]+',phrase):continue
                if phrase=='orange':
                    # Disambiguate in the font: orange fox versus an orange.
                    words['orange']=[*words['orange'][:5],-1,k]
                elif phrase not in words:
                    words[phrase]=[k,-1,-1,-1,-1];d['tags'][phrase]='noun'
        for key in ['at the beach','at a beach','by the beach','on the beach','along the beach']:
            words[key]=list(words['on a beach']);d['tags'][key]='setting'
        # Do not let narrower templates consume a different direct object.
        # The older specialized meal is a valid rendering for a bowl of noodles.
        keep=[[] for _ in d['actions']]
        # Preserve exact multiword legacy scenes when they already name both roles.
        # Other eligible eaters still get the independently conditioned bowl.
        d['binding']=dict(adjacent=True,poses=poses,group=self.group,keep=keep,designs=vh.DESIGNS,actions=list(WORDS))
        self.p.update(A=len(self.a))
        self.plan.update(grammar=self.g,people=self.a)
    def save(self):
        d=self.root
        for fn in ['worlds.u16','route.u16','fusion.u16','factors.npz','weights.npz','training.npz','fit.json','sampler.json','transition.u16','independent.u16','decoder.u8']:
            shutil.copyfile(PARENT/fn,d/fn)
        with (d/'actors.u16').open('wb') as f:
            with (PARENT/'actors.u16').open('rb') as g:shutil.copyfileobj(g,f)
            np.stack(self.extra).astype('<u2').tofile(f)
        put(self.src/'plan.json',self.plan)
        put(d/'prior.json',self.p);put(d/'codec.json',self.c)
        put(d/'field-change.json',dict(actors=len(self.a),worlds=self.p['W'],factors=digest(d/'factors.npz'),base=PARENT.name))
        put(d/'extension.json',dict(parent=digest(PARENT/'Latent.ttf'),plan=digest(self.src/'plan.json'),hand=digest(DATA/'handling/teacher.npz'),
            roleLayout=digest(DATA/'handling/contact.npz'),objectWeights=digest(DATA/self.source/'teacher.npz'),objectTeacher=self.source,
            decision='No merged actor plus object drawing, labels or targets used at runtime'))
        print(self.name,'saved',len(self.a),'fields',len(self.b['masks']),'stencil controls',flush=True)
    def run(self):
        self.objects();self.hands();self.grammar();self.save()
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('name');ap.add_argument('--source',default='implements')
    Binding(**vars(ap.parse_args())).run()
