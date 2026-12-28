"""Combine fitted conditions in a single 50k student. Generation reads no source pixels.
New teachers run only during fitting/compilation. All runtime decisions use native shaping.
"""
from vardata import *
from hdproject import safe,split,patches
from codec import assign
from grammar import Parse
from varactor import Outline
import torch,shutil,copy,re
import varsemantic as vs
DEVICE='cuda'
BASE=OUT/'varjoint50'
LIGHTS=['daylight','sunset','moonlight','dawn']
DEFAULTS={'ground':('driving','mountains','sunset'),'table':('playing keys','harbor','dawn'),
          'sky':('flying','pine lake','daylight'),'water':('fishing','sea cliffs','daylight')}
def fit_ids(net,rows):
    net.annotate(rows)
    return [r['anchors'] for r in rows]
class Hub:
    def __init__(self,name,base=BASE):
        self.name=name;self.root=d=OUT/name;self.base=base
        assert re.fullmatch('var[a-z0-9]+',name) and d!=base and not (d/'freeze.json').exists()
        torch.set_num_threads(1)
        torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
        self.src=OUT/(name+'-source')
        self.p=p=get(base/'prior.json');self.c=get(base/'codec.json')
        self.plan=get(OUT/(base.name+'-source')/'plan.json')
        self.g=g=p['composition'];self.r=r=g['routing']
        assert self.plan['grammar']==g
        self.head=g['subjects'];self.world=g['settings']
        self.a=self.plan['people'];self.b=self.plan['worlds']
        self.fg=list(np.fromfile(base/'actors.u16','<u2').reshape(-1,32,48))
        self.bg=list(np.fromfile(base/'worlds.u16','<u2').reshape(-1,32,48))
        assert len(self.fg)==len(self.a)==p['A'] and len(self.bg)==len(self.b)==p['W']
        self.centres=torch.tensor(np.load(BASE/'distribution.npz')['centers'],device=DEVICE)
        self.edge=torch.tensor(np.load(base/'factors.npz')['mixedCenters'],device=DEVICE)
        self.hist=dict(base=digest(base/'Latent.ttf'),oldActors=p['A'],oldWorlds=p['W'])
        self.r['packed']=True
        p['pages']=3200
    def expand(self,name,parent):
        if name in self.g['actions']:return
        k=len(self.world)
        a=self.g['actions'].index(parent)*k
        self.g['actions'].append(name)
        self.r['worldIds'].extend(copy.deepcopy(self.r['worldIds'][a:a+k]))
    def place(self,setting,light,view='profile'):
        return next(i for i,r in enumerate(self.world) if r['setting']==setting and r['light']==light and r['view']==view)
    def add(self,h,idx,setting):
        assert all(f.startswith('a ') and re.fullmatch('[a-z ]+',f) for f in h['forms'])
        assert len(idx)==self.r['climates']*self.r['slots']
        for f in h['forms']:
            assert f not in self.g['defaults'],f
            self.g['defaults'][f]=setting
        self.head.append(h)
        self.r['actorIds'].append(idx)
    def acts(self,ids):
        return (list(ids)*(self.r['slots']+1))[:self.r['slots']]*self.r['climates']
    @torch.no_grad()
    def paint(self,ink,alpha):
        v,blank,full=split(ink,alpha)
        n=len(self.centres)
        r=torch.full((len(v),),n,dtype=torch.long,device=DEVICE)
        if full.any():r[full]=assign(safe(v[full,:,:16]).sqrt().reshape(-1,256),self.centres)[0]
        mixed=~(blank|full)
        if mixed.any():r[mixed]=n+1+assign(v[mixed].sqrt().reshape(-1,272),self.edge)[0]
        return r.cpu().numpy().astype('<u2').reshape(-1,32,48)
    @torch.no_grad()
    def background(self,ink):
        ids=assign(patches(ink).sqrt().reshape(-1,256),self.centres)[0]
        return ids.cpu().numpy().astype('<u2').reshape(-1,32,48)
    def posters(self):
        import varensemble as ve
        teacher=Outline(ve.DIR,DEVICE)
        kinds={('toad','driving'):'vardrive',('fox','fishing'):'varfish',('cat','playing keys'):'varkeys'}
        choices=[0,4,8,11,1,5,6,9,2,7,3,10,12,13,14,15]
        todo={};counter=Counter()
        for h,mapping in zip(self.head,self.r['actorIds']):
            k=kinds.get((h['actor'],h['action']))
            if not k:continue
            api=ve.DOMAINS[k]
            pool=list(api.TRAIN_PAIRS)+list(api.HELD_PAIRS)
            for ix,code in enumerate(mapping):
                old=self.a[code]
                if old.get('view','profile')!='profile':continue
                slot=ix%self.r['slots'];pair=pool[choices[slot]]
                a=ve.pose(k,pair,200+slot,h['color'],int(old.get('paint',old.get('keyboardPaint','0'))),old['light'])
                a.pop('split')
                a.update(kind=k,slot=slot)
                if code in todo:assert todo[code]==a
                else:todo[code]=a;counter[k]+=1
        indices=list(todo.keys())
        for ix in range(0,len(todo),24):
            subset=indices[ix:ix+24]
            xs=[ve.normalize(todo[i]['kind'],todo[i]) for i in subset]
            points=fit_ids(teacher,xs)
            for i,anchors,field in zip(subset,points,self.paint(*teacher.paint(xs))):
                self.fg[i]=field
                self.a[i]=dict(todo[i],anchors=anchors)
        self.hist.update(replaced=dict(counter),motion=digest(ve.DIR/'actor.npz'))
        print('Fitted character controls',counter,flush=True)
    def credits(self):
        licenses=[(vs.SRC/'notices'/fn).read_text(encoding='utf-8-sig') for fn in ['Fluent-LICENSE.txt','WordNet-LICENSE.txt']]
        self.c['credits']=[[0,'Neuron.ttf research by Max Bridgland. Includes derivatives of Microsoft Fluent UI Emoji, copyright Microsoft Corporation. WordNet 3.0, Princeton University.'],[13,'\n\n'.join(licenses)]]
    @torch.no_grad()
    def nouns(self):
        rows,net=vs.load()
        assert get(vs.MODEL/'noun.json')['labels']==digest(vs.MODEL/'lexicon.json')
        prob=vs.estimate(net,len(rows),DEVICE)
        # Fit the common shallow field to the 24x16 neural noun code.
        labels=[]
        for q in prob.split(24):
            v=q.to(DEVICE).repeat_interleave(2,1).repeat_interleave(2,2)
            labels.extend(self.paint(safe(v[...,:16]),1-v[...,16:]))
        assert len(labels)==len(rows)
        start=len(self.a)
        for place,(act,_,_) in DEFAULTS.items():self.expand('show '+place,act)
        for row,field in zip(rows,labels):
            typ=row['placement']
            _,s,l=DEFAULTS[typ]
            forms=['a '+x for x in row['spellings']]
            if row['name']=='red-apple' and 'a red apple' not in forms:forms.append('a red apple')
            item=dict(actor=row['name'],color='base',action='show '+typ,forms=forms,phrase=forms[0],noun=row['id'])
            self.add(item,self.acts([len(self.a)]),self.place(s,l))
            self.a.append(dict(actor=row['name'],kind='concept',design=row['name'],noun=row['id']))
            self.fg.append(field)
        self.credits()
        self.hist.update(nouns=len(rows),concept=digest(vs.MODEL/'noun.npz'),firstNoun=start,uniqueGrids=len({a.tobytes() for a in labels}))
        print('Noun conditions',len(rows),self.hist['uniqueGrids'],flush=True)
    def finish(self,examples=()):
        d=self.root;b=self.base;p=self.p
        d.mkdir(exist_ok=True);self.src.mkdir(exist_ok=True)
        assert len(self.a)==len(self.fg) and len(self.bg)==len(self.b)
        p.update(A=len(self.a),W=len(self.b))
        p['prompts']+=list(examples)
        parse=Parse(self.g)
        for prompt in p['prompts']:parse(prompt)
        self.plan.update(grammar=self.g,people=self.a,worlds=self.b)
        for key in ['decoder.u8','fusion.u16','route.u16','factors.npz','weights.npz','training.npz','fit.json','sampler.json','export-check.json','transition.u16','independent.u16']:
            shutil.copyfile(b/key,d/key)
        self.c['edition']='Neuron Field'
        np.array(self.fg,dtype='<u2').tofile(d/'actors.u16')
        np.array(self.bg,dtype='<u2').tofile(d/'worlds.u16')
        put(d/'prior.json',p);put(d/'codec.json',self.c)
        meta=get(b/'field-change.json');meta.update(actors=p['A'],worlds=p['W'])
        put(d/'field-change.json',meta);put(self.src/'plan.json',self.plan)
        self.hist.update(actors=p['A'],worlds=p['W'],forms=len(parse.head),places=len(parse.world),plan=digest(self.src/'plan.json'))
        put(d/'extension.json',self.hist)
        print(self.name,p['A'],p['W'],len(parse.head),'head forms',len(parse.world),'setting forms',flush=True)
def run(name):
    hub=Hub(name)
    hub.posters()
    hub.nouns()
    hub.finish(['a red panda in the mountains at sunset','a whale by the ocean at sunset','a tiger by the canal at dawn',
                'a penguin through the mountains','a cow by the sea cliffs','a house under cherry blossoms at night','a dragon in the city'])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('name',default='varreach',nargs='?')
    run(**vars(p.parse_args()))
