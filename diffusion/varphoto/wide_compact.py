"""Recompile independently under the compact study root. Never replace a source font.

All learned fields and decisions stay unchanged by default. The optional
agreement cut-off changes a new style's two wing distributions to their
empirical modes only if every center and wing meets the threshold and
the like-endpoint bridge is already deterministic. A stress run repeats
fitted neighborhoods under synthetic names, not new generation abilities.
"""
from pathlib import Path
import argparse, collections, json, re, shutil, subprocess, time
import numpy as np
import wide_native as w

LAB=w.ROOT/'broad/compact-study'
START=608

def stabilize(ring,agreement=32,start=START):
    """Apply an optional conversion to eligible new, strongly coupled scenes only."""
    w.check(16<agreement<=32,'Agreement must be 17..32')
    before=0
    modified=[]
    histogram=collections.Counter()
    for j in range(start,len(ring['even'])):
        pair=(2*j,2*j+1)
        if not all(all(int(v)==k for v in ring['bridge'][k][k%2]) for k in pair):
            histogram['bridge stochastic']+=1
            continue
        minimum=min(sum(v==k for v in r) for k in pair for r in ring['wings'][k])
        histogram[str(minimum)]+=1
        if minimum<agreement:continue
        if minimum==32:
            before+=1
            continue
        modified.append(j)
        for k in pair:ring['wings'][k]=[[k]*32,[k]*32]
    return dict(minimum=agreement,histogram=histogram,original=before,modified=modified)

def compile_compact(out):
    before=time.monotonic()
    with (out/'compile.log').open('xb') as f:
        cmd=['node','--max-old-space-size=4096',str(w.HERE/'wide_compact.mjs'),str(out)]
        status=subprocess.run(cmd,cwd=w.HERE,stdout=f,stderr=subprocess.STDOUT,check=False)
    log=(out/'compile.log').read_text('utf8')
    if status.returncode:raise RuntimeError(log[-2400:])
    meta=w.read(out/'Latent.json')
    stats=json.loads(next(line[8:] for line in log.splitlines() if line.startswith('Compact ')))
    info={k:meta[k] for k in ('width','height','codes','bytes','GSUB','glyphs','lookups','passes','T')}
    info.update(seconds=round(time.monotonic()-before,2),font=w.sha(out/'Latent.ttf'),
                trace=w.sha(out/'LatentTrace.ttf'),compact=stats)
    w.write(out/'wide-built.json',info)
    print(info,flush=True)

def stress(src,out,plan,model,classes,slots,reserve):
    """Repeat source fits in a deliberately mislabeled CPU capacity fixture."""
    start=len(w.labels())
    w.check(0<slots<=32 and start<classes<=256,'Invalid stress geometry')
    model=w.read(w.SRC/'prior.json')
    b=model['ring']
    original=w.read(src/'prior.json')['ring']
    records=plan['records']
    rows=np.memmap(src/'clusters.u16',dtype='<u2',mode='r').reshape(-1,4,6144)
    w.check(len(rows)==len(records)+START,'Unknown source positions')
    note='Placeholder labels reuse other subjects. This tests only scalability.'
    (out/'STRESS-ONLY.txt').write_text(note+'\n',encoding='utf8')
    additions=classes-start
    tags=w.read(w.ROOT/'broad/data-1/index.json')['classes']
    tags=(tags+['trial'+chr(97+i//26)+chr(97+i%26) for i in range(classes)])[:classes]
    b.update(w.terms.lexicon(tags,b['atmospheres']))
    b['pack']=4
    custom=plan['provenance'].get('notices',{})
    plan.update(classes=tags,changedWords={},controls=w.terms.verify(tags,b['atmospheres'],b),
                records=[],additions=[],provenance=dict(kind='fixture only',note=note,notices=custom))
    with (out/'clusters.u16').open('xb') as stream:
        rows[:START].tofile(stream)
        for i in range(additions):
            name=tags[start+i]
            offset=len(b['even'])
            model['prompts'].append(w.article(w.terms.DISPLAY.get(name,name)))
            # 12 rotating cue subsets plus 8 distinct single-slot settings.
            base=[offset+k%slots for k in range(32)]
            views=[base]
            for q in range(len(b['atmospheres'])):
                if q<slots:views.append([offset+q]*32)
                elif q<slots+12:views.append([offset+(q+k*(1+q//slots))%slots for k in range(32)])
                else:views.append(base)
            b['byScene'].append(views)
            model['root'].append(base)
            for j in range(slots):
                n=(i*slots+j)%len(records)
                source=n+START
                rows[source].tofile(stream)
                entry=records[n]
                plan['records'].append(dict(entry,label=name,slot=j,fixtureSource=source))
                def copy(k):
                    return (np.array(k)+2*(j+offset-source)).tolist()
                b['even'].append(copy(original['even'][source]))
                for field in ('wings','bridge'):
                    b[field].extend(copy(original[field][2*source:2*source+2]))
            plan['additions'].append(dict(name=name,start=offset,slots=slots,cues=[]))
    plan['total']=count=len(b['even'])
    b['latents']=count*2
    model['globalCounts']=[1]*(4*count)
    w.check(0<=reserve<=count-START,'Invalid reserve')
    return model

def prepare(a,out):
    src=(w.LAB/a.source).resolve()
    w.check(src.parent==w.LAB.resolve(),'Invalid native model key')
    plan=w.read(src/'wide-plan.json')
    model=w.read(src/'prior.json')
    w.check(w.sha(src/'clusters.u16')==plan['spatial'] and w.sha(src/'prior.json')==plan['prior'],'Input mismatch')
    out.mkdir(exist_ok=False,parents=True)
    for filename in [*w.COMPONENTS,'codec.json']:
        shutil.copyfile(src/filename,out/filename)
    if a.classes:
        model=stress(src,out,plan,model,a.classes,a.slots,a.reserve)
    else:
        w.check(a.reserve==0,'Reserve is a stress feature')
        shutil.copyfile(src/'clusters.u16',out/'clusters.u16')
    plan['pack']=model['ring']['pack']=4
    report=stabilize(model['ring'],a.agreement,START+a.reserve)
    plan['compact']=dict(source=a.source,sourcePlan=w.sha(src/'wide-plan.json'),agreement=report,
                         reserve=a.reserve,slots=a.slots if a.classes else None)
    plan['code'].update({k:w.sha(w.HERE/k) for k in ('wide_compact.mjs','wide_compact.py')})
    w.write(out/'prior.json',model)
    plan.update(prior=w.sha(out/'prior.json'),spatial=w.sha(out/'clusters.u16'))
    w.write(out/'wide-plan.json',plan)
    print('Agreement groups',report['histogram'],'adjusted',len(report['modified']),flush=True)
    compile_compact(out)

def quick(out):
    plan=w.read(out/'wide-plan.json')
    m=w.Iris(out)
    scores=[]
    for i in sorted({0,18,19,20,len(plan['classes'])//2,len(plan['classes'])-2,len(plan['classes'])-1}):
        phrase=m.prior['prompts'][i]
        for seed in [0,64,7,71]:
            text=m.text(phrase,seed)
            tokens,ink=m.test(text,[16])
            w.check(m.choices['label']==i,'Wrong label')
            scores.append(dict(phrase=phrase,seed=seed,choices=m.choices,ink=w.sha(ink),tokens=w.sha(tokens)))
    print('Matched',len(scores),'native and trace frames, median shape ms',round(np.median(m.font.times),3),flush=True)
    w.write(out/'verified-quick.json',scores)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('out')
    p.add_argument('--source',default='all-canonical-fit')
    p.add_argument('--classes',type=int,default=0,help='Stress fixture only, total subjects')
    p.add_argument('--slots',type=int,default=8)
    p.add_argument('--reserve',type=int,default=0,help='Retain four rows for this many new modes in fixture')
    p.add_argument('--agreement',type=int,default=32)
    p.add_argument('--test',choices=['quick','smoke','standard','deep','none'],default='quick')
    p.add_argument('--verify-only',action='store_true')
    a=p.parse_args()
    w.check(re.fullmatch(r'[a-z0-9-]+',a.out),'Choose a study key')
    out=LAB/a.out
    with w.threadpool_limits(limits=1):
        if not a.verify_only:prepare(a,out)
        if a.test=='quick':quick(out)
        elif a.test!='none':w.validate(out,a.test)
