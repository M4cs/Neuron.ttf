"""Offline language-to-mode contrasts. Only the resulting categorical
probability tables and word recognizers enter GSUB. All 19 families share
the text projection. Aliases are authored. Effects are conditional preferences.
"""
from candidates import *
# Display, text direction, allowed alternative spellings. Subject names
# can also become a setting when preceded by another recognized subject.
CONCEPTS=[
('closeup','a close up portrait of @ filling the frame','macro close closeup portrait'),
('wide','a wide angle landscape photo of @ seen from far away','wide landscape panorama distant far'),
('bright','a brightly lit photo of @ in strong sunlight','bright sunny sunshine sunlight light daylight'),
('dark','a dark shadowy photo of @ at night','dark dim night shadow shadows shade'),
('green','a photo of @ with lots of green in it','green emerald'),
('red','a photo of @ with prominent red colors','red scarlet crimson'),
('pink','a photo of @ with pink colors','pink magenta'),
('yellow','a photo of @ with yellow or golden colors','yellow gold golden'),
('white','a photo of @ with white colors','white ivory'),
('blue','a photo of @ with intense blue colors','blue azure'),
('orange','a photo of @ with vivid orange colors','orange amber'),
('purple','a photo of @ with vivid purple and violet colors','purple violet lavender'),
('black','a photo of @ with dark black colors','black'),
('field','@ in an open grassy field surrounded by nature','field fields grass grassy meadow lawn garden'),
('sky','@ seen against a clear blue sky','sky skyward clear'),
('clouds','@ with a dramatic cloudy sky above','cloud clouds cloudy overcast storm stormy'),
('forest','@ in the woods with lush trees and forest in the background','wooded leafy leaves'),
('sunset','a photo of @ at sunset with pink orange light','twilight dusk dawn evening'),
('mountains','@ in the mountains with a mountain range in the background','hills alpine valley'),
('beach','@ on a sandy beach by the sea','sand seaside coastal'),
('water','@ in the water under reflections of light','water river ocean lake sea waves reflections reflection'),
('snow','@ in winter surrounded by snow','winter snow snowy ice icy'),
('city','@ in a busy city in front of buildings','city urban buildings town'),
('road','@ on a paved road in the street','street road highway'),
('blossom','@ sitting on flowers in bloom','flowers blossom bloom petals flower'),
('front','a frontal view of @ looking directly at the camera','frontal front facing'),
('profile','a side view of @ in profile facing to the side','side profile sideways'),
('flying','a photo of @ flying high in the sky in mid air','fly flies flying flight airborne'),
('perched','@ perched on a branch of a tree','branch perched perching'),
('sitting','@ sitting on the ground','sit sitting seated sits'),
('single','a single isolated @ on a simple background','one single alone lonely isolated'),
('many','many @ together in a group','group many several crowd'),
]
LOC={'forest':'forest','mountain':'mountains','sunset':'sunset','beach':'beach'}
COMMON_NAMES=[['red','panda',list(NAMES).index('panda')]]
ALLOWED={'flying':{'bird','airplane','butterfly'},'perched':{'bird','butterfly','panda'},'sitting':{'panda','bird','cat','dog'}}
def zscore(x):return (x-x.mean(0,keepdims=True))/x.std(0,keepdims=True).clip(.00001)
def color(x):
    rgb=x.astype('f')/255
    r,g,b=rgb.transpose(3,0,1,2)
    l=r*.299+g*.587+b*.114
    mean=lambda a:a.mean((1,2))
    high=lambda a:mean(np.maximum(0,a)**1.2)
    return {'bright':mean(l),'dark':-mean(l),'green':high(g-.55*r-.45*b),'red':high(r-.62*g-.38*b),'yellow':high(np.minimum(r,g)-b),
        'blue':high(b-(r+g)/2),'pink':high(.68*r+.32*b-g)*.3+high(np.minimum(r,b)-g)*.7,
        'black':mean(np.maximum(.38-l,0)),'white':mean(np.minimum.reduce([r,g,b])**3),
        'orange':high(np.minimum(r-g,g-b)),'purple':high(np.minimum(r,b)-g),
        'sky':np.maximum(0,b-r*.67-g*.33)[:,:21].mean((1,2))}
def compute(source):
    d=PH/source
    meta=read(d/'result.json')
    short=PH/meta['shortlist']
    assert meta['selection']==sha((short/'selection.json').read_bytes())
    assert meta['classes']==list(NAMES)
    init()
    enc=semantics.Encoder()
    means=[]
    for j in range(meta['n']):
        x=np.load(d/f'latent{j:03}.npy')
        assert sha(x)==meta['digests'][j]
        means.append(x.mean(1).round().astype('u1'))
    pics=np.stack(means,axis=1)
    xy=pics.shape[:2]
    images,_=batch_embed(enc,pics.reshape(-1,64,96,3))
    features=images.reshape(*xy,-1)
    captions=[q.replace('@',name)+'.' for name in NAMES.values() for q in ['a photo of @']+[q for k,q,s in CONCEPTS]]
    texts=torch.cat([enc.text(captions[i:i+40]) for i in range(0,len(captions),40)]).cpu().numpy().reshape(len(NAMES),-1,features.shape[-1])
    shift=texts[:,1:]-texts[:,:1]
    scores=features@shift.transpose(0,2,1)
    names=[v for v,_,_ in CONCEPTS]
    wordmap={s:i for i,(_,q,group) in enumerate(CONCEPTS) for s in group.split()}
    assert not set(WORDS).intersection(wordmap)
    role=[[list(NAMES).index(a),names.index(b)] for a,b in LOC.items()]
    n=meta['n']
    rows=[];inspection={};available={}
    for i,label in enumerate(NAMES):
        stats=color(pics[i])
        ranked=[np.arange(32)%n]
        table=zscore(scores[i]);available[label]=[]
        for j,k in enumerate(names):
            if k in ALLOWED and label not in ALLOWED[k]:
                ranked.append(ranked[0].copy());continue
            values=table[:,j]
            if k in stats:
                values=.28*values+.72*zscore(stats[k][:,None])[:,0]
            pool=np.argsort(-values,kind='stable')[:max(3,n//3)]
            ranked.append(pool[np.arange(32)%len(pool)])
            available[label].append(k)
        rows.append((i*n+np.stack(ranked)).tolist())
        inspection[label]=dict(zip(names,[(r[:max(3,n//3)]).tolist() for r in ranked[1:]]))
    put(d/'controls.json',dict(source=source,teacher=meta['teacher'],classes=meta['classes'],n=n,
        ring=dict(names=COMMON_NAMES,locations=role,sky=wordmap,atmospheres=names,byScene=rows,
            background=[[0]*32 for _ in range(len(names)+1)]),available=available,
        descriptor=semantics.CHECKPOINT,policy='class plus first compatible phrase, offline selective bias',centers=inspection))
    print('Fitted offline conditional directions',len(NAMES),len(names),len(wordmap),'from',pics.shape,flush=True)
def attach(source,target):
    data=read(PH/source/'controls.json')
    root=PH/target
    assert not (root/'frozen.json').exists()
    student=read(root/'components.json')
    assert data['n']==student['n'] and data['teacher']==student['teacher']['teacher']
    prior=read(root/'prior.json')
    assert list(prior['ring']['words'])==list(WORDS) and data['classes']==list(NAMES)
    assert [a[0] for a in data['ring']['byScene']]==prior['root']
    prior['ring'].update(data['ring'])
    put(root/'prior.json',prior);put(root/'controls.json',data)
if __name__=='__main__':
    configure()
    if '--attach' not in sys.argv:compute(sys.argv[1])
    if len(sys.argv)>2:attach(sys.argv[1],sys.argv[2])
