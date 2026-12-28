"""Two numerical ablations and an actual same-verb GSUB substitution test."""
from evaluate import HERE, readrows, Reference, Selector, write, NAMES, Counter, Sampler, PRIORS, BASE
folder=HERE/'pooled2'
r=Reference(folder)
selector=Selector(folder)
stats={}
for name in ('test.psv','replication.psv'):
    report={}
    for track,intent,family,predicate in readrows(name):
        if track not in ('root','negative'):continue
        buf=predicate.split()
        full=r.predict(predicate)
        first=r.predict(buf[0])
        noun=r.role(buf[-1]) if len(buf)>1 else None
        noun=noun[1] if noun is not None and noun[1]>=0 else None
        counter=report.setdefault(track,Counter())
        counter['n']+=1
        for key,v in [('verbAlone',first),('lastNoun',noun),('joint',full)]:
            counter[key]+=int(intent==(NAMES[v] if v is not None else 'none'))
    stats[name]=report
source=Sampler(BASE,BASE,source=PRIORS)
candidate=Sampler(folder,folder,source=PRIORS)
result={}
for obj,action in [('a poem','reading'),('a song','playing guitar')]:
    phrase='the purple fox practices '+obj+' by the canal at dawn'
    expected='the purple fox '+action+' by the canal at dawn'
    a=selector(phrase,7)
    assert a==r.canonical(expected)
    text=candidate.text(phrase,7)
    for step,(_,target) in enumerate(source.sample(source.text(expected,7))):
        candidate.font.test(text,target,step)
    result[phrase]=expected
assert selector('the purple fox practices',7) is None
write(folder/'cues.json',dict(ablations=stats,switch=result))
print(stats,result)
