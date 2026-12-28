"""Known-correspondence positive probes and matched leave-group-out controls."""
from petmatch import *
CASES=['leaveGroupOut','exact','mirror','exposure','crop','rotation','warp','soft','teacher','blend']
POS=set(CASES[1:-1])
def distort(img,kind,v=1):
    x=img.astype('f4')
    if kind in ('exact','leaveGroupOut'):return img
    if kind=='mirror':return img[:,::-1].copy()
    if kind=='exposure':x=x*[.72,1.12,.87]+[32,9,22]
    elif kind=='crop':x=warped(x,transform(.79,-1*v,7*v,-5*v))*1.08+9
    elif kind=='rotation':
        M=transform(1.04,6.5*v,-4*v,3*v)
        M[0,0]*=1.045;M[1,1]/=1.045
        x=warped(x[:,::-1],M)*[.85,1.15,1.08]+[20,-7,2]
    elif kind=='warp':
        xy=transform(.93,-4*v,3*v,1*v)@grid(1)
        xy[0]+=1.8*np.sin(xy[1]*.126)
        xy[1]+=1.35*np.sin(xy[0]*.112+.5)
        x=resample(x,xy)[0].reshape(x.shape)*.88+16
    elif kind=='soft':
        x=gaussian_filter(x,(1.25,1.25,0))
        x=(x*.75+11)[:,::-1]
    else:raise ValueError(kind)
    return np.rint(x).clip(0,255).astype('u1')
def augment(x,seed):
    # Independent NumPy draw from the unit-strength non-identity branch of
    # varphoto/portrait.py. No checkpoint, optimizer, network or GPU involved.
    f=np.random.default_rng(402012+seed).uniform(-1,1,14)
    u,v=grid(1)[:2]/np.array([[48],[32]],'f4')
    sx=1+.145*f[0];sy=sx*(1+.065*f[1]);tw=.16*f[2]
    u=u*sx*np.sign(f[3]);v=v*sy
    xx=u*np.cos(tw)-v*np.sin(tw)/1.5+.14*f[4]+.018*f[6]*v**2
    yy=v*np.cos(tw)+u*np.sin(tw)*1.5+.14*f[5]+.025*f[7]*u**2
    z=resample(x.astype('f4'),np.stack([48*xx,32*yy]))[0]/127.5-1
    z=z+(z-z.mean(1,keepdims=True))*.16*f[9]
    z=z*(1+.12*f[10])+.09*f[11]
    return np.rint(127.5*z+127.5).clip(0,255).astype('u1').reshape(x.shape)
def probes(data,rows,per=12):
    cases=[];frames=[]
    for category in CLASSES:
        bank=sorted([r for r in rows if r['category']==category and r['usable']],key=lambda r:sha(('pet/screen1/'+r['group']).encode()))
        seen=set();chosen=[]
        for row in bank:
            if row['group']in seen:continue
            chosen.append(row);seen.add(row['group'])
            if len(chosen)==2*per:break
        assert len(chosen)==2*per,(category,len(chosen))
        for j,source in enumerate(chosen):
            x=data[source['slot']]
            for kind in CASES:
                row=dict(query=len(cases),kind=kind,category=category,reference=source['slot'],fold='tune'if j<per else'eval')
                if kind=='leaveGroupOut':row['exclude']=source['group']
                if kind=='blend':
                    donor=chosen[(j+1)%per+(j//per)*per]
                    row['second']=donor['slot']
                    y=((x.astype('u2')+data[donor['slot']]+1)//2).astype('u1')
                elif kind=='teacher':y=augment(x,source['slot'])
                else:y=distort(x,kind,1 if j%2 else-1)
                cases.append(row);frames.append(y)
    return np.stack(frames),cases

def totals(rows,threshold):
    score=[r['registered']['score']for r in rows]
    return dict(n=len(rows),detected=sum(v>=threshold for v in score),registered=dist(score),
        affineDetected=sum(r['registered']['affineScore']>=threshold for r in rows),topOriginal=sum(r['registered']['slot']==r.get('reference')for r in rows),
        detectedOriginal=sum(r['registered']['slot']==r.get('reference')and r['registered']['score']>=threshold for r in rows),
        rgbOriginal=sum(r['rgb']['slot']==r.get('reference')for r in rows),exact=sum(r['exact']for r in rows))
def run(dataset,tag):
    start=time.monotonic()
    out,data,rows=prepare(dataset,tag)
    q,checks=probes(data,rows)
    lookup(data,rows,q,checks)
    for r in checks:
        if r['kind']in ('exact','mirror'):assert r['exact']and r['registered']['score']>.999
        if r['kind']=='leaveGroupOut':
            assert all(rows[r[k]['slot']]['group']!=r['exclude']for k in ['registered','rgb'])
    neg=[r['registered']['score']for r in checks if r['fold']=='tune'and r['kind']=='leaveGroupOut']
    threshold=max(.82,max(neg)+.015)
    report=dict(records=len(rows),method=digest(HERE/'petmatch.py'),script=digest(HERE/'petcal.py'),
        controls='First half calibrates threshold from group-excluded contacts. Eval sources share no group with tune. Blends are diagnostic only.',
        selection='12 usable tune and 12 usable evaluation groups per pet category. Deterministic group SHA ordering.',
        threshold=threshold,rule='max(0.82, maximum tune leave-group-out score + 0.015)',tuneNegative=dist(neg),
        controlsPerType=24,folds={})
    for fold in ['tune','eval']:
        subset=[r for r in checks if r['fold']==fold]
        result=report['folds'][fold]={k:totals([r for r in subset if r['kind']==k],threshold) for k in CASES}
        result['positive']=totals([r for r in subset if r['kind']in POS],threshold)
        for k,s in result.items():
            print(fold,k,s['detected'],s['n'],'matched source',s['topOriginal'],'range',round(s['registered']['min'],4),round(s['registered']['max'],4),flush=True)
    save(out/'probes.jsonl',checks)
    report.update(elapsed=time.monotonic()-start,audit=digest(out/'audit.json'),probes=digest(out/'probes.jsonl'))
    put(out/'calibration.json',report)
    print('Calibrated',tag,'threshold',threshold,'elapsed',round(report['elapsed'],1),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dataset',type=label)
    p.add_argument('tag',type=label)
    a=p.parse_args()
    run(a.dataset,a.tag)
