"""Frozen transfer control for broad nouns in the joint native program.

Vocabulary training sees an isolated, aligned visual teacher for EACH noun.
This is supervised retention, not zero-shot discovery of a shape from text.
No foreground libraries or inference outside the font are required at runtime.
"""
from detail import *
from pathlib import Path
from grammar import Parse
import shutil
SOURCE=ROOT.parent/'legacyteacher'
FIELD=OUT/'unified'
DEFAULTS={'ground':('driving','mountains','sunset'),'table':('playing keys','harbor','dawn'),
          'sky':('flying','pine lake','daylight'),'water':('fishing','sea cliffs','daylight')}
EXAMPLES=['a red panda through the mountains at sunset','a penguin by the sea cliffs in daylight',
          'a rocket in the city at night','a whale by the ocean at sunset','a house under cherry blossoms at night',
          'a mushroom beside a pine forest lake at dawn','a tiger by the canal at dawn','a robot in the city at night',
          'a bicycle by a lighthouse at dawn','a dragon in the mountains at sunset','a cow by the water','a red apple in a quiet harbor at sunset']
def sources():
    d=SOURCE/'out';m=get(d/'manifest.json')
    assert m['palette']==get(FIELD/'codec.json')['palette'] and m['K']==1024
    assert digest(d/'rows.jsonl')==m['rows']
    rows=list(map(json.loads,(d/'rows.jsonl').read_bytes().splitlines()))
    assert len(rows)==m['n']==1091 and [r['id'] for r in rows]==list(range(1091))
    def load(k):
        info=m['files'][k]
        assert digest(d/k)==info['sha256']
        return np.fromfile(d/k,dtype=info['dtype']).reshape(info['shape'])
    return rows,load('codes.u16'),load('probabilities.f32')

def grammar(p,rows):
    g=p['composition']
    r=g['routing']
    assert r['direct']
    r['packed']=True
    # New object stances share the scene styles and surface conventions.
    width=len(g['settings'])
    for kind,(act,_,_) in DEFAULTS.items():
        start=width*g['actions'].index(act)
        g['actions'].append('show '+kind)
        r['worldIds'].extend(r['worldIds'][start:start+width])
    names=set()
    for row in rows:
        kind=row['placement'];a,place,light=DEFAULTS[kind]
        j=next(i for i,b in enumerate(g['settings']) if b['setting']==place and b['light']==light and b['view']=='profile')
        variants=['a '+x for x in row['spellings']]
        if row['name']=='red-apple' and 'a red apple' not in variants:variants.append('a red apple')
        for name in variants:
            assert name not in g['defaults'],name
            g['defaults'][name]=j
            names.add(name)
        g['subjects'].append(dict(actor=row['name'],color='base',action='show '+kind,phrase='a '+row['prompt'],forms=variants,noun=row['id']))
        r['actorIds'].append([p['A']+row['id']]*(r['climates']*r['slots']))
    p['A']+=len(rows)
    q=Parse(g)
    for prompt in EXAMPLES+p['prompts']:q(prompt)
    for row in rows:
        i,v=q(row['prompt']);assert g['subjects'][i]['noun']==row['id']
    p['prompts']=EXAMPLES+p['prompts']
    return len(names)

def projected(vectors,device):
    from codec import assign
    import torch
    torch.set_num_threads(1)
    torch.backends.cuda.matmul.allow_tf32=False
    def load(name,k):return torch.tensor(np.load(FIELD/name)[k],device=device)
    centres=load('distribution.npz','centers');overlap=load('factors.npz','mixedCenters')
    r=len(centres)
    z=torch.as_tensor(vectors.copy(),device=device).reshape(-1,16,17)
    assert (z.sum(-1)-1).abs().max()<1.e-4
    transparent=z[:,:,16]
    clear=transparent.amin(1)>.94
    full=transparent.amax(1)<.06
    ink=z[:,:,:16]/(1-transparent[:,:,None]).clamp_min(.000001)
    labels=torch.full((len(z),),r,device=device,dtype=torch.long)
    labels[full]=assign(ink[full].clamp(0,1).sqrt().reshape(-1,256),centres)[0]
    partial=~(full|clear)
    labels[partial]=r+1+assign(z[partial].sqrt().reshape(-1,272),overlap)[0]
    print('Assigned',len(labels),len(labels.unique()),'visible',int(full.sum()),'boundary',int(partial.sum()),flush=True)
    return labels.cpu().numpy().astype('<u2')

def export(d,rows,fields,extra):
    assert d!=FIELD and not (d/'freeze.json').exists()
    d.mkdir(exist_ok=True)
    p=get(FIELD/'prior.json');c=get(FIELD/'codec.json')
    old=p['A']
    n=grammar(p,rows)
    print(n,'spellings',p['A'],'actors,',p['W'],'worlds')
    assert fields.shape==(len(rows),32,48) and fields.max()<=p['R']+p['mix']
    for name in ['decoder.u8','worlds.u16','fusion.u16','route.u16','factors.npz','weights.npz','training.npz',
                 'fit.json','sampler.json','export-check.json','transition.u16','independent.u16']:
        shutil.copyfile(FIELD/name,d/name)
    (d/'actors.u16').write_bytes((FIELD/'actors.u16').read_bytes()+fields.astype('<u2').tobytes())
    text=[]
    for name in ('Fluent-LICENSE.txt','WordNet-LICENSE.txt'):
        path=SOURCE/'notices'/name
        text.append(path.read_text(encoding='utf-8-sig'))
        shutil.copyfile(path,d/name)
    c['edition']='Neuron Lex'
    c['credits']=[[0,'Neuron.ttf research by Max Bridgland. Includes derivatives of Microsoft Fluent UI Emoji, copyright Microsoft Corporation. WordNet 3.0, Princeton University.'],[13,'\n\n'.join(text)]]
    put(d/'codec.json',c);put(d/'prior.json',p)
    meta=get(FIELD/'field-change.json');meta.update(actors=p['A'],lexical=len(rows),baseActors=old)
    put(d/'field-change.json',meta)
    put(d/'retained.json',dict(base=digest(FIELD/'Latent.ttf'),newLabels=len(rows),spellings=n,
        originalTraining='Distilled isolated teacher controls per label plus generative joint scene. No zero-shot noun claim.',
        manifest=digest(SOURCE/'out/manifest.json'),**extra))
def run(a):
    rows,ids,probs=sources()
    labels=projected(probs,a.device)
    export(OUT/a.name,rows,labels[ids],dict(mapping=labels.tolist()))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--device',default='cuda')
    p.add_argument('--name',default='lextrial')
    run(p.parse_args())
