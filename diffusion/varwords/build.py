"""Produce two opt-in lexical tiers. Runtime matching belongs to GSUB."""
from taxonomy import *
from first import priority
def approved_heads():
    extra=defaultdict(set)
    for text in (HOME/'families.txt').read_text().splitlines():
        if not text or text.startswith('#'):continue
        key,vals=text.split(' ',1);extra[int(key)].update(vals.split('|'))
    return extra
headless={113,159,317,347,450,534,834,861,886,887}
headexceptions=set('''slave ant|slave making ant|sanguinary ant|jackass bat|darkling groung beetle|pye dog|pie dog|monkey dog|chrysanthemum dog|seizure alert dog|pariah dog|jackass penguin|nude mouse|man eating shark|northern pocket gopher|soupfin shark|food fish|rough fish|slave ship|opium poppy|oreo cookie|toll house cookie|polaroid camera|polaroid land camera|eames chair|morris chair|rat cheese|cream cheese|cottage cheese|grated cheese|mashed potato|ice axe|ice ax|dog biscuit|sour bread|upright piano|technical|dredging bucket|fighting chair|feeding chair|reclining chair|radio telescope|chair car|old school tie|tube nosed bat|ancient pine|dummy bird|tyrant bird|policeman bird|dickey bird|dicky bird|feeding chair|hospital bed|marriage bed|rope ladder|vertical file|inverted pyramid|adobe house|sister ship|cottage tent|lean to tent|whaling ship|dayton axe|dayton ax|vigil candle|genus gerbera|mastiff bat|toad frog|little black ant|ball fern|cream|toy dog|nuclear powered ship|he goat|she goat|carrier pigeon|arctic man|sugar candy|egg cup|ship biscuit|hound dog|maned wolf|odd bird|rock chicken|barber chair|dog fish|southern cross|middle east|radio dish|boston brown bread|light bread|turning point|ships wheel|sweet butter|house mouse|coffee break|war vessel|flightless bird|mare horse|athlete|eye patch'''.split('|'))
headexceptions-=set('carrier pigeon|maned wolf|tube nosed bat|mastiff bat|soupfin shark'.split('|'))
headexceptions|=set('''technical|enterprise|western ax|car car|electric automobile|electric car|football goal|alarm clock|mouse ear|true frog|spotted antbird|open sandwich|learning|new car|fulcrum'''.split('|'))
# In WordNet 3.0 the noun synset for frog also includes toad. Explicit naming
# in a common phrase is stronger than the merged biological grouping.
def expand(n,items,cand):
    whitelist=approved_heads()
    accepted={}
    for w,r in cand.items():
        i=r['id']
        if w in headexceptions:continue
        approved=w in whitelist[i]
        if i==450 and w in ('pace car','subcompact car','touring car','secondhand car','used car'):approved=True
        if i==861 and w=='yellow iris':approved=True
        if i==886 and w.endswith(' orange tree'):approved=True
        if i==159 and w=='sauropod dinosaur':approved=True
        if not approved and (not r['ending'] or i in headless):continue
        if i==105 and w.endswith(' toad'):
            r={**r,'id':551,'rootOverride':105}
        if r['id']==64 and w.endswith(' bird') and w.split()[0].endswith('form'):continue
        tag='reviewed_sense' if approved else 'head_agreement'
        accepted[w]={**r,'source':tag,'base':w}
    return accepted

def extend_plurals(n,items,extra):
    pool={**items,**extra}
    result={}
    endings=('bird','duck','owl','dog','fox','bear','cat','rabbit','beetle','ant','butterfly','bat','whale','shark','snake','frog','toad','monkey','spider','pigeon','train','bus','boat','ship','car','sled','skate','rod','dress','bed','chair','table','lamp','coat','camera','trumpet','telescope','book','tent','house','pie','cookie','sandwich','burrito','pizza','tree','palm','pine','orchid','oak','rose','fern','tulip','poppy','sunflower','aster','cactus','willow','lily','iris','thistle','birch','bicycle','plane','airplane','jet','crocus','dove','deer','eagle','sheep','tortoise','turtle','elephant','gorilla','hamster','fly','lizard','eagle','snail','mammoth','penguin','flute','goose','donut','doughnut','crab','poodle','pig','kangaroo','swan','bee','snail','rat','finch','horse','squirrel','hedgehog','marmot','hyena','cow','monkey','cheetah','woodpecker')
    for w,r in extra.items():
        if w.split()[-1] not in endings:continue
        p=plural(w)
        if not p or p in pool or p in n.first or p in result or not grammar(p):continue
        if p in old['words'] and (p not in candidates or candidates[p][0]!=r['id']):continue
        result[p]={**r,'term':p,'old':p in candidates,'source':'inflected_sense'}
    return result

def evaluate(d):
    qa=json.loads(QA.read_bytes())
    correct=sum(d.get(w)==i for w,i in qa['positive'].items())
    misses={w:dict(expected=i,predicted=d.get(w)) for w,i in qa['positive'].items() if d.get(w)!=i}
    false={w:d[w] for w in qa['negative'] if w in d}
    oldMatch=[w for w in d if w in candidates and candidates[w][0]==d[w]]
    return dict(terms=len(d),targets=len(set(d.values())),canonical=sum(d.get(r['prompt'])==r['id'] for r in rows),approved=sum(d.get(w)==i for w,i in approved.items()),
      positiveTotal=len(qa['positive']),positiveCorrect=correct,misses=misses,negativeTotal=len(qa['negative']),falsePositive=false,
      oldExact=len(oldMatch),oldChanged=sum(w in candidates and candidates[w][0]!=i for w,i in d.items()),
      oldMissing=len(d)-sum(w in candidates for w in d),auditTargets=len(observed),auditReproduced=sum(d.get(w) in choices for w,choices in observed.items()),
      auditMiss={w:list(choices) for w,choices in observed.items() if d.get(w) not in choices},
      lengths=dict(Counter(len(w.split()) for w in d)),maxChars=max(map(len,d)))
def main():
    items,conflicts=direct()
    strict=dict(json.loads((OUT/'ordered.json').read_bytes()))
    assert strict=={w:r['id'] for w,r in items.items()}
    assert list(strict)==[r['term'] for r in sorted(items.values(),key=priority)]
    n=Nouns()
    cand,refused=proposals(n,items)
    extra=expand(n,items,cand)
    inflected=extend_plurals(n,items,extra)
    queue=sorted([*extra.values(),*inflected.values()],key=lambda r:(r['source']=='inflected_sense',r['depth']>1,not r['old'],r['depth'],len(r['term']),r['term']))
    extras={r['term']:r['id'] for r in queue}
    assert not set(extras).intersection(strict)
    allterms={**strict,**extras}
    assert all(grammar(w) and 0<=i<1091 for w,i in allterms.items())
    stream('out/rows.jsonl',[*lines(OUT/'strict.jsonl'),*queue])
    stream('out/refused.jsonl',refused)
    write('out/inferred.json',extras)
    write('out/aliases.json',allterms)
    write('out/extended.json',list(allterms.items()))
    summary=dict(sources=files,rawCandidates=len(candidates),rawRanks=Counter(k for i,k in candidates.values()),oldApproved=len(approved),earlierAudit=len(observed),
      strict=evaluate(strict),extended=evaluate(allterms),origins=Counter(r['origin'] for r in items.values()),
      changes=Counter(r[-1] for r in conflicts),proposed=len(cand),rejectedCollisions=len(refused),inferred=Counter(r['source'] for r in queue),
      addedNounFamilies=len(set(extras.values())),addedFirstSenseTerms=len(extra),addedInflections=len(inflected),domains=Counter(r['domain'] for r in queue),depths=Counter(r['depth'] for r in queue),
      ordered=digest(OUT/'ordered.json'),extendedOrder=digest(OUT/'extended.json'))
    write('out/results.json',summary)
    print(json.dumps(summary,indent=1))
if __name__=='__main__':main()
