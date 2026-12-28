"""Compare unscreened offline pet samples to the exact aligned TRAIN contributors."""
from petcal import *
def stats(items,name,threshold,review):
    x=[r[name]if name else r for r in items]
    branch=[r['registered'] for r in x];rgb=[r['rgb']for r in x]
    return dict(n=len(branch),exact=sum(r['rmse']==0 for r in rgb),
        raw=dist([r['rmse']for r in rgb]),
        rawAtMost={str(i):sum(r['rmse']<=i for r in rgb)for i in [5,10,15,20]},
        calibrated=sum(r['score']>=threshold for r in branch),review=sum(r['score']>=review for r in branch),
        scores=dist([r['score']for r in branch]),colorAdjusted=dist([r['colorRMSE']for r in branch]),
        affine=dist([r['affineScore']for r in branch]),differentSources=len(set(r['slot']for r in branch)),
        sameCategory=sum(a['category']==b['category']for a,b in zip(items,branch)),
        reflected=sum(r['flip']for r in branch),contributingWinners=sum(r['usable']for r in branch))
def loadcal(run):
    root=TARGET/label(run)
    cal=read(root/'calibration.json')
    assert digest(root/'audit.json')==cal['audit']and digest(root/'probes.jsonl')==cal['probes']
    assert digest(HERE/'petmatch.py')==cal['method']and digest(HERE/'petcal.py')==cal['script']
    audit=read(root/'audit.json');code=audit['dataset']
    data,rows=loadpets(code)
    assert audit['inputs']==digest(PET/code/'inputs.json')and audit['raw']==sha(data)
    assert rows==items(root/'sources.jsonl')
    c=items(root/'probes.jsonl')
    groups=[{rows[r['reference']]['group']for r in c if r['fold']==f}for f in ['tune','eval']]
    assert not groups[0]&groups[1]
    return root,cal,data,rows
def panel(dst,selected,frames,rows,data):
    records=[];rgb=[]
    def source(match):
        x=data[match['slot']]
        return x[:,::-1]if match['flip']else x
    for name,row in selected:
        q=frames[row['query']]
        raw=row['rgb'];reg=row['registered']
        x=source(reg)
        fit=thumbnail(x,reg)
        assert row['hash']==sha(q)
        assert abs(float(np.mean((source(raw).astype('f8')-q)**2)**.5)-raw['rmse'])<1e-8
        rgb.append(np.stack([q,source(raw),x,fit]))
        records.append(dict(name=name,query=row['query'],category=row['category'],score=reg['score'],
            rawRMSE=raw['rmse'],registeredRMSE=reg['colorRMSE'],raw=raw,matched=reg,kind=row.get('kind','generated')))
    np.stack(rgb).tofile(dst/'sheet.rgb')
    put(dst/'sheet.json',dict(rgb=digest(dst/'sheet.rgb'),rows=records))
    used=sorted({v[k]['slot']for v in records for k in ['raw','matched']})
    save(dst/'sheet-credits.jsonl',[rows[i]for i in used])
def controls(run):
    d,cal,data,rows=loadcal(run)
    if (d/'sheet.json').exists():raise FileExistsError(d)
    q,t=probes(data,rows)
    r=items(d/'probes.jsonl')
    selected=[]
    for k in ['mirror','exposure','crop','rotation','teacher','soft','warp','blend','leaveGroupOut']:
        candidates=[x for x in r if x['fold']=='eval'and x['kind']==k]
        isnegative=k in ('leaveGroupOut','blend')
        m=(max if isnegative else min)(candidates,key=lambda z:z['registered']['score'])
        selected.append((k,m))
    panel(d,selected,q,rows,data)
def evaluate(run,source,tag):
    begin=time.monotonic()
    root,cal,data,rows=loadcal(run)
    dst=root/label(tag)
    if dst.exists():raise FileExistsError(dst)
    path=Path(source)
    if not path.is_absolute():path=PET/path
    path=path.resolve(strict=True)
    assert path.is_relative_to(ROOT.resolve())and path.suffix=='.npy'
    arr=np.load(path,mmap_mode='r',allow_pickle=False)
    assert arr.ndim==5 and arr.shape[0]==2 and arr.shape[2:]==(64,96,3)and arr.dtype==np.uint8
    assert 1<=arr.shape[1]<=128
    frames=np.ascontiguousarray(arr.reshape(-1,64,96,3))
    record=dict(source=path.relative_to(ROOT).as_posix(),pixels=sha(frames),shape=list(arr.shape),calibration=digest(root/'calibration.json'))
    meta=path.parent/'input.json';score=path.parent/'score.json'
    if meta.exists():
        m=read(meta)
        assert list(m['labels'])==list(CLASSES)and len(m['ids'])==arr.shape[1]
        record.update(inputs=digest(meta),teacher=m.get('sha'))
    else:m=dict(ids=list(range(arr.shape[1])))
    if score.exists():assert read(score)['pixel']==sha(frames)
    threshold=cal['threshold'];review=max(.67,cal['tuneNegative']['max']+.03)
    checks=[dict(category=t,query=i*arr.shape[1]+j,index=j,seed=m['ids'][j])for i,t in enumerate(CLASSES)for j in range(arr.shape[1])]
    lookup(data,rows,frames,checks)
    record.update(threshold=threshold,review=review,unique=len({r['hash']for r in checks}),sets={})
    for category in [*CLASSES,'all']:
        sub=[x for x in checks if category=='all'or x['category']==category]
        record['sets'][category]={k:stats(sub,k if k!='all'else None,threshold,review)for k in ['all','usable','other']}
    for row in checks:
        a=row['registered'];row.update(flag=a['score']>=threshold,review=a['score']>=review)
    dst.mkdir()
    save(dst/'neighbors.jsonl',checks)
    record['records']=digest(dst/'neighbors.jsonl')
    for c in [*CREDIT,'TF-FLOWERS-CREDITS.txt','COMMONS-CREDITS.txt']:
        for d in (root,path.parent,path.parent.parent):
            if (d/c).exists():shutil.copyfile(d/c,dst/c);break
    chosen=[]
    for key in CLASSES:
        rs=[x for x in checks if x['category']==key]
        closest=sorted(rs,key=lambda z:-z['registered']['score'])
        chosen.extend([('Top similarity',closest[0]),('Second',closest[1 if len(closest)>1 else 0]),
                       ('Median',closest[len(closest)//2]),('Closest RGB',min(rs,key=lambda z:z['rgb']['rmse']))])
    panel(dst,chosen,frames,rows,data)
    record['elapsed']=time.monotonic()-begin
    put(dst/'summary.json',record)
    print(tag,'exact, flags, reviews, max, raw RGB min',flush=True)
    for key,r in record['sets'].items():
        v=r['all']
        print(key,v['exact'],v['calibrated'],v['review'],v['scores']['max'],v['raw']['min'],flush=True)
    print('Completed',round(record['elapsed'],1),'seconds',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('run',type=label)
    p.add_argument('frames',nargs='?')
    p.add_argument('tag',nargs='?',type=label)
    a=p.parse_args()
    if a.frames and a.tag:evaluate(a.run,a.frames,a.tag)
    elif not a.frames and not a.tag:controls(a.run)
    else:p.error('Supply both input and output or neither')
