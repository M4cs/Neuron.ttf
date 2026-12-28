"""Verification without rendering or reading source images. Check result provenance and integrity."""
from origin import *
def check(target,model,teacher,info):
    files=['inputs.json','LICENSE.txt','SHEET-CREDITS.txt','pilot.json','pilot.npy','factorial.json','grid.jsonl','grid.npy','natural.jsonl','natural.npy','separate.jsonl',
           'neighbors.json','neighbors.jsonl','teacher-sources.jsonl','train-sources.jsonl','sheets.json',
           'regular.png','nearest-photo.png','nearest-teacher.png','structure.png','variation.png']
    a=read(target/'factorial.json')
    p=read(target/'pilot.json')
    t=read(target/'sheets.json')
    tr=rows(target/'train-sources.jsonl')
    source=read(HOME/'flowers'/'rows.json')
    assert len(tr)==3125 and [r for r in source if r['split']=='train']==tr
    assert {r['owner']for r in tr}.isdisjoint({r['owner']for r in source if r['split']!='train'})
    raw=(target/'LICENSE.txt').read_bytes()
    assert raw==(HOME/'flowers'/'LICENSE.txt').read_bytes()
    assert all(r['split']=='train' and r['credit'].encode()in raw for r in tr)
    comp=read(target/'inputs.json');assert comp['fontSha']==sha((model/'Latent.ttf').read_bytes())
    n=rows(target/'natural.jsonl');q=rows(target/'grid.jsonl')
    assert sha((target/'grid.jsonl').read_bytes())==a['recordHash']
    assert len(n)==a['dimensions'][0]*32 and len(q)==int(np.prod(a['dimensions'][:4]))
    records=rows(target/'neighbors.jsonl');b=rows(target/'teacher-sources.jsonl')
    assert len(b)==info['teacher']['queries']
    g=np.load(target/'grid.npy',mmap_mode='r',allow_pickle=False).reshape(-1,128,192,3)
    d=np.load(target/'natural.npy',mmap_mode='r',allow_pickle=False)
    assert len(g)==len(q) and len(d)==len(n)
    for i,r in enumerate(records):
        assert i==r['query']
        if i<len(q)+len(n):
            v=(q if i<len(q) else n)[r['slot']]
            assert r['pixelHash']==v['pixelHash'] and r['classId']==v['classId']
        if r['set']=='photoControl':assert tr[r['photo']['slot']]['owner']!=r['owner']
        if r['set']=='teacherControl':assert r['teacher']['slot']!=r['teacherRef']
        assert tr[r['photo']['slot']]['index']==r['photo']['index']
        assert r['teacher']['draw']==b[r['teacher']['slot']]['draw']
    for line in t['sets'].values():
        for s in line:
            img=(g if s['set']=='factorial' else d)[s['slot']]
            assert sha(img)==s['verified']['rgbSHA']
    assert len(t['credits'])==len(t['sets'])*a['dimensions'][0]*2
    for cell in t['credits']:
        assert cell['credit']==source[cell['index']]['credit']
        assert source[cell['index']]['split']=='train'
    assert a['nativeChecks']==sum(bool(v['nativeSteps']) for v in q)
    for v in a['factors'].values():assert abs(sum(v['nested'].values())-100)<1e-4
    if (target/'strips.json').is_file():files+=['strips.json','strips.jsonl']
    if (target/'routing.json').is_file():files.append('routing.json')
    if (target/'paired.json').is_file():
        paired=read(target/'paired.json')
        assert len(paired['witness'])==len(paired['seeds'])*a['dimensions'][0]*2
        assert paired['matchedText']==len(n)
        files+=['paired.json','paired.png']
    checks={}
    for name in files:
        file=target/name
        h=hashlib.sha256()
        with file.open('rb')as stream:
            while block:=stream.read(1024*1024):h.update(block)
        checks[name]=h.hexdigest()
    return dict(model=comp['model'],font=comp['fontSha'],cases=len(q),natural=len(n),uniqueGridRGB=len({sha(k)for k in g}),
       teacherCount=len(b),trainCount=len(tr),nativeGrid=a['nativeChecks'],nativeNatural=sum(bool(v['nativeSteps'])for v in n),
       nativePilot=p['nativeFrames'],nativeRetrieval=t['native'],files=checks)
def main():
    ap=options(__doc__);ap.add_argument('--write',action='store_true',help='Write a new checksum manifest if none exists.')
    a=ap.parse_args();args=dirs(a);p=args[0]/'verification.json'
    result=check(*args)
    if p.exists():assert read(p)==result,'Mismatched frozen output files'
    elif a.write:save(p,result)
    print({k:v for k,v in result.items()if k!='files'},len(result['files']),'verified files')
if __name__=='__main__':main()
