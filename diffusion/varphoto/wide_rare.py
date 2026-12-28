"""Bounded follow-up on poorly represented classes. Revisit size-only exclusions."""
from wide_source import *
def roster(suffix,count,limit,keys):
    d=STORE/'broad'/suffix
    s=g.load(d/f'selection-{count}.jsonl')
    choices={r['record']:r for r in s}
    status=g.load(d/f'runs/wide-{count}/progress.jsonl')
    assert len(status)>=limit
    result=[]
    for why,record,k in status[:limit]:
        if why!='size' or k not in keys:continue
        r=choices[record]
        assert r['tag']==k and r['source']=='Wikimedia Commons' and r['license']==g.LICENSE
        result.append(r)
    return result
def run(n=72,fetch=False):
    keys='bear deer elephant fox lion tiger zebra giraffe rabbit monkey squirrel balloon volcano iceberg pizza cake'.split()
    rows=roster('base',360,4007,keys)+roster('extra',250,2400,keys)
    assert len(set(r['md5'] for r in rows))==len(rows)
    print('Larger files queued',collections.Counter(r['tag'] for r in rows),flush=True)
    if fetch:
        d=STORE/'broad'/'rare'
        assert shutil.disk_usage(STORE).free>15*2**30 and d.resolve()==d
        d.mkdir(exist_ok=True)
        p=d/'selection.jsonl'
        b=''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows).encode()
        if p.exists():assert p.read_bytes()==b
        else:p.write_bytes(b)
        shutil.copyfile(META/'CDLA-Permissive-2.0.txt',d/'LICENSE-Metadata.txt')
        g.ROOT=d;g.LABELS=keys
        g.run(p.stem,f'wide-{n}',n,1.85,4,5.4,None)
if __name__=='__main__':run(fetch='--fetch' in sys.argv)
