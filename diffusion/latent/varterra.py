"""Project the new visual domains into the same conditional latent program."""
from varhub import *
from varparts.parts import Model,query
import varplaces as vp
import wondercast as wc
from varfree import build
from varsemantic import MODEL as CONCEPT
from collections import Counter
# The physical render order and the water/land convention are authored.
SKY=[
 ('deep space','in space','flying',['moonlight','daylight','sunset']),
 ('autumn village','in an autumn village','driving',['daylight','sunset','moonlight']),
 ('tokyo','through tokyo','riding',['sunset','moonlight','dawn']),
 ('underwater reef','under the sea','flying',['daylight','dawn','moonlight']),
 ('floating citadel','above a floating castle','flying',['daylight','sunset','dawn']),
 ('pine mountain lake','beside a mountain lake','fishing',['daylight','sunset','moonlight']),
 ('rainy harbor','by a rainy harbor','fishing',['sunset','moonlight','daylight'])]
TEXT={'moonlight':'at night','daylight':'in daylight','sunset':'at sunset','dawn':'at dawn'}
NATURAL={'eating':['eating noodles','eating a bowl of noodles','eating ramen','eating noodles with chopsticks','slurping noodles','eating a bowl of ramen'],
'holding':['holding a glowing crystal','holding a crystal','holding a gem','holding a glowing gem','holding a magic crystal'],
'painting':['painting a landscape','painting a picture','painting at an easel','painting'],
'painting wizard':['painting a wizard','painting a portrait of a wizard','painting a mage','painting a wizard on a canvas'],
'pouring':['pouring coffee into a cup','pouring coffee','pouring a cup of coffee','pouring coffee into a mug','pouring tea']}
def append_places(h,names,routes):
    k=len(h.world);g=h.g;r=h.r
    assert all(f not in {u for s in h.world for u in s['forms']} for item in names for f in item['forms'])
    assert len(names)==len(routes)
    h.world.extend(names)
    q=r['worldIds']
    r['worldIds']=sum([q[j:j+k]+routes for j in range(0,len(q),k)],[])
    r['climate']+=[{'daylight':1,'sunset':0,'moonlight':2,'dawn':1}[p['light']] for p in names]
    assert len(r['worldIds'])==len(h.world)*len(g['actions'])
@torch.no_grad()
def atmospheres(h):
    net=vp.read()
    plan=get(vp.DIR/'poses.json')
    items=[];routes=[];places=[]
    for j,(name,phrase,_,lights) in enumerate(SKY):
        for k,l in enumerate(lights):
            t=phrase+' '+TEXT[l]
            forms=[t]
            if k==(1 if j==2 else 0):forms.append(phrase)
            places.append(dict(setting=name,phrase=t,light=l,view='profile',forms=forms))
            route=[]
            for p in range(h.r['worlds']):
                # Same structural category, a new Gaussian style at every state.
                ix=(p+k)%4
                rec=vp.control(j,ix,k,True,736970+j*31+k*7+p,plan)
                route.append(len(h.b))
                h.b.append(dict(rec,kind='varplaces',setting=name,action=SKY[j][2],light=l,worldSlot=p,view='profile',design=vp.ww.DESIGNS[vp.ww.SETTINGS[j]]['train'][ix]))
                items.append(rec)
            routes.append(route)
    for j in range(0,len(items),16):h.bg.extend(h.background(vp.draw(net,items[j:j+16])))
    append_places(h,places,routes)
    h.hist.update(newPlaceCount=len(SKY),sky=digest(vp.DIR/'sky.npz'))
    print('World controls',len(h.b),flush=True)
def gesture(r):
    return dict(actor=r['actor'],design=r['design'],action=r['action'],color=r['color'],gesture=r['gesture'],canvas=r['canvas'])
def newfig(actor,design,action,color,slot):
    return dict(kind='varparts',actor=actor,design=design,action=action.split()[0],color=color,gesture=[0,3,4,2,1,6,5,0,2,4][slot],
        canvas='wizard' if action=='painting wizard' else ('landscape' if action=='painting' else None),slot=slot,
        view='profile',facing='right' if slot in (4,5,8,9) else 'left')
def default(h,act):
    return h.place(*{'holding':('cherry grove','moonlight'),'painting':('pine lake','daylight'),
       'painting wizard':('autumn village','sunset'),'pouring':('city','moonlight'),'eating':('tokyo','moonlight')}[act])
def character(h,name,act,indices,color,plain,short=False):
    a=name if color=='base' or (name=='red panda' and color=='red') else color+' '+name
    variants=[a]+([name] if a!=name and plain else [])
    forms=['a '+v+' '+k for v in variants for k in NATURAL[act][:1 if short else None]]
    h.add(dict(actor=name,action=act,color=color,phrase=forms[0],forms=forms),h.acts(indices),default(h,act))
@torch.no_grad()
def transfer(h,slots=8):
    path=ROOT.parent/'varparts'
    net=Model()
    items=[];screen=[]
    for action in NATURAL:h.expand(action,'playing keys')
    defaults={'robot':'silver','wizard':'purple','cat':'golden','fox':'red','toad':'blue','red panda':'red','rabbit':'blue'}
    for name,spec in wc.ACTORS.items():
        for act in NATURAL:
            for color in spec['colors']:
                indices=[]
                for slot in range(slots):
                    design=spec['train'][slot%2]
                    r=newfig(name,design,act,color,slot)
                    indices.append(len(h.a))
                    points=net.geo.points(query(r))
                    r.update(anchors={k:np.asarray(x).tolist() for k,x in points.items()})
                    h.a.append(r);items.append(r)
                character(h,name,act,indices,color,color==defaults[name])
    for n in range(0,len(items),20):
        buf=[]
        for r in items[n:n+20]:
            a=net.probabilities(gesture(r))
            # Sharpen the teacher's votes while retaining uncertainty along contours.
            if r['facing']=='right':a=a[:,::-1]
            buf.append(a)
        v=safe(torch.as_tensor(np.stack(buf),device=DEVICE).square())
        h.fg.extend(h.paint(safe(v[...,:16]),1-v[...,16:]))
        if not n%200:print('Transfer projected',n,'of',len(items),flush=True)
    h.hist.update(transfer=len(items),voteTeacher=digest(path/'selector.npz'),designTraining=digest(DATA/'verbs/plan.json'))
def run(name='varterra',extended=False):
    h=Hub(name,OUT/'varreach')
    atmospheres(h)
    transfer(h)
    build(h.g,extended)
    h.finish(['a red panda eating noodles','a robot pouring coffee into a cup','a wizard holding a glowing crystal',
              'a robot painting a wizard','a whale in space','a yellow submarine under the sea',
              'a blue toad riding a motorcycle through tokyo','a floating medieval castle','an autumn village',
              'i really want a green toad steering a shiny car through the city at night'])
if __name__=='__main__':run()
