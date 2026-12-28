"""Unfiltered, unaligned label+noise only. No per-image conditioning."""
from portrait import *
from screen_protocol import verify
from holdout import stats
def paired(models,label='review',steps=36,cfg=2.5,seed=None,fresh=False):
    configure();init()
    enc=semantics.Encoder()
    root=ZONE/label;root.mkdir(exist_ok=True)
    credits(root);shutil.copyfile(STORE/'pd12/focused/CREDITS.txt',root/'COMMONS-CREDITS.txt')
    case,digest=verify()
    ids=case['ids'] if seed is None else (np.random.default_rng(seed).choice(85000000,64,replace=False)+420000000).tolist()
    if fresh:
        assert seed is None
        from fresh_panel import IDS
        ids=list(IDS)
        assert len(set(ids))==len(ids)==64 and not (set(ids)&set(case['ids']))
    raw=[];head=[];ans=[]
    for modelname in models:
        path=ZONE/modelname if not modelname.startswith('refine/') else varvista.OUT/modelname
        if path.suffix!='.pt':path=path/'teacher.pt'
        assert path.exists() and path.is_relative_to(STORE)
        tag=path.parent.name+'-'+path.stem
        src=sha(path.read_bytes())
        inp=dict(path=path.relative_to(STORE).as_posix(),sha=src,labels=list(PET),ids=ids,steps=steps,cfg=cfg)
        d=root/tag;d.mkdir(exist_ok=True)
        if (d/'input.json').exists():assert read(d/'input.json')==inp
        else:put(d/'input.json',inp)
        if (d/'frames.npy').exists():frames=np.load(d/'frames.npy')
        else:
            model=layoutnet.read_net(path)
            frames=np.stack([np.concatenate([varvista.draw(model,[k]*32,ids[i:i+32],steps=steps,cfg=cfg) for i in (0,32)]) for k in PET])
            assert frames.shape==(2,64,64,96,3)
            np.save(d/'frames.npy',frames)
            del model
        group={}
        for k,x in zip(PET,frames):
            z,s=batch_embed(enc,x)
            r=stats(s,enc.groups.index(k))
            pair=np.array([s[:,enc.groups.index(a)] for a in PET])
            r['twoWay']=int((pair.argmax(0)==PET.index(k)).sum())
            p=project(x);dist=np.sqrt(((p[:,None]-p[None])**2).mean(-1))*255
            delta=dist[np.triu_indices(len(p),1)]
            r.update(median=float(np.median(delta)),near=int((delta<12).sum()))
            group[k]=r
            raw.append(x);name=path.parent.name[-8:]+('' if path.stem=='teacher' else '/'+path.stem[-4:])
            head.append(name+' '+k[0])
        q=(frames[0].astype('f')-frames[1].astype('f'))
        score=dict(model=modelname,pixel=sha(frames),data=group,cross=float(np.median((q**2).mean((1,2,3))**.5)))
        print(modelname,'Top1, pair, median scene RMS',[(k,r['nTop'],r['twoWay'],round(r['median'],1)) for k,r in group.items()],'cat vs dog',round(score['cross'],1),flush=True)
        put(d/'score.json',score);ans.append(score)
    for t in head:NAMES[t]=t
    panels(raw,root/'comparison.png','Gaussian samples   /   c = cat, d = dog   /   first 8 seeds, no screening',head,8,2)
    put(root/'scores.json',dict(ids=ids,scale=cfg,steps=steps,models=ans,matched=seed is None and not fresh,priorPlan=digest))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('label');p.add_argument('models',nargs='+')
    p.add_argument('--steps',type=int,default=36);p.add_argument('--cfg',type=float,default=2.5)
    p.add_argument('--seed',type=int)
    p.add_argument('--fresh',action='store_true',help='Replay the shared 64 held Gaussian seeds from the paired study')
    a=p.parse_args();paired(a.models,a.label,a.steps,a.cfg,a.seed,a.fresh)
