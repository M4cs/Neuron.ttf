"""Final conservative guard. No extra training labels, only conflict rejection."""
from model import *
from rank import metrics
import string

def ordinary_inflections():
    """Over-generate English forms strictly for vetoes, never as supported labels."""
    known=set()
    with zipfile.ZipFile(WN) as z:
        for typ in ['noun','verb','adj']:
            for row in z.read('wordnet/index.'+typ).decode('ascii').splitlines():
                if not row or row[0]==' ':continue
                w=row.split(' ',1)[0].lower()
                if not spaced(w) or len(w)<2 or len(w)>16:continue
                known.add(w)
                if typ in ['noun','verb']:
                    known.update([w+'s',w+'es'])
                    if w.endswith('y'):known.add(w[:-1]+'ies')
                    if w.endswith('f'):known.add(w[:-1]+'ves')
                    if w.endswith('fe'):known.add(w[:-2]+'ves')
                if typ in ['verb','adj']:
                    stems=[w]
                    if w.endswith('e'):stems.append(w[:-1])
                    if w.endswith('y'):stems.append(w[:-1]+'i')
                    if w.endswith('ie'):stems.append(w[:-2]+'y')
                    if w[-1] not in 'aeiouwxy' and w[-2] in 'aeiou':stems.append(w+w[-1])
                    for stem in stems:
                        for tail in (['ing','er','ers','ed','ly'] if typ=='verb' else ['er','est','ly','ness']):
                            known.add(stem+tail)
    return known

def edits(w):
    for i in range(len(w)):
        a=w[:i];b=w[i+1:]
        yield a+b
        if b:yield a+b[0]+w[i]+b[1:]
        for c in string.ascii_lowercase:
            if c!=w[i]:yield a+c+b
            yield a+c+w[i:]
    for c in string.ascii_lowercase:yield w+c

def main():
    model=Model.load()
    clean,_=frozen();gate=Gate(clean)
    ordinary=ordinary_inflections()
    strict={w:r['label'] for w,r in rows(OUT/'base.jsonl')}
    dictionary_terms=set(json.loads(BLOCKED.read_bytes()))|set(snapshot()['reserved'])
    protected=ordinary|dictionary_terms|gate.safety
    prior=json.loads((OUT/'aliases.json').read_bytes())
    proofs=[];counts=collections.Counter();pilot=collections.Counter()
    hazards=[];seen=set()
    def veto(term,tag,root,kind):
        if term in protected:return 'inflection'
        if len(term)<5:return 'short'
        if root[:1]!=term[:1]:return 'initial'
        if root.endswith('s') and term.endswith('s') and root[:-1] in strict and strict[root[:-1]]==tag:return 'plural'
        near={other for other in edits(term) if other in protected}
        if root not in near:raise AssertionError(root)
        if any(strict.get(u)!=tag for u in near):return 'competing_word'
        return None
    for term,_,root,kind in rows(OUT/'proposals.jsonl'):
        score=model.read(term);tag,peak,margin,coverage=score
        old=gate.decide(term,tag,score)
        if old!='accepted':
            counts['model_or_gate']+=1;continue
        issue=veto(term,tag,root,kind)
        if issue:
            if term in prior:
                pilot[issue]+=1
                if issue=='inflection':hazards.append([term,root])
            counts[issue]+=1;continue
        meta=dict(term=term,label=tag,root=root,operation=kind,margin=round(margin,6),score=round(peak,6))
        quality=.5*min(1.1,margin)+.30*min(1.1,peak)+.2*coverage
        if kind=='transpose':quality+=.08
        if kind=='deletion':quality+=.05
        if kind=='repeat' and term[-1]==term[-2]:quality-=.05
        proofs.append((quality,meta))
    # Round-robin semantic labels and spelling roots, then sort by evidence within the budget.
    by_label=collections.defaultdict(list);used=collections.Counter()
    for quality,row in sorted(proofs,key=lambda x:(-x[0],x[1]['term'])):
        tag=row['label'];base=row['root']
        if tag[0]=='n' and used[base]>=4:continue
        if tag[0]=='v' and used[base]>=6:continue
        used[base]+=1
        by_label[tag].append((quality,row))
    def choose(verb,n):
        pool=[(j,-quality,row['term'],row) for tag,ranked in by_label.items() if tag.startswith('v')==verb for j,(quality,row) in enumerate(ranked[:28 if verb else 4])]
        return [row for _,_,_,row in sorted(pool)[:n]]
    actions=choose(True,250)
    nouns=choose(False,2250-len(actions))
    selected=sorted(actions+nouns,key=lambda r:r['term'])
    target={r['term']:label(r['label']) for r in selected}
    assert 500<=len(target)<=3000
    assert not (set(target)&protected)
    assert not any(w in target for _,w,*_ in rows(OUT/'tests.jsonl'))
    # Post-selection validation is independent of assigned labels.
    proposed={w:y for w,y,*_ in rows(OUT/'proposals.jsonl')}
    audit=metrics([proposed[t] for t in target],[r['label'] for r in selected])
    assert audit['correct']==len(target)
    write(OUT/'strict.json',target)
    emit(OUT/'strict-evidence.jsonl',selected)
    summary=dict(sha=sha(OUT/'strict.json'),total=len(target),nouns=len(nouns),actions=len(actions),ordinaryExpanded=len(ordinary),
           validNounLabels=len({r['label'] for r in nouns}),keptBeforeCap=len(proofs),filters=counts,pilotFiltered=pilot,
           pilotInflectionConflicts=hazards,commands=collections.Counter(r['label'][1:] for r in actions),
           spellingOrigins=collections.Counter(r['operation'] for r in selected),proposalAgreement=audit,
           priorHeldOverlap=0,knownDictionaryOverlap=0,shortest=min(map(len,target)),longest=max(map(len,target)))
    write(OUT/'strict-report.json',summary)
    print(summary)
if __name__=='__main__':main()
