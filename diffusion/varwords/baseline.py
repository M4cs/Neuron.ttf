"""Shape only the released Ultra parser for a cross-check of lexical claims."""
from source import *
import sys
sys.path.insert(0,str(DATA/'legacycoverage'))
from actual import Release

def run():
    parser=Release('hd',False)
    output=HOME/'out'
    trial=lines(output/'rows.jsonl')
    assert len(trial)==len(json.loads((output/'aliases.json').read_bytes()))
    summary={};changes=[]
    for r in trial:
        term,i=r['term'],r['id'];kind='extended' if r['origin']=='wordnet' else 'strict'
        route=parser.parse(term+' 0107')
        target=rows[i]['sourceId']
        assert route[:2]==[1,7]
        prior=candidates.get(term)
        status='old_exact' if prior and prior[0]==i else 'old_other' if prior else 'not_declared'
        state='exact' if route==[1,7,0,target]+[0]*10 else 'plus_modifiers' if route[3]==target else 'other_or_partial' if route[3] else 'blank'
        for mark in (kind,kind+'/'+status,'all'):
            hist=summary.setdefault(mark,collections.Counter());hist['n']+=1;hist[state]+=1
        if state!='exact':changes.append([term,i,route[3],status,state])
    qa=json.loads(QA.read_bytes())
    neg=dict()
    for w in qa['negative']:
        q=parser.parse(w+' 0107')
        if q[3]:neg[w]=old['objects'][q[3]-1]
    report=dict(parser=digest(VOC.parent/'Parser.ttf'),model=digest(VOC.parent/'Parser.json'),terms=digest(output/'aliases.json'),counts=summary,
                negativeKeysProducingLegacyObjects=len(neg),negativeKeys=len(qa['negative']),negativeRoutes=neg)
    write('out/legacy.json',report)
    stream('out/legacy-changes.jsonl',changes)
    print(json.dumps(report,indent=1))
if __name__=='__main__':run()
