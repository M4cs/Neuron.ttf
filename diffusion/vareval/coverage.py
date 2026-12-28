"""Provenance check against frozen schema, domain and joint rows."""
from panel import *
from collections import Counter
def coverage():
    inputs=freeze()
    split=get(LAT/'detail/unibank/split.json')
    allrows=[]
    for family,study in [('cast','caststudy'),('overland','scenestudy')]:
        rows=HERE.parent/study/'out/rows.jsonl'
        ledger=split['index'][family]
        assert digest(rows.read_bytes())==ledger['labels']
        joint=set(ledger['train'])
        for i,b in enumerate(rows.open('rb')):
            row=json.loads(b)
            assert i==row['id']
            assert i not in joint or row['split']=='train'
            allrows.append((family,row['split']=='train',i in joint,[row[k] for k in ['actor','action','setting']]))
    counts={}
    for x in inputs['prompts']:
        q=[x['meaning'][k] for k in ['actor','action','setting']]
        result={'explicitlyReserved':x['tripleExcluded'],'triple':q}
        for k in (2,3):
            result['actorAction' if k==2 else 'actorActionSetting']=c={}
            for field,index in [('domainTrain',1),('jointTrain',2)]:
                tally=Counter(r[0] for r in allrows if r[index] and r[3][:k]==q[:k])
                c[field]=dict(cast=tally['cast'],overland=tally['overland'],total=sum(tally.values()))
        counts[x['name']]=result
    save(HERE/'exposure.json',dict(split=digest((LAT/'detail/unibank/split.json').read_bytes()),
        sourceRows=len(allrows),domainTrain=sum(r[1] for r in allrows),jointTrain=sum(r[2] for r in allrows),
        counts=counts))
    for name,r in counts.items():
        print(name,r['explicitlyReserved'],[(k,r[k]['domainTrain']['total'],r[k]['jointTrain']['total']) for k in ('actorAction','actorActionSetting')])
if __name__=='__main__':coverage()
