"""Co-located strip retrieval and balanced, leave-one-out response controls."""
from nearest import *
def crops(target,teacher,info):
    train,T=photos();book,B=teachers(teacher,info)
    meta,frames=merged(target);records=rows(target/'neighbors.jsonl')
    probes=[frames]
    probes.append(np.stack([B[r['teacherRef']] if r['set']=='teacherControl' else T[r['trainRef']]for r in records[len(frames):]]))
    queries=np.concatenate(probes)
    assert len(records)==len(queries) and all(r['query']==j for j,r in enumerate(records))
    block=rows(target/'grid.jsonl')[0]['choices']
    nr=len(block['states'])
    assert 96%nr==0
    width=96//nr
    samples=[dict(query=j,set=r['set'],category=r['category'],teacher=[],photo=[],mean=[])for j,r in enumerate(records)]
    means=B.reshape(-1,info['teacher']['copies'],64,96,3).mean(1,dtype='f4')
    labels=info['teacher']['classes'];copies=info['teacher']['copies']
    owners=np.asarray([r['owner'] for r in train]);tic=time.monotonic()
    for pos in range(nr):
        stripe=slice(pos*width,(pos+1)*width)
        Y=np.ascontiguousarray(queries[:,:,stripe]).reshape(len(queries),-1)
        for name,ref in [('teacher',B),('photo',T)]:
            X=np.ascontiguousarray(ref[:,:,stripe],dtype='f4').reshape(len(ref),-1)
            norm=np.einsum('ij,ij->i',X,X)
            for j in range(0,len(queries),96):
                D=norm-2*(Y[j:j+96]@X.T)
                for k,d in enumerate(D):
                    r=records[j+k]
                    if name=='teacher' and r['set']=='teacherControl':d[r['teacherRef']]=np.inf
                    if name=='photo' and r['set']=='photoControl':d[owners==r['owner']]=np.inf
                    i=int(d.argmin());same=bool(i==r[name]['slot'])
                    item=dict(slot=i,rmse=rmse(Y[j+k],X[i]),sameFullWinner=same)
                    if name=='teacher' and 'group'in r:
                        item['sameMode']=bool(book[i]['classId']==r['classId']and book[i]['group']==r['group'])
                        z=means[r['group']*len(labels)+r['classId'],:,stripe].ravel()
                        if 'teacherRef'in r:z=(z*copies-Y[j+k])/(copies-1)
                        samples[j+k]['mean'].append(rmse(Y[j+k],z))
                    samples[j+k][name].append(item)
        print(pos+1,'/',nr,round(time.monotonic()-tic,2),'s',flush=True)
    for r,q in zip(records,samples):
        for name in ['teacher','photo']:
            v=q[name]
            score=float(np.sqrt(np.mean([d['rmse']**2 for d in v])))
            q[name+'Summary']=dict(distinct=len({u['slot']for u in v}),stripRMSE=score,
                    reductionPct=100*(1-score/r[name]['rmse']),
                    sameWinner=sum(d['sameFullWinner']for d in v)/nr)
    groups={}
    for kind in sorted({q['set']for q in samples}):
        s=[q for q in samples if q['set']==kind]
        groups[kind]={}
        for k in ['photo','teacher']:
            d={m:stats([v[k+'Summary'][m]for v in s])for m in s[0][k+'Summary']}
            parts=[part for r in s for part in r[k]]
            d['allStrips']=stats([a['rmse']for a in parts])
            d['comparisons']=len(parts)
            if 'sameMode' in parts[0]:
                d['sameMode']=sum(a['sameMode']for a in parts)
                d['closerToModeMean']=sum(m<a['rmse']for r in s for a,m in zip(r[k],r['mean']))
            groups[kind][k]=d
    lines(target/'strips.jsonl',samples)
    save(target/'strips.json',dict(strips=nr,width=width,groups=groups,
       method='Each vertical RGB strip at the same horizontal position, exhaustive nearest candidate and self exclusions identical to full-frame retrieval. Regions overlap in latent space. Nearest IDs are similarity evidence only.'))
    for k,g in groups.items():
        d=g['teacher']
        print(k,round(d['distinct']['mean'],3),'distinct response winners',round(d['reductionPct']['median'],3),'% RMSE advantage',d.get('sameMode'),d.get('closerToModeMean'),'of',d['comparisons'],flush=True)
if __name__=='__main__':
    target,model,teacher,info=dirs(options(__doc__).parse_args())
    crops(target,teacher,info)
