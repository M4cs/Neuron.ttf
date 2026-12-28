"""Make labeled distributions for fitting the discrete native student on the local training drive."""
from wide_reference import *
from wide_blind import TEST
from wide_curriculum import OLD
from wide_roster import training_pair as pair,ANIMALS,SCENES,validate
def stable(tag):return int(g.sha(('wide-v1-'+tag).encode())[:12],16)
def design(label,slot,rho,n_draw=8):
    plan=pair(label,slot)
    jobs=[]
    for n,r in enumerate(plan):
        seed=stable(f'{label}/{slot}/{n}')
        group=[(r['prompt'],seed,stable(f'{label}/{slot}/{n}/{t}'),rho) for t in range(n_draw)]
        jobs+=group
    assert len(jobs)==2*n_draw
    return plan,jobs
def pending(label,slot,rho,width,d,n_draw=8):
    prefix=d/f'{label}-{slot:02d}'
    plan,jobs=design(label,slot,rho,n_draw)
    meta=dict(cls=label,slot=slot,teacher=ID,revision=REV,conditioning=plan,width=width,
              jobs=[list(z[1:]) for z in jobs],steps=4,scale=1,rho=rho)
    p=prefix.with_suffix('.npy')
    info=prefix.with_suffix('.json')
    if info.exists():
        prior=g.read(info)
        assert prior['plan']==meta and g.sha(p.read_bytes())==prior['file']
        return None
    return (p,info,meta,jobs)
def build(a):
    d=ROOT/verify_name(a.out)
    credits(d)
    inventory=g.read(WIDE/'data-1/index.json')['classes']
    assert OLD==inventory[:19]
    classes=inventory[19:]
    names=TEST if a.group=='panel' else [k for k in classes if k not in TEST] if a.group=='rest' else TEST+[k for k in classes if k not in TEST]
    if a.group=='original':names=OLD
    if a.group=='full':names=inventory
    if a.group in ('animals','scenes'):
        names=ANIMALS if a.group=='animals' else SCENES
        validate(a.group,a.end)
    specials=set(ANIMALS)|set(SCENES)
    if a.group=='ground':
        from wide_ground import LABELS
        names=['plate-'+k for k in LABELS]
        specials.update(names)
    if a.group=='players':
        from wide_players import LABELS
        names=LABELS;specials.update(names)
    if a.labels:names=a.labels
    assert set(names)<=set(TEXT)|specials and 0<=a.start<a.end<=32
    def count(k,i):
        if a.group in ('animals','scenes') and i<4 and k in classes:return 8
        return a.draws
    items=[v for i in range(a.start,a.end) for k in names if (v:=pending(k,i,a.rho,a.width,d,count(k,i)))]
    assert all(len(r[-1])==a.draws*2 for r in items), 'Finish r1 slots 0…3 for Harbor before the 4-response specialist runs'
    print(len(items),'training partitions,',len(items)*2*a.draws,'images',flush=True)
    if not items:return
    start=time.monotonic()
    model,embeds=load([p for *_,jobs in items for p,*_ in jobs])
    for i,(p,info,meta,jobs) in enumerate(items):
        printit=i<2 or (i+1)%10==0 or i==len(items)-1
        x=np.concatenate([run(model,embeds,jobs[j:j+a.batch],a.width) for j in range(0,len(jobs),a.batch)]).reshape(2,a.draws,128,192,3)
        assert len({g.sha(v.tobytes())for v in x.reshape(-1,128,192,3)})==2*a.draws
        drift=np.sqrt(((x.astype('f')-x.mean(1,keepdims=True,dtype='f'))**2).mean((1,2,3,4)))
        between=float(np.sqrt(np.mean((x[0].mean(0)-x[1].mean(0))**2)))
        np.save(p,x)
        receipt=dict(plan=meta,file=g.sha(p.read_bytes()),drift=drift.tolist(),between=between,batch=a.batch)
        temp=info.with_suffix('.tmp')
        g.put(temp,receipt);temp.replace(info)
        if printit:print(i+1,'/',len(items),p.stem,'mean spread %.2f between %.2f time %.1f s'%(drift.mean(),between,time.monotonic()-start),flush=True)
    print('Training images complete',time.monotonic()-start)
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('out')
    cli.add_argument('start',type=int);cli.add_argument('end',type=int)
    cli.add_argument('--group',choices=('all','panel','rest','original','full','animals','scenes','ground','players'),default='all')
    cli.add_argument('--labels',nargs='+')
    cli.add_argument('--draws',type=int,choices=(4,8),default=8)
    cli.add_argument('--batch',type=int,default=4)
    cli.add_argument('--width',type=int,default=576)
    cli.add_argument('--rho',type=float,default=.99935)
    build(cli.parse_args())
