"""Route semantic body form independently of appearance, pose and background."""
from varprism import *
import varplume
import varbirds
from collections import OrderedDict
PLUMES=get(ROOT.parent/'varplume/plan.json')['profiles']
PROFILE={
    'bear brown':'bear|wombat|capybara|hamster|guinea pig|sloth|grizzly|sun bear|warthog|pig|otter|marmot|quokka|beaver|monkey|orangutan',
    'bear white':'polar bear|panda|panda cub|ewe|goat|cow',
    'bear silver':'koala|chinchilla|elephant|rhinoceros|mouse|hippopotamus|rat|seal',
    'bear green':'toad|frog|turtle|sea turtle|dinosaur|lizard|dragon|crocodile',
    'bear pink':'axolotl|piglet',
    'bear black':'chimpanzee|gorilla|badger',
    'raccoon black':'raccoon|lemur|raccoon dog|skunk',
    'raccoon red':'red panda',
    'fox red':'fox|squirrel|flying squirrel',
    'fox golden':'fennec fox|meerkat',
    'fox white':'arctic fox',
    'cat golden':'cat|calico cat|lion|lioness|tiger|leopard|jaguar|cheetah|cougar|lynx|caracal|tabby cat',
    'cat black':'panther|tuxedo cat|black cat',
    'cat silver':'snow leopard|siamese cat|persian cat|sphynx cat|maine coon|scottish fold',
    'hare white':'rabbit',
    'dog golden':'dog|corgi|pug|golden retriever|shiba inu|french bulldog|hyena|giraffe|labrador|coyote|pomeranian|chihuahua|bulldog|boxer dog|spaniel|jackal',
    'dog silver':'husky|wolf|schnauzer|poodle',
    'dog white':'dalmatian|samoyed|zebra|unicorn',
    'dog black':'border collie|german shepherd|bernese mountain dog|rottweiler|pitbull|doberman|service dog',
    'dog brown':'horse|deer|elk|moose|sheep|ox|dachshund|beagle|bison|camel|reindeer'}
BIRDTYPES={
    'waterfowl white':'swan|crane bird|heron|goose','waterfowl brown':'mallard|duckling',
    'raptor brown':'vulture|falcon','owl white':'barn owl|snowy owl',
    'songbird golden':'rooster|chicken|baby chick|canary|cockatiel|kiwi bird|ostrich',
    'songbird blue':'bird|blue jay|bluebird|peacock|macaw|budgie|hummingbird|pigeon',
    'songbird brown':'turkey|dodo|woodpecker|robin|swallow|sparrow|finch|chickadee',
    'songbird black':'magpie|black bird|crow','songbird white':'dove|cockatoo'}
ORDER=[0,3,1,2,5,4,0,2,4,5]
def profile(h,feathers=True,mammals=True,extra=None):
    x=[('stock','-',())]*SIZE
    names={h.head[i+FIRST]['phrase'][2:]:i for i in range(SIZE)}
    for mode,bank,enabled in [('mammals',PROFILE,mammals),('feathers',BIRDTYPES,feathers)]:
        if not enabled:continue
        for k,words in bank.items():
            design,color=k.split()
            for name in words.split('|'):
                if name in names:x[names[name]]=(mode,design,(color,)*3)
    if feathers:
        for name,(design,*tints) in PLUMES.items():
            x[varbirds.FACE_IDS[name]]=('feathers',design,tuple(tints[:3]))
    if extra:
        for i,form in extra.items():x[i]=form
    return x
def pose(h,b,net,name,key,forms,cache):
    mode,design,tones=forms
    acts=dict(cycling='meadow',riding='mountains',driving='city')
    actors=[];controls=[]
    if mode=='stock':return b['templates'][name]
    v=net.d['vocab']
    slots=6
    for k in range(slots):
        r=dict(action=name,gesture=ORDER[k],design=design,color=tones[k%len(tones)])
        code=(mode,r['action'],r['gesture'],r['design'],r['color'],k%3)
        if code not in cache:
            controls.append((r,code,k))
            cache[code]=len(h.a)+len(controls)-1
        actors.append(cache[code])
    if controls:
        rows=[r for r,_,_ in controls]
        xy=net.faces(rows)
        back,front=net.predict(rows).unbind(1)
        for j,(x,y) in enumerate(xy):
            for layer in (back,front):
                layer[j]=torch.roll(layer[j],(-2*(y%2),-2*(x%2)),(0,1))
        whole=back*front[...,16:];whole[...,:16]+=front[...,:16]
        body=h.paint(safe(whole[...,:16]),1-whole[...,16:])
        allowed=(front[...,16].reshape(-1,32,4,48,4).mean((2,4))>.91).cpu().numpy()
        for j,((x,y),field,(r,code,k)) in enumerate(zip(xy,body,controls)):
            mask=np.zeros_like(field,dtype='i4')
            extras=3 if mode=='mammals' and name=='sleeping' and b.get('night') else 0
            stamp(mask,x//2-10,y//2-9,20,18,FIELD*2+HEAD*(extras+k%3),allowed[j])
            assert cache[code]==len(h.a)
            b['masks'][str(len(h.a))]=pack(mask)
            h.a.append(dict(r,kind=mode,actor='scene',view='profile',slot=k,anchors=dict(face=[x//2*2,y//2*2])))
            h.fg.append(field)
    place=acts.get(name,(MOTION.get(name) or ('city',))[0])
    return template(h,name,actors,h.place(place,'daylight'),['a study '+key+' '+name])
def profiles(h,b,mammals,extra=None):
    ids=profile(h,mammals=mammals,extra=extra);forms=list(dict.fromkeys(ids))
    groups=[];labels=[];cache={};override={};table=[]
    nets={k:Teacher(k) for k in (['feathers','mammals'] if mammals else ['feathers'])}
    allnames=list(MOTION)+['riding','driving']
    for j,traits in enumerate(forms):
        mode,design,tones=traits
        key=''.join(chr(97+q) for q in divmod(j,26))
        t={n:pose(h,b,nets.get(mode),n,key,traits,cache) for n in allnames}
        table.append(t)
        if j%8==0:print('Pose groups',j,'/',len(forms),'unique controls',len(cache),flush=True)
    text(h,b)
    d=h.g['loose']
    combined={(i,d['actions'][v]) for i,v,c,_ in d['combine'] if i>=0 and c==-1}
    # Preserve the strongly supervised historical specialists where possible.
    data=[]
    for i,z in enumerate(ids):
        row=table[forms.index(z)]
        data.append(tuple(row.get(act,-1) if (i+FIRST,act) not in combined else -1 for act in d['actions']))
    banks=list(dict.fromkeys(data))
    d.update(bodyTable=[list(u) for u in banks],groups=[banks.index(u) for u in data])
    b['profiles']=[list(z) for z in ids]
    h.hist.update(speciesTeachers={k:t.d['checkpoint'] for k,t in nets.items()},bodies=len(forms),positions=len(cache),routes=len(banks))
    print('Profiles',len(forms),'with',len(cache),'unique poses,',len(banks),'routing groups',flush=True)
@torch.no_grad()
def motors(h,b):
    teach=Teacher('motors')
    for name in ('driving','riding'):
        rows=[dict(action=name,gesture=ORDER[k],design=teach.d['vocab']['design'][k%3],color=teach.d['vocab']['color'][k%6]) for k in range(6)]
        back,front=teach.predict(rows).unbind(1)
        xy=teach.faces(rows)
        for j,(x,y) in enumerate(xy):
            for layer in (back,front):
                layer[j]=torch.roll(layer[j],(-2*(y%2),-2*(x%2)),(0,1))
        whole=back*front[...,16:];whole[...,:16]+=front[...,:16]
        bodies=h.paint(safe(whole[...,:16]),1-whole[...,16:])
        allowed=(front[...,16].reshape(-1,32,4,48,4).mean((2,4))>.91).cpu().numpy()
        slots=[]
        for j,((x,y),field,r) in enumerate(zip(xy,bodies,rows)):
            mask=np.zeros_like(field,dtype='i4')
            stamp(mask,x//2-10,y//2-9,20,18,FIELD*2+HEAD*(j%3),allowed[j])
            b['masks'][str(len(h.a))]=pack(mask);slots.append(len(h.a))
            h.a.append(dict(r,kind='motors',actor='scene',view='profile',slot=j,anchors=dict(face=[x//2*2,y//2*2])))
            h.fg.append(field)
        b['templates'][name]=template(h,name,slots,h.place('city','daylight'),['a traveler '+name])
def combine(name='varplumes',mammals=False,more=None,extra=None,night=None,engine=Prism):
    hub=engine(name)
    locations(hub,True)
    b=identity(hub,birds(),more)
    if night:
        c=fields(hub,torch.stack([f for k in night for f in night[k]]))
        b['night']={str(k):pack(c[i*3:i*3+3]) for i,k in enumerate(night)}
    pairs(hub,b);motion(hub,b);motors(hub,b)
    profiles(hub,b,mammals,extra)
    hub.hist.update(identities=b['count'],portraits=len(b['custom']),layouts=len(b['relations']),motions=len(b['templates']))
    hub.finish(['a pelican riding a bicycle in a rainbow valley','an owl driving a car in the city','a penguin riding a motorcycle through tokyo','a cow jumping over the moon',
                'a rabbit running through a forest','a fox snowboarding','a raccoon surfing','a spaceship approaching a planet'])
if __name__=='__main__':combine()
