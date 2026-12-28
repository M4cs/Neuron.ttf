"""Make a bounded second cohort focused on categories the pilot confused.
Only uses an existing license-filtered CC0 catalog. In particular no new
held-out comparisons influence ranking within a class. Never re-read old photos.
"""
from gather import *
LIMITS=dict(cat=450,dog=900,bird=850,car=1100,ship=410,train=430,butterfly=460)
def focus():
    used=set()
    for name in ['batch1','outdoors']:
        used.update(x[1] for x in load(ROOT/'runs'/name/'progress.jsonl'))
    choices=[]
    outdoor={r['record'] for r in load(ROOT/'outdoors.jsonl')}
    for k,rows in plan('commons').items():
        if k not in LIMITS:continue
        preferred=[]
        for r in rows:
            if r['record'] in used:continue
            s=r['caption'].lower()
            if re.search(r'\b(body part|skeleton|statue|pinned|relic|specimen|ruler|measurement|ornament|toy|doll|dead|textile|sculpture|logo|embroidery|stuffed|sick|artwork|advertisement|museum|video game|graffiti|explosion|mannequin|interior|tombstone|rescue|wreck|abandoned|old photograph|vintage photograph|drawing|billboard|model car|military|air force|warship|exhibit|carriage of a train|windshield|mural)\b',s):continue
            if k=='bird' and r['record'] not in outdoor:continue
            if k in ('cat','dog') and re.search(r'\b(cats|puppies|kittens|dogs|prarie|prairie dog|catfish|big cat|bobcat|animals?|several|two|three|four)\b',s):continue
            if k=='butterfly' and not re.search(r'\b(flower|wing|leaves|wings|branch|perched|leaf|flying|sitting|nectar|plant|bush)\b',s):continue
            if k=='car' and not re.search(r'\b(car|sports car|automobile|sedan)\b (?:is )?(?:parked|stopped|driving|on|moving|in front|sitting|standing|next to|with)',s):continue
            if k=='train' and not re.search(r'\b(locomotive|train)\b (?:is )?(?:on |moving|crossing|travelling|stopped|coming|going|passing|traveling|running|pulling|coming|approaching|parked)',s):continue
            if k=='ship' and not re.search(r'\b(sailing|ocean|waves|ship is|sailboat|yacht|water|harbor|harbour|lake|sea|boat is)\b',s):continue
            preferred.append(r)
        print(k,len(preferred),min(LIMITS[k],len(preferred)),flush=True)
        choices.extend(preferred[:LIMITS[k]])
    assert len(choices)==len({r['record'] for r in choices})
    data=''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in choices)
    d=ROOT/'priority.jsonl'
    if d.exists():assert data==d.read_text('utf8')
    else:d.write_text(data,'utf8',newline='\n')
    print(len(choices),'catalog digest',sha(data.encode()),'free GiB',int(shutil.disk_usage(ROOT).free/2**30))
if __name__=='__main__':focus()
