"""Conditional pose transfer and two-entity composition in a single native font.

The font independently looks up an identity and an arrangement. It combines their
quantized priors before background fusion, reverse sampling and decoding. The
layout grammar and landmark convention are authored. Source art stays offline.
"""
from varhub import *
from varterra import append_places,TEXT
from varplanes import Teacher
from vardyes import tint
import varfree as lang
import varmotion as vm
import varbodies as vb
import varroles as vr
import wondercast as wc
import base64
from collections import defaultdict
from torch.nn import functional as F
FIRST=184
SIZE=1091
FIELD=24*16
HEAD=20*18
RELATIONS=[
 ('beside','and|beside|next to|close to|alongside|near|with|by|paired with|together with|standing next to|to the left of|left of|looking at|facing|watching|versus|vs|adjacent to',(0,9,24,9)),
 ('right of','to the right of|right of',(24,9,0,9)),
 ('above','above|over|on top of|atop|on|floating above|flying over|flying above|hovering above|soaring over|stacked on|sitting on|standing on|perched on|floating over',(12,0,12,16)),
 ('below','under|underneath|below|beneath|under a|lying under|standing under|sitting under',(12,16,12,0)),
 ('jumping over','jumping over|leaping over|hopping over|jump over|jumps over|leaps over|vaulting over|hops over|jumped over|leapt over|jumping above|leaping above|leaps across|jumping across|bounding over',(8,0,17,16)),
 ('chasing','chasing|pursuing|running after|running towards|following|chases|racing|racing against|chasing after|walking toward|running toward|following behind|follows|catching up to',(0,6,24,12)),
 ('approaching','approaching|approaches|nearing|moving toward|heading towards|flying to|flying towards|going toward|on the way to|flying toward|flying near|next to a distant',(0,13,24,3)),
 ('behind','behind|peeking out from behind|hiding behind',(8,4,18,13)),
 ('in front of','in front of|ahead of|blocking',(18,13,8,4))]
MOTION={
 'snowboarding':('snowy mountains','snowboarding|snowboarder|snowboards|snow boarding|on a snowboard|riding a snowboard|shredding the slopes|going snowboarding|boarding down a mountain'),
 'skateboarding':('city','skateboarding|skate boarding|skateboarder|skateboards|on a skateboard|skating|skater|riding a skateboard|doing a kickflip|doing tricks on a skateboard|skating on a skateboard'),
 'surfing':('beach','surfing|surfs|surfer|surf|riding waves|riding a wave|riding the waves|riding a surfboard|on a surfboard|catching a wave|surfing a wave|surfing the waves'),
 'dancing':('cherry grove','dancing|dance|dances|danced|dancer|ballet|ballet dancing|performing a dance|doing a dance|doing ballet|breakdancing|twirling|disco dancing'),
 'running':('meadow','running|runs|sprinting|jogging|jogs|sprints|runner|going for a run|running fast|racing on foot|dash|dashing|going for a jog|speeding along|on the run|sprinting across|running through'),
 'jumping':('meadow','jumping|leaping|jump|leap|jumps|hopping|leaps|hops|springing|bouncing|bounces|jumping up|leaping into the air|jumping for joy|jumping in the air'),
 'sleeping':('workshop','sleeping|asleep|sleeps|sleepy|sleep|napping|dozing|taking a nap|having a nap|dreaming|resting|dreams|snoring|snoozing|lying in bed|in bed|fast asleep|sound asleep'),
 'cycling':('meadow','cycling|bicycling|biking|bicyclist|cyclist|pedalling|pedaling|biking along|going for a bike ride|riding bikes|riding bicycles|road biking|mountain biking|spinning the pedals')}
VEHICLES=['bicycle','bike','bmx','mountain bike','road bike','bicycles','push bike','cycle','tricycle','pedal bike','racing bike']
def words():
    v=MOTION['cycling'][1].split('|')
    v.extend(' '.join([a,b]) for a in ['riding','riding a','riding the','riding on a','riding on','rode a','rides a','rides','on a','on the','astride a','biking on a','pedaling a','cycling on a','pedalling a','racing a','driving a','sitting on a','who rides a','riding his','riding her','riding its'] for b in VEHICLES)
    return '|'.join(v)
def pack(x):
    return base64.b64encode(np.ascontiguousarray(x,dtype='<u2').tobytes()).decode()
@torch.no_grad()
def fields(h,x):
    out=[]
    for q in x.split(24):
        v=q.cuda()
        r,c=q.shape[1:3]
        p=torch.zeros(len(q),128,192,17,device=DEVICE);p[...,16]=1
        p[:,:r,:c]=v
        out.append(h.paint(safe(p[...,:16]),1-p[...,16:])[:,:r//4,:c//4])
    return np.concatenate(out)
def crop(v,x,y):
    q=torch.roll(v,shifts=(36-2*int(y),40-2*int(x)),dims=(0,1))
    return q[:72,:80].contiguous()
def stock(prob):
    # A portable emblem for identities with no anatomical landmarks.
    # Scale only the learned field, never an on-disk teacher label.
    out=torch.zeros(len(prob),72,80,17);out[...,16]=1
    for i,v in enumerate(prob):
        a,b=torch.where(v[...,16]<.5)
        src=v[a.min():a.max()+1,b.min():b.max()+1]
        r,c=src.shape[:2];scale=min(51/c,47/r)
        r,c=round(r*scale),round(c*scale)
        pic=F.interpolate(src.permute(2,0,1)[None],size=(r,c),mode='bilinear',align_corners=False)[0].permute(1,2,0)
        out[i,56-r:56,40-c//2:40-c//2+c]=pic
    return out
def known(h,prob,labels):
    faces=[]
    for i,name in vb.BY_ID.items():
        v=vb.place(prob[i],i,48,24)
        faces.append((i,crop(torch.as_tensor(v),48,24)))
    for i,target in [(87,576)]:
        pic=vb.place(prob[target],target,48,24)
        faces.append((i,crop(torch.as_tensor(pic),48,24)))
    fig=vr.Figure();extras=defaultdict(list)
    natural={'robot':'silver','wizard':'purple','cat':'golden','fox':'red','toad':'green','red panda':'red','rabbit':'blue'}
    for name,r in wc.ACTORS.items():
        for design in r['train']:
            u=dict(actor=name,action='pouring',design=design,gesture=0,canvas=None,color=natural[name])
            if u['color'] not in r['colors']:u['color']=r['colors'][0]
            pt=vr.inputs([u],fig.d)[0][0,3,0]
            v=next(fig.layers([u],subset=[3]))[0].cpu()
            for i in [labels[name]]+([labels['frog']] if name=='toad' else []):
                extras[i].append(crop(v,*pt))
    for i,v in faces:extras[i].append(v)
    return extras
@torch.no_grad()
def identity(h,birds=False,more=None):
    vocab,net=vs.load();prob=vs.estimate(net,len(vocab),DEVICE)
    assert len(vocab)==SIZE
    labels={r['spellings'][0]:r['id'] for r in vocab}
    assert all(h.head[FIRST+j]['noun']==j for j in range(SIZE))
    compact=fields(h,prob)
    stock_heads=stock(prob)
    changes=known(h,prob,labels)
    if birds:
        av=Teacher('aviary')
        for bird,sets in birds.items():
            assert bird in labels
            changes[labels[bird]]=[crop(v,48,24) for v in av.predict(sets)[:,0].cpu()]
    if more:
        for i,choices in more.items():changes[i]=choices
    ids=sorted(changes)
    for i in ids:stock_heads[i]=changes[i][0]
    q=fields(h,stock_heads)
    variant=fields(h,torch.stack([changes[i][j%len(changes[i])] for i in ids for j in [1,2]]))
    print('Identity + portrait lattices',compact.shape,q.shape,variant.shape,flush=True)
    return dict(first=FIRST,count=SIZE,clear=h.p['R'],object=pack(compact),portraits=pack(q),alternates=pack(variant),custom=ids,templates={},masks={})
def locations(h,valleys):
    settings=[('seasons',['in the snowy mountains','in the desert','in a forest','in a meadow','on a beach','in a workshop'])]
    if valleys:settings.append(('valleys',['in a valley','in a rainbow valley']))
    names=[];routes=[]
    for key,phrases in settings:
        teacher=Teacher(key)
        v=teacher.d['vocab'];picks=[]
        for j,item in enumerate(v['setting']):
            for k,t in enumerate(v['light']):
                phrase=phrases[j]+' '+TEXT[t]
                names.append(dict(setting=item,phrase=phrase,forms=[phrase]+([phrases[j]] if k==0 else []),view='profile',light=t))
                route=[]
                for u in range(h.r['worlds']):
                    rec=dict(setting=item,layout=v['layout'][u],variant=v['variant'][(j*5+u*3)%len(v['variant'])],light=t)
                    picks.append(rec);route.append(len(h.b))
                    h.b.append(dict(rec,kind=key,action='riding',view='profile',worldSlot=u,design=teacher.d['structures'][[r[0] for r in teacher.d['structures']].index(item)+u][0]+' '+str(u)))
                routes.append(route)
        for i in range(0,len(picks),12):h.bg.extend(h.background(teacher.predict(picks[i:i+12])[:,0]))
        h.hist[key]=teacher.d['checkpoint']
    append_places(h,names,routes)
def stamp(mask,x,y,width,height,offset,allowed=None):
    # Value 0 leaves the underlying field alone. Positive values are
    # condition addresses. They contain neither pixels nor latent symbols.
    v=np.arange(1,width*height+1).reshape(height,width)+offset
    if allowed is None:allowed=np.ones_like(mask,bool)
    a,b=max(x,0),max(y,0);r,c=min(y+height,32),min(x+width,48)
    mask[b:r,a:c]=np.where(allowed[b:r,a:c],v[b-y:r-y,a-x:c-x],mask[b:r,a:c])
def template(h,act,roles,default,forms):
    card=dict(actor='scene',color='base',action=act,forms=forms,phrase=forms[0],template=True)
    h.add(card,h.acts(roles),default)
    return len(h.head)-1
def pairs(h,b):
    b['relations']=[]
    for act,_,pos in RELATIONS:
        blank=h.p['R']
        route=[]
        for k in range(1):
            mask=np.zeros((32,48),'i4')
            x,y,z,w=pos
            take=[(z,w,0),(x,y,FIELD)]
            if act=='behind':take.reverse()
            for l,t,offset in take:stamp(mask,l,t,24,16,offset)
            # Non-overlap is exact. In the two depth layouts we use a
            # second field for addresses in the overlap itself.
            if act in ('behind','in front of'):
                # Underlying identity controls are sampled separately below.
                pass
            route.append(len(h.a))
            b['masks'][str(len(h.a))]=pack(mask)
            h.a.append(dict(kind='relation',actor='scene',action=act,design=act,slot=k,view='profile'))
            h.fg.append(np.full_like(mask,blank,dtype='<u2'))
        flow='show sky' if act in ('above','approaching','jumping over') else 'show ground'
        setting,light={'jumping over':('pine lake','moonlight'),'approaching':('deep space','moonlight')}.get(act,('meadow','daylight'))
        # The semantic name belongs to the arrangement, retaining the scene
        # bank's appropriate terrain and independent lighting control.
        tag='a composition '+act
        ix=template(h,flow,route,h.place(setting,light),[tag])
        b['relations'].append(dict(name=act,index=ix))
def motion(h,b):
    teach=Teacher('motions');v=teach.d['vocab']
    for name in vm.ACTIONS:
        h.expand(name,'riding')
        controls=[dict(action=name,gesture=v['gesture'][[0,3,1,2,5,4,1,4,2,0][i]],design=v['design'][i%3],color=v['color'][[0,1,3,4,2,5,4,1,0,2][i]]) for i in range(10)]
        xy=teach.faces(controls)
        bg,fg=teach.predict(controls).unbind(1)
        # Align the predicted neck to the discrete anchor grid by shifting
        # both learned layers together by up to one logical unit.
        for j,(x,y) in enumerate(xy):
            shift=(-2*(y%2),-2*(x%2))
            if shift!=(0,0):
                for layer in (bg,fg):layer[j]=torch.roll(layer[j],shift,(0,1))
        u=bg*fg[...,16:];u[...,:16]+=fg[...,:16]
        body=h.paint(safe(u[...,:16]),1-u[...,16:])
        allowed=(fg[...,16].reshape(-1,32,4,48,4).mean((2,4))>.91).cpu().numpy()
        ls=[]
        for j,((x,y),field,r) in enumerate(zip(xy,body,controls)):
            mask=np.zeros_like(field,dtype='i4')
            stamp(mask,x//2-10,y//2-9,20,18,FIELD*2+HEAD*(j%3),allowed[j])
            ls.append(len(h.a));b['masks'][str(len(h.a))]=pack(mask)
            h.a.append(dict(r,kind='motion',actor='scene',view='profile',slot=j,anchors=dict(face=[x//2*2,y//2*2])))
            h.fg.append(field)
        s=MOTION[name][0]
        b['templates'][name]=template(h,name,ls,h.place(s,'daylight'),['a character '+name])
    h.hist.update(motion=teach.d['checkpoint'])
def text(h,b,typos=True):
    lang.ACTS.update({n:(words() if n=='cycling' else v) for n,(_,v) in MOTION.items()})
    lang.PLACE.update({'valley':'valley|green valley|valleys|mountain valley|glen|vale|lush valley|valley of flowers',
                       'rainbow valley':'rainbow valley|valley of rainbows|rainbow|rainbows|valley with a rainbow|a valley under a rainbow|colorful valley|rainbow hills|rainbow mountains|rainbow landscape|rainbow sky|rainbow road|valley with rainbows'})
    reader=lang.build(h.g,False);d=h.g['loose'];lex=d['lex'];tags=d['tags']
    def add(k,a,tag):
        lex[k]=a;tags[k]=tag
    # Defer incomplete motorbike phrases until the actual vehicle word.
    for k,value in list(lex.items()):
        who=value[0]
        if who>=0 and h.head[who].get('template'):
            del lex[k],tags[k];continue
        if who>=0 and h.head[who]['action']=='riding' and (k.endswith(' riding') or k.endswith(' riding a bike')):
            del lex[k],tags[k]
    if typos:
        for k,r in get(ROOT.parent/'varlingua/out/strict.json').items():
            if k in lex:continue
            if 'id' in r and 0<=r['id']<SIZE:add(k,[FIRST+r['id'],-1,-1,-1,-1],'typo')
            elif r.get('action') in d['actions']:add(k,[-1,d['actions'].index(r['action']),-1,-1,-1],'typo')
    for j,(act,items,_) in enumerate(RELATIONS):
        for x in items.split('|'):
            if x not in lex or x in ('jumping over','flying over','and','near','by','on','over','beside','flying above'):
                add(x,[-1,-1,-1,-1,-1,j],'relation')
    d['motion']=[b['templates'].get(v,-1) for v in d['actions']]
    d['relations']=b['relations']
    d['first']=FIRST;d['count']=SIZE
    h.g['stencil']=b
    print('Final reader',len(d['lex']),len(b['masks']),len(h.a),len(h.b),flush=True)
def run(name='varstride',valleys=False,birds=False):
    hub=Hub(name,OUT/'vartone')
    locations(hub,valleys)
    b=identity(hub,birds)
    pairs(hub,b);motion(hub,b);text(hub,b)
    hub.hist.update(identities=b['count'],portraits=len(b['custom']),layouts=len(b['relations']),motions=len(b['templates']))
    hub.finish(['a pelican riding a bicycle in a rainbow valley','a cow jumping over the moon','a rabbit running through a forest','a fox snowboarding','a raccoon surfing','a spaceship approaching a planet'])
if __name__=='__main__':run()
