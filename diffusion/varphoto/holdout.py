"""Comparison of free unconditional noise driven by a subject ID offline.
No code in this script is an inference dependency for the .ttf.
"""
from screen_protocol import AUDIT,verify
from candidates import *
def stats(logit,index):
    target=logit[:,index]
    competitor=np.delete(logit,index,axis=1).max(1)
    win=target>competitor
    return dict(n=len(win),nTop=int(win.sum()),margin=float((target-competitor).mean()),wins=win.astype('i').tolist(),true=target.tolist())
def test(name):
    cfg,digest=verify();configure();init()
    assert cfg['selector']==semantics.POSSIBLE and cfg['encoder']==semantics.CHECKPOINT
    ckpt=cfg['checkpoint'][['base','focus1','control1'].index(name)]
    path=varvista.OUT/ckpt
    m=varvista.load(path);enc=semantics.Encoder()
    out=AUDIT/name;out.mkdir(exist_ok=True)
    credits(out)
    if name!='base':shutil.copyfile(STORE/'pd12/focused/CREDITS.txt',out/'COMMONS-CREDITS.txt')
    t0=time.perf_counter()
    assert list(m.classes)==cfg['classes']
    frames=[];summary={};ids=cfg['ids']
    for cl in m.classes:
        pieces=[]
        for start in range(0,len(ids),32):
            seeds=ids[start:start+32]
            pieces.append(varvista.draw(m,[cl]*len(seeds),seeds,steps=cfg['steps'],cfg=cfg['cfg']))
        x=np.concatenate(pieces)
        z,logit=batch_embed(enc,x)
        rec=stats(logit,enc.groups.index(cl))
        p=project(x)
        delta=np.sqrt(((p[:,None]-p[None])**2).mean(-1))*255
        d=delta[np.triu_indices(len(delta),1)]
        rec.update(coarseRMS=float(np.median(d)),near=int((d<12).sum()),pairs=len(d))
        summary[cl]=rec;frames.append(x)
        print(cl,rec['nTop'],round(rec['margin'],3),'elapsed',round(time.perf_counter()-t0,1),flush=True)
    x=np.stack(frames)
    np.save(out/'frames.npy',x)
    panels(x,out/'samples.png','Offline checkpoint  /  '+name+'  /  first eight unscreened seeds',m.classes)
    results=dict(ckpt=ckpt,hash=sha(path.read_bytes()),seconds=time.perf_counter()-t0,frames=sha(x),plan=digest,byClass=summary)
    put(out/'summary.json',results)
    aggregate()
def aggregate():
    cfg,d=verify()
    names=['base','control1','focus1']
    reports={}
    frames={}
    for label in names:
        location=AUDIT/label
        if not (location/'summary.json').is_file():continue
        results=read(location/'summary.json');assert results['plan']==d
        x=np.load(location/'frames.npy');assert sha(x)==results['frames'];frames[label]=x
        data=results['byClass']
        sub={}
        for subset,classes in [('target',cfg['targets']),('flowers',cfg['classes'][:5]),('other',[k for k in cfg['classes'][5:] if k not in cfg['targets']]),('all',cfg['classes'])]:
            w=[data[k] for k in classes]
            total=sum(r['n'] for r in w);top=sum(r['nTop'] for r in w)
            sub[subset]=dict(n=total,top=top,rate=top/total,margin=float(np.mean([r['margin'] for r in w])),
                              medianRMS=float(np.mean([r['coarseRMS'] for r in w])),near=sum(r['near'] for r in w))
        reports[label]=sub
        print(label,{k:round(v['rate'],4) for k,v in sub.items()},flush=True)
    raw=[];titles=[]
    for k in cfg['targets']:
        for name,x in frames.items():
            idx=cfg['classes'].index(k)
            raw.append(x[idx]);titles.append(k+' '+name.removesuffix('1'))
    for name in titles:NAMES[name]=name
    panels(raw,AUDIT/'comparison.png','Unscreened teacher comparison  /  same initial noise across each column',titles,m=8,scale=2)
    credits(AUDIT)
    if len(frames)>1:shutil.copyfile(STORE/'pd12/focused/CREDITS.txt',AUDIT/'COMMONS-CREDITS.txt')
    deltas={}
    for a,b in [('control1','base'),('focus1','base'),('focus1','control1')]:
        if a not in frames or b not in frames:continue
        def scores(name):
            q=read(AUDIT/name/'summary.json')['byClass']
            return np.array([q[k]['wins'] for k in cfg['targets']])
        # Seed-cluster bootstrap retains the full class block for each seed.
        diff=scores(a)-scores(b)
        boot=np.random.default_rng(8457).choice(diff.mean(0),(8000,len(cfg['ids']))).mean(1)
        deltas[a+'-'+b]=dict(points=100*float(diff.mean()),seedCI=(100*np.quantile(boot,[.025,.975])).tolist())
    put(AUDIT/'results.json',dict(plan=d,summary=reports,paired=deltas))
if __name__=='__main__':
    if sys.argv[1]=='report':aggregate()
    else:test(sys.argv[1])
