"""Diagnostic reference and compiler input for the best-effort OpenType reader.
The same raw sentence, never the resulting concept IDs, goes into the TTF.
"""
from detail import *
from collections import defaultdict
import re
WORDS=ROOT.parent/'varwords/out'
def normal(s):return ' '.join(re.findall('[a-z]+',s.lower()))
def readphrase(text,index,maximum):
    s=text.split()
    i=0
    while i<len(s):
        for n in range(min(maximum,len(s)-i),0,-1):
            key=' '.join(s[i:i+n])
            if key in index:
                yield key,index[key]
                i+=n;break
        else:
            yield s[i],None
            i+=1
class Reader:
    def __init__(self,g):
        self.g=g
        self.d=d=g['loose'];self.lex=d['lex']; self.max=max(len(k.split()) for k in self.lex)
        self.merge={(a,b,c):h for a,b,c,h in d['combine']}
        self.act=[g['actions'].index(h['action']) for h in g['subjects']]
    def tokens(self,text):
        terms=list(readphrase(text,self.lex,self.max))
        if not self.d.get('binding',{}).get('adjacent'):return terms
        first=self.d['first'];n=first+self.d['count']
        def noun(v):return v and first<=v[0]<n
        after=None
        out=[]
        for word,v in reversed(terms):
            if not v:out.append((word,v));continue
            if len(v)>6 and v[6]>=0:
                v=v[:5] if noun(after) else [v[6],-1,-1,-1,-1]
            linked=noun(v) and noun(after)
            if linked:out.append(('',[-1,-1,-1,-1,-1,0]))
            out.append((word,v))
            after=None if linked else v
        return out[::-1]
    def pool(self,text):
        terms=[v for _,v in self.tokens(text) if v]
        if not terms:raise ValueError('No visual concept '+text)
        out=[next((v[k] for v in terms if v[k]>=0),-1) for k in range(5)]
        if 'binding' in self.d:
            # Attribute scope ends at a transitive verb. Keep the hue
            # of the direct object independent of the subject's.
            out[2],_=self.scope(terms)
        return out
    def scope(self,terms):
        bound=len(self.d['relations']);a=b=-1;tail=False
        for v in terms:
            if len(v)>5 and v[5]==bound:
                tail=True
                continue
            if v[2]<0:continue
            if not tail and a<0:a=v[2]
            if tail and b<0:b=v[2]
        return a,b
    def count(self,text):
        return next((v[7] for _,v in self.tokens(text) if v and len(v)>7 and v[7]>=2),1)
    def attachment(self,text):
        d=self.d
        if 'motion' not in d:return None
        first=d['first'];n=d['count'];h,verb,_,_,_=self.pool(text)
        if not first<=h<first+n:return None
        relation=-1;other=-1
        for _,v in self.tokens(text):
            if not v:continue
            if len(v)>5 and v[5]>=0:
                if relation<0:relation=v[5]
                continue
            if relation>=0 and v[0]>=0:
                if first<=v[0]<first+n:
                    other=v[0]
                    break
                # Follow the native capture rule. Once the first noun
                # after a preposition is ineligible it cannot leak through.
                relation=-2
        spec=d.get('binding',{})
        if relation<0 and verb<0 and 'amounts' in spec and self.count(text)==2:
            return h-first,h-first,d['relations'][0]['index']
        if other<0 and relation==len(d['relations']) and 'implicit' in spec and verb>=0:
            assumed=spec['implicit'][verb]
            if assumed>=0:other=first+assumed
        if other>=0:
            if relation<len(d['relations']):return h-first,other-first,d['relations'][relation]['index']
            spec=d['binding']
            if verb>=0 and other-first not in spec['keep'][verb]:
                head=spec['poses'][spec['group'][h-first]][verb]
                if head>=0:return h-first,other-first,head
        if verb>=0:
            if verb==spec.get('ride') and relation==len(d['relations']):verb=spec['vehicles'].get(str(other-first),verb)
            t=d['bodyTable'][d['groups'][h-first]][verb] if 'bodyTable' in d else d['motion'][verb]
            if t>=0:return h-first,h-first,t
        return None
    def overlay(self,a,info,actor):
        import base64
        b=self.g['stencil'];m=b['masks'][str(int(actor))]
        decode=lambda s:np.frombuffer(base64.b64decode(s),dtype='<u2')
        scale=b.get('scale',1)
        src=decode(m).reshape(32*scale,48*scale)
        if not hasattr(self,'poses'):
            self.objects=decode(b['object']).reshape(-1,384*scale**2)
            self.poses=decode(b['portraits']).reshape(-1,360*scale**2)
            self.styles=decode(b['alternates']).reshape(-1,2,360*scale**2)
        u,v,_=info
        extra=self.styles[b['custom'].index(u)] if u in b['custom'] else [self.poses[u]]*2
        allfaces=np.concatenate([self.poses[u],*extra])
        night=decode(b['night'][str(u)]) if str(u) in b.get('night',{}) else allfaces
        cells=np.concatenate((np.array([b['clear']],'<u2'),self.objects[v],self.objects[u],allfaces,night))[src]
        return np.where(cells==b['clear'],a,cells)
    def prop(self,a,actor,other,hue,count=1,face=None):
        import base64
        b=self.g['stencil'];d=b['handling']
        decode=lambda s:np.frombuffer(base64.b64decode(s),dtype='<u2')
        if not hasattr(self,'tools'):
            self.tools=decode(d['tools']).reshape(-1,576)
            self.variants=decode(d['variants']).reshape(-1,2,576)
        idx=decode(d['masks'][str(actor)]).reshape(a.shape)
        ride=d.get('riding')
        if ride and str(actor) in ride['layouts']:
            if not hasattr(self,'steeds'):self.steeds=decode(ride['fields']).reshape(-1,3,3456)
            variant=ride['layouts'][str(actor)]
            if other in ride['ids']:
                mount=self.steeds[ride['ids'].index(other),variant]
            else:
                mounted=np.full((48,72),b['clear'],'<u2')
                mounted[14:46,12:60]=self.objects[other].reshape(32,48)
                mount=mounted.ravel()
            field=np.concatenate((np.array([b['clear']],'<u2'),mount))[np.where(idx>0,idx.astype(int)-1728,0)]
            if hue>=0:field=decode(self.g['dyes'][hue])[field]
            return np.where((field==b['clear'])|face,a,field)
        glyph=self.tools[other]
        variant=self.variants[d['custom'].index(other)] if other in d['custom'] else [glyph,glyph]
        if count>1 and 'mini' in d:
            if not hasattr(self,'minis'):self.minis=decode(d['mini']).reshape(-1,12,12)
            patch=np.full((24,24),b['clear'],'<u2')
            for x,y in {2:[(0,8),(12,8)],3:[(6,0),(0,12),(12,12)],4:[(0,0),(12,0),(0,12),(12,12)]}[count]:
                patch[y:y+12,x:x+12]=self.minis[other]
            glyph=patch.ravel();variant=[glyph]*2
        field=np.concatenate((np.array([b['clear']],'<u2'),glyph,*variant))[idx]
        if hue>=0:field=decode(self.g['dyes'][hue])[field]
        return np.where(field==b['clear'],a,field)
    def recolor(self,text,a,actor=None):
        if 'stencil' in self.g:
            overlay=self.attachment(text)
            if overlay:a=self.overlay(a,overlay,actor)
        h,b,c,_,_=self.pool(text)
        if c>=0 and ((h,b,c) not in self.merge or self.attachment(text)):
            import base64
            m=np.frombuffer(base64.b64decode(self.g['dyes'][c]),dtype='<u2')
            a=m[a]
        if 'binding' in self.d and str(actor) in self.g['stencil']['handling']['masks'] and overlay:
            _,hue=self.scope([v for k,v in self.tokens(text) if v])
            face=None
            if str(actor) in self.g['stencil']['handling'].get('riding',{}).get('layouts',{}):
                clean=self.g['stencil']['clear']
                face=self.overlay(np.full_like(a,clean),overlay,actor)!=clean
            a=self.prop(a,actor,overlay[1],hue,self.count(text),face)
        return a
    def __call__(self,text):
        h,b,c,l,w=self.pool(text)
        if max(h,b,c,l,w)<0:raise ValueError('No visual concept '+text)
        extra=self.attachment(text)
        h=extra[2] if extra else self.merge.get((h,b,c),h)
        if h<0:h=self.d['empty']
        if w<0:w=self.g['defaults'][self.g['subjects'][h]['phrase']]
        if l>=0:w=self.d['relamp'][l][w]
        return h,self.act[h]*len(self.g['settings'])+w
ACTS={
'driving':'driving|steering|chauffeuring|drives|drove|drive|dirving|drivin|drving|motorist|behind the wheel|piloting a car|in a car|driving a truck',
'riding':'riding|rides|racing|biking|ride|biker|on a motorcycle|on a motorbike|astride a motorcycle|on a bike|cycling|cruising on|riding a bicycle',
'fishing':'fishing|fishes|angling|angler|casting a line|catching fish|catching a fish|holding a fishing rod|fly fishing|fishing rod',
'playing keys':'playing piano|plays piano|playing keys|playing a keyboard|on the piano|pianist|playing the piano|playing a piano|plays the piano|plays a piano|playing keyboard|performing on a piano|playing synth',
'playing guitar':'playing guitar|plays guitar|playing the guitar|playing a guitar|guitarist|strumming|plucking|strums|rocking out|plays a guitar|plays the guitar',
'flying':'flying|flies|floats|soaring|winged|flapping|airborne|in flight|gliding|hovering|taking flight|flying high|in the air|fly over',
'reading':'reading|reads|read|studying|leafing through|flipping through|looking at a book|with a book|holding a book',
'eating':'eating|eats|slurping|slurps|munches|munching|chowing down|enjoying noodles|having ramen|enjoying ramen|devouring|chopsticks|using chopsticks|eat|dining',
'holding':'holding|holds|grasping|carrying|lifting|conjuring|casting a spell|summoning|clutching|cradling|wielding|presenting|with a crystal',
'pouring':'pouring|pours|pour|brewing|making coffee|serving|serves|brews|pouring a drink|making tea|pouring coffee',
'painting':'painting|drawing|sketching|painting a picture|painting a landscape|paints|artist at an easel|at an easel|sketches|watercolor painting',
'painting wizard':'painting a wizard|paints a wizard|painting a portrait of a wizard|drawing a wizard|sketching a wizard|painting a mage|paints a mage'}
PLACE={
'mountains':'mountains|mountain|mountain range|alps|peaks|highlands|mountainside|canyon|ridge|rockies|hills|hillside|mountaintop|on a mountain|over the mountains',
'city':'city|cityscape|urban|metropolis|skyline|skyscrapers|downtown|street|town|buildings|new york|london|paris|neon city|city lights',
'sea cliffs':'cliffs|sea cliffs|seaside|ocean|seashore|seascape|sea|shore|coast|shoreline|lighthouse|waves',
'pine lake':'lake|lake shore|pine trees|lakeside|pine forest|pine lake|river|lakeshore|pond in the forest',
'harbor':'harbor|harbour|dock|docks|pier|port|wharf|marina|quiet harbor',
'cherry grove':'cherry blossom tree|cherry blossoms|cherry blossom|cherry trees|sakura|cherries in bloom|garden|cherry grove|spring blossoms|pink trees|beneath a tree|under a tree',
'cherry pond':'cherry pond|pond|garden pond|lotus pond|cherry blossoms reflected in the water',
'canal':'canal|city canal|venice|canal street|waterway|canals|canalside',
'deep space':'deep space|space|in space|space scene|cosmos|outer space|milky way|starry sky|in the stars|galaxy|nebula|interstellar|universe|among the stars',
'tokyo':'tokyo|shibuya|japan at night|tokio|tokyo skyline|neon streets|shinjuku|tokyo bay|tokyo city',
'underwater reef':'underwater|reef|under the ocean|under the sea|under water|beneath the sea|beneath the waves|coral reef|under the waves|ocean floor|submerged|aquarium|undersea|underwater coral reef',
'floating citadel':'floating castle|castle|floating medieval castle|citadel|castle in the sky|medieval castle|fortress|sky castle|kingdom|floating island|floating islands',
'autumn village':'autumn village|village|countryside|autumn|japanese village|fall colors|maple village|japan|rural|autumn leaves|village in autumn',
'pine mountain lake':'pine mountain lake|mountain lake|alpine lake|glacial lake|a mountain lake at sunrise',
'rainy harbor':'rainy harbor|rainy harbour|rainy|rainstorm|rain|raining|stormy|monsoon|wet dock|storm',
'snowy mountains':'snow|snowy|in the snow|winter|snowflakes|snowing|snowy mountains|snowstorm|icy|ski slope|north pole|arctic|blizzard|snow covered',
'forest':'forest|woods|woodland|trees|jungle|rainforest|woodlands|forest clearing|grove|under a tree',
'meadow':'flowers|meadow|pasture|prairie|grass|grassland|park|flower field|wildflowers|field|farm',
'desert':'desert|dunes|sand dunes|sahara|arizona|cacti|oasis|badlands|sandy',
'beach':'beach|sandy beach|tropical island|palm trees|island|by the surf|tropical beach|on the sand|hawaii',
'workshop':'workshop|bedroom|indoors|inside|studio|room|interior|home|office|library|cafe|cozy|kitchen'}
COLS={'red':'red|scarlet|crimson|vermilion','golden':'gold|golden|orange|yellow|amber','blue':'blue|azure|teal|turquoise|cyan|sapphire|aqua','purple':'purple|violet|lilac|lavender|indigo','silver':'silver|grey|gray|white|metallic','green':'green|emerald|lime green|jade','rose':'rose colored|pink|magenta|rosy','bronze':'bronze|copper|brown'}
LIGHT={'sunset':'sunset|sunsets|dusk|twilight|golden hour|sun going down|evening|at dusk|at sunset','daylight':'daylight|noon|at noon|day|sunny|daytime|midday|afternoon|bright daylight','moonlight':'night|at night|midnight|moonlight|moonlit|starlit|in the dark|under the stars|starry night|nighttime','dawn':'morning|sunrise|at sunrise|dawn|at dawn|sunup|daybreak'}
def build(g,extended=False):
    heads=g['subjects'];worlds=g['settings']
    lex={};types={};nodes={}
    def add(words,v,key,override=False):
        for line in words.split('|'):
            assert re.fullmatch('[a-z ]+',line) and normal(line)==line,line
            if override or line not in lex:lex[line]=v;types[line]=key
    nouns={s['noun']:i for i,s in enumerate(heads) if 'noun' in s}
    byname={s['phrase'][2:]:i for i,s in enumerate(heads) if 'noun' in s}
    byname.update({s['actor'].replace('-',' '):i for i,s in enumerate(heads) if 'noun' in s})
    actions=[x for x in ACTS if x in g['actions']];colors=list(COLS);lights=list(LIGHT)
    near={}
    for k,s in enumerate(worlds):
        if s['view']=='profile':near.setdefault(s['setting'],k)
    def one(who=-1,act=-1,tone=-1,light=-1,place=-1):return [who,act,tone,light,place]
    skip=set('in to a an the of with through me on and beside over under by from my like near picture photo scene do make draw you it at for just show as very big small want nice beautiful please there this actually around about give he she it i his her that is from has plain drawing'.split())
    primary=get(WORDS/'strict.json')
    optional=get(WORDS/'aliases.json') if extended else primary
    for s,i in sorted(optional.items()):
        if s not in skip and i in nouns:add(s,one(nouns[i]),'alias' if s in primary else 'approx')
    for x,j in near.items():
        if x in PLACE:add(PLACE[x],one(place=j),'setting',True)
    for x,j in {'robot':'android|droid|bot|robotic|robots|mechanical robot|robo|robit','rabbit':'bunny|bunnies|bunny rabbit|hare','owl':'owlet','cat':'kitten|kitty|kitty cat|kittens|feline','dog':'puppy|pup|doggy|doggo','red panda':'redpanda|lesser panda','wizard':'sorcerer|sorceress|mage|magician|warlock','toad':'froggy|toads|little frog|amphibian','fox':'vixen|foxy|foxes','spaceship':'spacecraft|starship|space ship|flying saucer|ufo','blue bird':'bluebird','whale':'whales|humpback whale','cow':'cattle|heifer|cows|calf','full moon':'moon','coffee':'espresso|cappuccino','steaming bowl':'ramen|noodles|noodle soup'}.items():
        if x in byname:add(j,one(byname[x]),'alias',True)
    for i,x in enumerate(lights):add(LIGHT[x],one(light=i),'light',True)
    for i,x in enumerate(colors):add(COLS[x],one(tone=i),'color',True)
    for i,x in enumerate(actions):add(ACTS[x],one(act=i),'action',True)
    for i,s in enumerate(worlds):
        for key in s['forms']:add(key,one(place=i),'setting',True)
    empty=next(i for i,s in enumerate(heads) if s['actor']=='scene')
    for i,s in enumerate(heads):
        if s['actor']=='scene':continue
        for key in s['forms']:
            bare=key[2:]
            add(bare,one(i),'noun' if 'noun' in s else 'phrase',True)
    # In an alias such as yellow submarine a lexical match alone loses
    # the explicit color. Preserve canonical animal names such as red panda.
    for term,v in list(lex.items()):
        if types[term]!='alias' or ' ' not in term or v[0]<0:continue
        col,tail=term.split(' ',1)
        if col in lex and lex[col][2]>=0 and lex.get(tail,[None])[0]==v[0]:
            v[2]=lex[col][2]
    # Implicit settings still permit a recognized scene when no noun survives.
    rename={'frog':'toad','person mage':'wizard'}
    byact=defaultdict(dict);comb=[]
    for i,r in enumerate(heads):
        if r['action'] in actions and r['actor']!='scene':
            byact[(r['actor'],r['action'])][r['color']]=i
    for i,s in enumerate(heads):
        if 'noun' not in s:continue
        actor=s['phrase'][2:];actor=rename.get(actor,actor)
        for a,act in enumerate(actions):
            allowed=byact.get((actor,act))
            if not allowed:continue
            default=allowed.get({'robot':'silver','toad':'blue','cat':'blue','rabbit':'blue','fox':'red','owl':'blue','wizard':'purple','red panda':'red'}.get(actor),next(iter(allowed.values())))
            for c in range(-1,len(colors)):
                k=allowed.get(colors[c],default) if c>=0 else default
                comb.append([i,a,c,k])
    for a,act in enumerate(actions):
        k=next((i for i,r in enumerate(heads) if r['actor']=='scene' and r['action']==act),empty)
        for c in range(-1,len(colors)):comb.append([-1,a,c,k])
    relamp=[]
    for l in lights:
        relamp.append([next((k for k,s in enumerate(worlds) if s['setting']==r['setting'] and s['view']==r['view'] and s['light']==l),i) for i,r in enumerate(worlds)])
    d=dict(lex=lex,tags=types,combine=comb,empty=empty,actions=actions,colors=colors,lights=lights,relamp=relamp,mode='extended' if extended else 'strict')
    g['loose']=d
    print('Lexicon',len(lex),'units',len(set(' '.join(lex).split())),'words',len(comb),'action/color bindings',flush=True)
    return Reader(g)
def test(name='varloose',base='varreach'):
    from varhub import Hub
    hub=Hub(name,OUT/base)
    f=build(hub.g)
    hub.finish(['i want a tiny silver robot fishing by the canal at dawn','an absolutely adorable cat playing the piano in the city at night','a cheerful elephant beside the ocean'])
if __name__=='__main__':test()
