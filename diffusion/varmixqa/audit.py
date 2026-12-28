"""Historical overlap, reachability under recorded captions and routing disagreements."""
from settings import *
from infer import Sampler
from overgrammar import select
import varmix,argparse
from collections import defaultdict,Counter

def tag(row):return (row['actor'],row['action'])
def audit(rows,out):
    ledger=D/'varjoint50bank'/'split.json'
    plan=get(ledger);d=D/'vardata/joint50'
    assert digest(ledger)==get(D/'varbeasts'/'codec.json')['inputRows']
    assert digest(D/'varbeasts'/'training.npz')==digest(D/'varjoint50'/'training.npz')
    assert digest(d/'record.json')==plan['addition']['ledger']
    assert digest(d/'plan.json')==plan['addition']['plan']
    assert digest(D/'unibank/split.json')==plan['baseline']
    old={};stamps=set()
    for key,source in [('cast','caststudy'),('overland','scenestudy')]:
        index=plan['index'][key];src=ROOT.parent/source
        art=src/'out2x'/'scenes.u8';ids=src/'out'/'rows.jsonl'
        assert digest(art)==index['high'] and digest(ids)==index['labels']
        x=np.memmap(art,'u1',mode='r').reshape(-1,128,192)
        chosen=set(index['train'])
        counts=Counter()
        with ids.open('rb') as data:
            for i,line in enumerate(data):
                if i in chosen:
                    row=json.loads(line)
                    assert row['split']=='train' and row['id']==i
                    stamps.add(sha(x[i]))
                    counts[tag(row)]+=1
        assert sum(counts.values())==1728
        old[source]=counts
    for fname in ('ids.txt','rows.jsonl'):
        assert digest(d/fname)==get(d/'record.json')['hashes'][fname]
    stamps.update((d/'ids.txt').read_text().splitlines())
    assert len(stamps)==50000
    with (d/'rows.jsonl').open('rb') as f:old['joint50']=Counter(tag(json.loads(z)['subject']) for z in f)
    assert sum(old['joint50'].values())==46544
    train,_=varmix.load('train',verify=False)
    assert len(train)==8424 and all((r['noun'],r['action']) not in varmix.HELD for r in train)
    assert all((r['noun'],r['action']) in varmix.HELD for r in rows)
    seen={r['sha256'] for r in train}
    held={r['sha256'] for r in rows}
    assert len(held)==936 and len(seen)==8424 and not held&seen
    inherited={}
    for key in ('z','assignments'):
        with np.load(D/'varbeasts/training.npz') as a:
            first=sha(a[key])
        with np.load(MIX/'train.npz') as b:
            last=sha(b['z' if key=='z' else 'r'])
        with np.load(D/'varstudent/training.npz') as c:
            x=c[key]
            assert sha(x[:50000])==first and sha(x[50000:])==last and x.shape==(58424,32,48)
        inherited[key]=dict(prefix=first,suffix=last)
        del x
    pairHits={'/'.join(k):{p:c[k] for p,c in old.items()} for k in sorted(varmix.HELD)}
    details={k:v for k,v in pairHits.items() if sum(v.values())}
    obj=dict(trainingRows=58424,prior=50000,extra=8424,held=936,source=digest(ledger),controls=inherited,semanticHits=details,
             earlierExactHeldPixels=len(held&stamps),earlierExactNewTrainPixels=len(seen&stamps),heldAndNewTrain=len(held&seen))
    put(out/'overlap.json',obj)
    print('Overlap',details,'exact images',len(stamps&held),flush=True)
def reach(rows,out):
    folder=D/'varbeasts'
    fields=np.load(MIX/'test_transfer.npz')['r']
    native=np.load(out/'varbeasts.npz')['r']
    m=Sampler(folder,folder,trace=False)
    plan=get(D/'varbeasts-source'/'plan.json')
    g=m.prior['composition']
    cache={}
    def slots(text):
        if text not in cache:
            parsed=m.parse(text);spec=m.parse.flex.attachment(text)
            digestMap={}
            opts=[]
            for code in range(32):
                a,w=select(g,*parsed,code)
                body=plan['people'][a];bg=plan['worlds'][w]
                if (a,w) not in digestMap:
                    digestMap[a,w]=sha(m.select(text,code).astype('<u2'))
                style=tuple(body.get(k) for k in ('kind','action','gesture','color','design'))+(body.get('slot',-1)%3,spec[0] if spec else None)
                sky=tuple(bg.get(k) for k in ('setting','layout','light','variant'))
                opts.append((style,sky,digestMap[a,w]))
            cache[text]=opts
        return cache[text]
    results=[]
    original={sha(v) for v in native[:416]}
    both={sha(v) for v in native}
    anySelection=set()
    for i,r in enumerate(rows):
        control=sha(fields[i]);caption=r['caption']
        entry=dict(id=r['id'],index=i,noun=r['noun'],caption=caption,field=control,observed=control in original,includingWording=control in both)
        body=tuple(r[k] for k in ('family','action','gesture','color','design','layout','legacyId'))
        sky=tuple(r[k] for k in ('setting','worldLayout','light','variant'))
        for group,t in [('original',caption),('corrected',caption.replace('at the beach','on a beach'))]:
            vals=slots(t);anySelection.update(h for _,_,h in vals)
            entry[group]=dict(actor=any(s==body for s,w,h in vals),world=any(w==sky for s,w,h in vals),
                 together=[k for k,(s,w,h) in enumerate(vals) if s==body and w==sky],identical=[k for k,(s,w,h) in enumerate(vals) if h==control])
        results.append(entry)
    summary=dict(captions=len({r['caption'] for r in rows}),includingWording=len(cache),rawCases=len(rows),controlledUnique=len({r['field'] for r in results}),
                 nativePrimary=len(original),nativeTotal=len(both),candidateFields=len(anySelection),exactAnyCandidate=sum(r['field'] in anySelection for r in results),
                 exactNativePrimary=sum(r['observed'] for r in results),exactNativeIncludingWording=sum(r['includingWording'] for r in results))
    for source in ('original','corrected'):
        summary[source]={k:sum(bool(e[source][k]) for e in results) for k in ('actor','world','together','identical')}
    put(out/'reachability.json',summary)
    (out/'captions.jsonl').write_bytes(''.join(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n' for x in results).encode())
    print('Reachability',summary,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',default='run')
    p.add_argument('--only',choices=['history','reach'])
    args=p.parse_args()
    rows,_=varmix.load('test_transfer')
    if args.only!='reach':audit(rows,directory(args.out))
    if args.only!='history':reach(rows,directory(args.out))
