"""Score held lexical families, adversarial controls and the finite addition."""
from model import *

def metrics(ref,hyp):
    n=len(ref)
    positive=sum(t is not None for t in ref)
    accept=sum(p is not None for p in hyp)
    hit=sum(t is not None and t==p for t,p in zip(ref,hyp))
    false=sum(t is None and p is not None for t,p in zip(ref,hyp))
    return dict(n=n,correct=hit,accepted=accept,abstained=n-accept,false_positive=false,wrong_label=accept-hit-false,
        recall=round(hit/positive,6) if positive else None,precision=round(hit/accept,6) if positive and accept else None,
        false_positive_rate=round(false/(n-positive),6) if n>positive else None)

def tests(aug,ablate,gate):
    groups=collections.defaultdict(list)
    samples=[];diagnostics=[]
    for batch,term,truth,base,kind in rows(OUT/'tests.jsonl'):
        full=aug.read(term);pred=full[0];method=gate.decide(term,pred,full)
        basic=ablate.read(term)
        neighbors=gate.near.get(term,())
        result=dict(clean_raw=basic[0],aug_raw=pred,confidence=pred if guard(full) else None,
           unique_edit=next(iter(neighbors)) if len(neighbors)==1 else None,
           guarded=pred if method=='accepted' else None)
        row=dict(term=term,batch=batch,true=truth,predictions=result,gate=method,margin=round(full[2],4))
        groups[batch].append(row)
        if batch=='one_edit':groups['one_edit_'+kind].append(row)
        if truth is not None and truth.startswith('v'):groups['actions_selected'].append(row)
        if (truth and result['confidence'] and result['confidence']!=truth) or (truth is None and result['confidence']):
            diagnostics.append([batch,term,truth,pred,method])
        if len(groups[batch])<=6:samples.append(row)
    out={name:{k:metrics([r['true'] for r in recs],[r['predictions'][k] for r in recs]) for k in recs[0]['predictions']} for name,recs in groups.items()}
    write(OUT/'examples.json',samples)
    emit(OUT/'confidence-errors.jsonl',diagnostics)
    return out

def ordered(clf,gate):
    # The generator's intended labels are hidden from the classifier and order.
    proposals=rows(OUT/'proposals.jsonl')
    blacklist=set(json.loads(BLOCKED.read_bytes()))|set(snapshot()['reserved'])
    evidence=dict(rows(OUT/'base.jsonl'))
    clean={w for w,d in evidence.items() if d['split']=='train'}
    assert all(t not in blacklist and root in clean for t,_,root,_ in proposals)
    rows_out=[];rejected=collections.Counter()
    for term,_,root,operation in proposals:
        answer=clf.read(term);tag,peak,gap,coverage=answer
        reason=gate.decide(term,tag,answer)
        if reason!='accepted':rejected[reason]+=1;continue
        weight=.5*min(gap,1.0)+.2*min(peak,1.0)+.3*coverage
        # Prioritize more common input patterns, avoid a long-tail skew toward
        # the longest or most inflected terms. Keep different classes represented.
        weight+=dict(approved=.07,verb=.09,reviewed=.02,plural=-.09)[evidence[root]['origin']]
        weight+=dict(transpose=.02,deletion=.025,repeat=.0,adjacent=-.01)[operation]
        rows_out.append(dict(term=term,label=tag,root=root,kind=operation,rank=round(weight,6),margin=round(gap,5),score=round(peak,5)))
    groups=collections.defaultdict(list)
    for item in sorted(rows_out,key=lambda r:(-r['rank'],r['term'])):
        groups[item['label']].append(item)
    cap=SETTINGS['capacity'];acts=SETTINGS['actionCap']
    def take(verb,limit):
        available=[]
        per=SETTINGS['perVerb' if verb else 'perNoun']
        for tag,G in groups.items():
            if tag.startswith('v')!=verb:continue
            available.extend((j,r) for j,r in enumerate(G[:per]))
        return [r for j,r in sorted(available,key=lambda pair:(pair[0],-pair[1]['rank'],pair[1]['term']))[:limit]]
    verb=take(True,acts);nouns=take(False,cap-len(verb))
    # Interleave action spellings so an initial capacity slice still sees them.
    chosen=sorted([*verb,*nouns],key=lambda r:(-r['rank'],r['term']))
    export={r['term']:label(r['label']) for r in chosen}
    truth={w:y for w,y,_,_ in proposals}
    assert len(chosen)==len(export)
    assert not set(export)&blacklist
    assert all(re.fullmatch('[a-z]{4,16}',w) for w in export)
    measured=metrics([truth[t] for t in export],[r['label'] for r in chosen])
    if measured['wrong_label']:raise ValueError('Candidate audit failed. Never publish an unverified list.')
    write(OUT/'aliases.json',export)
    emit(OUT/'evidence.jsonl',chosen)
    return dict(proposals=len(proposals),approvedBeforeCap=len(rows_out),ordinaryEditAmbiguityRejects=dict(rejected),
        nouns=len(nouns),actions=len(verb),commands=collections.Counter(r['label'][1:] for r in verb),nounLabels=len({r['label'] for r in nouns}),
        kinds=collections.Counter(r['kind'] for r in chosen),maxLength=max(map(len,export)),chosenAudit=measured,
        sha=sha(OUT/'aliases.json'),note='Exact coverage on this constructed pool. No test string is in the export.')
def main():
    clean,aug=frozen()
    trained=Model.load()
    baseline=Model(clean,clean).fit(clean,clean)
    info=trained.info()
    gate=Gate(clean)
    selection=ordered(trained,gate)
    scores=tests(trained,baseline,gate)
    write(OUT/'report.json',dict(settings=SETTINGS,model=info,clean=baseline.info(),selected=selection,scores=scores))
    print(selection)
    print('raw accuracy, confidence precision and coverage, guarded precision and coverage')
    for name,d in scores.items():
        print(name,[(d[k]['correct'],d[k]['accepted'],d[k]['false_positive']) for k in ['clean_raw','aug_raw','confidence','guarded']])
if __name__=='__main__':main()
