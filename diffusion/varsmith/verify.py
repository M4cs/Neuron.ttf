"""Offline audit of this specific snapshot. Does not resolve or fetch photo URLs."""
from pathlib import Path
from urllib.parse import urlsplit,parse_qs
import json,csv,sys
from fetch import ROOT,LEDGER,used,order,index,expansion,hashbytes,save,dumps,sizes,UNITS

def load(key):
    return [json.loads(b) for b in (ROOT/(key+'.jsonl')).read_bytes().splitlines()]
def read(key):return json.loads((ROOT/key).read_bytes())
def evidence():
    sel=read('sample-plan.json')
    assert sel['selected']==order('nzp')+order('nasm')[:16]
    assert len(sel['selected'])==272 and used()==2_986_714
    requests=load('transfers')
    assert len(requests)==274
    files=set()
    for unit in UNITS:
        assert len(index(unit))==len(sizes(unit))==256
        files.update([unit+'-index.txt',unit+'-listing.xml'])
    for req in requests:
        path=req['path']
        assert path.startswith('/metadata/edan/') or path.startswith('/?list-type=2&prefix=metadata%2Fedan%2F')
        if path.startswith('/metadata/'):
            name=path[len('/metadata/edan/'):]
            assert name[:-4] in sel['selected'] and name.endswith('.txt')
        else:name=path.split('%2F')[2]+'-listing.xml'
        assert hashbytes((ROOT/name).read_bytes())==req['sha256']
        files.add(name)
    assert len(files)==276 and sum((ROOT/n).stat().st_size for n in files)==used()
    raw={}
    for key in sel['selected']:
        raw[key+'.txt']=list(map(json.loads,expansion((ROOT/(key+'.txt')).read_bytes()).splitlines()))
    stats=read('summary.json')
    expected={'nzp':(1061,1018,895,759),'nasm':(400,358,0,0)}
    for unit in UNITS:
        rows=load(unit+'-media');links=load(unit+'-linked')
        assert len(set(r['mediaId'] for r in rows))==len(rows)
        assert (len(rows),len(links),sum(r['named'] for r in links),sum(r['namedLandscape'] for r in links))==expected[unit]
        keys={r['mediaId'] for r in links}
        for r in rows:
            src=raw[r['metadataSource'].split('/metadata/edan/')[1]][r['metadataLine']-1]
            meta=src['content']['descriptiveNonRepeating']
            assert meta['record_ID']==r['recordId']
            assert src['title']==r['title']
            credits=[e['content'] for e in src['content']['freetext'].get('objectRights',[]) if e['label']=='Credit Line']
            assert ' | '.join(credits)==r['photoCredit']
            media=next(m for m in meta['online_media']['media'] if m['idsId']==r['mediaId'])
            assert media['type']=='Images' and media['usage']['access']==r['license']=='CC0'
            if r['mediaId'] in keys:
                assert '404' not in r['title'] and '503' not in r['title']
                u=urlsplit(r['jpeg'])
                assert u.scheme=='https' and u.netloc=='ids.si.edu' and u.path=='/ids/download'
                assert parse_qs(u.query)=={'id':[r['mediaId']+'.jpg']}
                assert any(k['url']==r['jpeg'] and k.get('width',0)==r['width']>=192 and
                           k.get('height',0)==r['height']>=128 for k in media['resources'])
        assert stats[unit]['stats']['cc0']==len(rows)
        assert stats[unit]['stats']['linked']==len(links)
    zoo=load('zoo-named')
    assert len(load('red-pandas'))==7 and all(r['namedLandscape'] for r in load('red-pandas'))
    assert len({r['contributorGroup'] for r in zoo})==45
    assert len({r['mediaId'] for r in load('zoo-reduced')})==323
    assert len(load('aircraft-candidates'))==19
    with (ROOT/'credits.csv').open(encoding='utf8') as f:assert len(list(csv.DictReader(f)))==1376
    assert all(r['subject']!='elephant' for r in zoo if 'shrew' in r['title'].lower())
    assert all(r['subject']!='lion' for r in zoo if 'sea lion' in r['title'].lower())
    outputs=['sample-plan.json','transfers.jsonl','summary.json','credits.csv','counts.csv',
             'zoo-named.jsonl','zoo-reduced.jsonl','aircraft-candidates.jsonl','red-pandas.jsonl']
    outputs.extend(u+'-'+k+'.jsonl' for u in UNITS for k in ('records','media','linked'))
    return dict(bytes=used(),shards=sel['selected'],source={n:hashbytes((ROOT/n).read_bytes()) for n in sorted(files)},
            outputs={n:hashbytes((ROOT/n).read_bytes()) for n in outputs},
            programs={n:hashbytes((Path(__file__).parent/n).read_bytes()) for n in ('fetch.py','classify.py','catalog.py','verify.py')})
if __name__=='__main__':
    v=evidence()
    target=ROOT/'evidence.json'
    if '--seal' in sys.argv:
        if target.exists():raise FileExistsError('The existing inventory is already sealed.')
        save(target,dumps(v))
    assert v==read('evidence.json')
    print('Verified',len(v['source']),'metadata inputs,',len(v['outputs']),'derived files,',len(v['programs']),'programs and',v['bytes'],'received bytes.')
