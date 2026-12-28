"""Score the frozen selector on six-action prompts and independent glyph traces."""
from reader import *
from hashlib import sha256
import struct
import zlib

VIEWS=[('a blue toad ','',0),('the silver robot ',' by the canal at dusk',14),
       ('an owl ',' at the harbor at night',31)]
ALPHA='ABCDEFGHIJKLMNOPQRSTUVWXYZ234567'

def lock(folder):
    verify()
    for k,v in read(HERE/'start.json').items():assert digest(k)==v,k
    for k,v in read(folder/'frozen.json').items():assert digest(folder/k)==v,k

def algorithm(ref,phrase,which):
    roles=[ref.role(word) for word in phrase.split(' ')]
    if which=='noun':
        return roles[-1][1] if roles[-1] and roles[-1][1]>=0 else None
    for category in ('aux','adv'):
        if roles and roles[0] and roles[0][2]==category:roles.pop(0)
    if not roles or not roles[0]:return None
    v=roles[0][0]
    if v<0:return None
    action=ref.model['decisions'][v][0]
    return action if action>=0 else None

def evaluate(folder):
    lock(folder)
    ref=Reference(folder)
    selector=Selector(folder)
    base=Selector(BASE)
    examples=[]
    stats={}
    failures=[]
    records=[]
    cases=[]
    for name in ['dev','test']:
        for truth,family,phrase in readrows(name+'.psv'):
            track=name+('Control' if truth=='none' else 'Intended')
            cases.append((track,truth,family,phrase))
    for track,truth,phrase in readrows('stress.psv'):
        cases.append((track,truth,'',phrase))
    traces=bytearray()
    for track,truth,family,phrase in cases:
        for v,(actor,place,seed) in enumerate(VIEWS):
            text=actor+phrase+place
            actual=selector(text,seed)
            prediction=ref(text)
            old=base(text,seed)
            if actual!=prediction:failures.append([text,prediction,actual])
            if old:assert old==actual,text
            expected=None if truth=='none' else NAMES.index(truth)
            answer=actual[1]//16 if actual else None
            original=old[1]//16 if old else None
            if actual:
                match=ref.text(actual)
                assert ref.canonical(match)==actual
                assert base(match,seed)==actual
            else:match=None
            # Compare both fields. The actor/color input may not be swapped
            # merely because a candidate predicted the intended action.
            subject=ref.actors[actor.strip().removeprefix('a ').removeprefix('an ').removeprefix('the ')]
            if actual:
                assert actual[0]==subject[answer]
                if place:assert actual[1]%16==ref.settings[place.strip()]
            packed=shape(selector.hb,text+'|'+ALPHA[seed])
            traces.extend(struct.pack('<BH',seed,len(packed)))
            traces.extend(np.asarray(packed,dtype='<u2').tobytes())
            examples.append(dict(text=text,seed=seed,track=track,truth=truth,actual=match))
            if v:continue
            predictions={'baseline':original,'noun':algorithm(ref,phrase,'noun'),'verb':algorithm(ref,phrase,'verb'),'joint':answer}
            row=dict(track=track,truth=truth,root=family,phrase=phrase)
            group=stats.setdefault(track,{k:Counter() for k in predictions})
            for key,action in predictions.items():
                row[key]=NAMES[action] if action is not None else 'none'
                c=group[key]
                c['total']+=1
                c['correct']+=int(action==expected)
                c['abstain']+=int(action is None)
                c['wrong']+=int(action is not None and action!=expected)
            records.append(row)
    write(folder/'divergences.json',failures)
    print('Native/reference divergent cases',len(failures),failures[:4],flush=True)
    assert not failures
    # Include unknown characters inside the same lowercase shaping run.
    rng=random.Random(625647)
    matches=[]
    suffix=['',' the piano',' a car',' a book',' the guitar',' a fish',' through the sky']
    for i in range(10000):
        word=''.join(rng.choice('aeiou' if j%2 else 'bcdfghjklmnpqrstvwxyz') for j in range(rng.randint(5,12)))
        text='a robot '+word+suffix[i%len(suffix)]
        result=selector(text,i)
        assert result==ref(text),(text,result,ref(text))
        if result:matches.append([text,ref.text(result)])
    write(folder/'nonce.json',dict(total=10000,seed=625647,matches=matches))
    write(folder/'examples.json',examples)
    with (folder/'predictions.csv').open('w',newline='',encoding='utf8') as f:
        csvfile=csv.DictWriter(f,list(records[0]))
        csvfile.writeheader()
        csvfile.writerows(records)
    (folder/'selection.bin').write_bytes(traces)
    summary=dict(scores=stats,selectorAgreement=len(examples),nonceMatches=len(matches),trace=dict(
        format='For each examples.json line, one uint8 layout digit, a uint16LE length, then that many uint16LE native glyph IDs',
        bytes=len(traces),digest=sha256(traces).hexdigest()))
    write(folder/'scores.json',summary)
    for name,metrics in stats.items():print(name,dict(metrics['joint']),flush=True)
    print('Random-word positives',len(matches),matches[:3],flush=True)

def images(folder):
    lock(folder)
    prior=Sampler(BASE,BASE)
    model=Sampler(folder,folder,source=BASE)
    checked=Counter()
    colored=set(model.meta['symbols'])
    lines=read(folder/'examples.json')
    # Compress exact uint16 vectors to retain replayable evidence without
    # storing unrelated font tables or authored source pictures.
    digestTrace=sha256()
    trace=bytearray()
    for item in lines:
        text=model.text(item['text'],item['seed'])
        if item['actual'] is None:
            for stage in [0,4,8]:
                ids=shape(model.font.hb,text,stage)
                assert not colored.intersection(ids),(item,stage)
            checked['blank']+=1
            continue
        expected=prior.text(item['actual'],item['seed'])
        for step,(z,pixels) in enumerate(prior.sample(expected)):
            visual=shape(model.trace,text,step)
            assert len(visual)==model.n+1 and visual[-1]==model.meta['end']
            assert np.array_equal(visual[:-1],model.symbols[z.ravel()]),(item,step)
            model.font.test(text,pixels,step)
            if step==8:prior.font.test(expected,pixels,step)
            checked['states']+=z.size
            checked['pixels']+=pixels.size
            raw=np.array(visual,dtype='<u2').tobytes()
            digestTrace.update(raw);trace.extend(raw)
        checked['accepted']+=1
    zipped=zlib.compress(trace,9)
    assert zlib.decompress(zipped)==trace
    (folder/'trace.u16.zlib').write_bytes(zipped)
    write(folder/'images.json',dict(counts=checked,
        format='Each accepted examples.json row, steps 0..8, 1536 u16 LE symbol IDs then one end ID per step',
        bytes=len(trace),compressed=len(zipped),sha256=digestTrace.hexdigest()))
    print('Real sampled traces and decoded color sites',dict(checked),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('task',choices=['canonical','evaluate','images'])
    p.add_argument('out',default='sense',nargs='?')
    args=p.parse_args()
    folder=(HERE/args.out).resolve()
    assert folder.is_relative_to(HERE) and folder!=HERE
    globals()[args.task](folder)
