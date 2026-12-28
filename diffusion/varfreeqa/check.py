"""Validate hand-authored labels and freeze trial definitions before any model readout."""
import collections,hashlib,json,sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROWS=HERE.parent/'legacyteacher/out/rows.jsonl'
CANON={r['prompt']:(r['id'],r['name']) for r in map(json.loads,ROWS.read_bytes().splitlines())}
ACTORS=['robot','fox','toad','cat','owl','rabbit','red panda','wizard']
ACTIONS=['driving','riding','fishing','playing keys','playing guitar','reading','flying','eating','holding','pouring','painting']
WORLDS=['mountains','sea cliffs','cherry grove','cherry pond','pine lake','city','canal','harbor','deep space','autumn village','tokyo','underwater reef','floating citadel','pine mountain lake','rainy harbor']
OUTSIDE={'aardvark','astronaut','chaise longue','didgeridoo','escalator','hot tub','moth','orange','pangolin','penny farthing','platypus','snow globe','snow pile','space station','tunnel'}
def read(name):return json.loads((HERE/name).read_bytes())
def sha(path):return hashlib.sha256(path.read_bytes().replace(b'\r\n',b'\n')).hexdigest()
def encode(payload):return (json.dumps(payload,indent=2,sort_keys=True,ensure_ascii=True)+'\n').encode()
def check(held,cal,acc):
    assert len(CANON)==1091
    assert len(held)==200 and len(cal)==24
    assert len(set(v['text'] for v in held+cal))==224
    assert {r['text'].strip().lower() for r in held}&{r['text'].strip().lower() for r in cal}=={''}
    labels=set()
    for row in held+cal:
        assert set(row)=={'text','subjects','verb','place','other','type','negative'}
        assert isinstance(row['text'],str) and isinstance(row['negative'],bool)
        assert len(row['subjects'])<=2
        if row['negative']:
            assert not any(row[k] for k in ['subjects','verb','place','other'])
            assert row['type'].startswith('negative')
        else:assert row['subjects'] or row['place']
        assert all(isinstance(x,str) and x.strip()==x and x for x in row['subjects']+row['other'])
        labels.update(row['subjects'])
    assert labels-set(CANON)==OUTSIDE
    assert set(ACTORS)<=set(r['subjects'][0] for r in held if r['subjects'])
    assert set(ACTIONS)<=set(r['verb'] for r in held)
    assert set(WORLDS)<=set(r['place'] for r in held)
    for i in range(0,40,2):
        for k in ('subjects','verb','place'):assert held[i][k]==held[i+1][k]
    for key,item in acc.items():
        row=held[int(key)]
        assert not row['negative'] and item and set(item)<={'subjects','place','verb'}
        for j,alternatives in item.get('subjects',{}).items():
            assert row['subjects'][int(j)] not in alternatives and set(alternatives)<=set(CANON)
            labels.update(alternatives)
        for k in ('place','verb'):
            if k in item:assert row[k] is not None and row[k] not in item[k]
    pairs=[[i,i+1] for i in range(0,40,2)]
    def counts(records):
        pos=[r for r in records if not r['negative']]
        return dict(n=len(records),positive=len(pos),negative=len(records)-len(pos),
           longest=max(len(r['text']) for r in records),types=collections.Counter(r['type'] for r in records),
           subjectSlots=collections.Counter(len(r['subjects']) for r in pos),verbs=collections.Counter(r['verb'] or '-' for r in pos),
           worlds=collections.Counter(r['place'] or '-' for r in pos),leadSubjects=collections.Counter(r['subjects'][0] if r['subjects'] else '-' for r in pos),
           outsideSlots=sum(s in OUTSIDE for r in pos for s in r['subjects']),
           distinctSubjects=len(set(s for r in pos for s in r['subjects'])),
           distinctVerbs=len(set(r['verb'] for r in pos if r['verb'])),distinctPlaces=len(set(r['place'] for r in pos if r['place'])))
    return dict(schema=1,sha256={name:sha(HERE/name) for name in ['held.json','calibration.json','acceptable.json']},canonicalInput=sha(ROWS),
       actors=ACTORS,actionInventory=ACTIONS,worldInventory=WORLDS,pairedRows=pairs,approximateCases=len(acc),outsideSubjects=sorted(OUTSIDE),
       held=counts(held),calibration=counts(cal),labels={k:dict(id=CANON[k][0],name=CANON[k][1]) for k in sorted(labels-set(OUTSIDE))})
if __name__=='__main__':
    d=check(read('held.json'),read('calibration.json'),read('acceptable.json'))
    p=HERE/'freeze.json'
    if '--freeze' in sys.argv and not p.exists():p.write_bytes(encode(d))
    assert d==read('freeze.json') or json.loads(encode(d))==read('freeze.json')
    print('Verified',d['sha256'])
    for k in ['held','calibration']:
        print(k,{key:val for key,val in d[k].items() if not isinstance(val,dict) or key=='subjectSlots'})
