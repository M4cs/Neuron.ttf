"""Organize private contact sheets and verify every displayed result in the real font."""
from crossed import *
def prepare(args,p=None):
    if p is None:p=Probe(args)
    root=args.out
    x=np.load(root/'frames.npy',mmap_mode='r')
    shape=read(root/'generation.json')['shape']
    rows=records(root/'frames.jsonl')
    closest=records(root/'closest.jsonl')
    sourcesIndex,images=sources(args)
    assert rows and len(closest)==len(rows)==len(x)
    match=lambda rec:closest[rec['slot']]
    order={'closest-rgb':sorted(closest,key=lambda m:m['color']['rmse']),
           'closest-layout':sorted(closest,key=lambda m:-m['layout']['ncc'])}
    data=[];verified=set();credits=set()
    def result(slot):
        r=rows[slot]
        if slot not in verified:
            p.verify(r,x[slot]);verified.add(slot)
        data.append(x[slot])
        return dict(image=len(data)-1,slot=slot,prompt=r['prompt'],mode=r['choices']['style']-r['classId']*p.n,
                    prefix=r['prefix'],pixels=r['pixels'],tape=r['tape'],kind=r['kind'],seed=r.get('seed'))
    def original(m):
        r=sourcesIndex[m['slot']]
        image=source(r,images)
        if m['flip']:image=np.ascontiguousarray(image[:,::-1])
        data.append(image);credits.add(r['slot'])
        return dict(image=len(data)-1,pixels=sha(image),**m)
    sheets={}
    for key,options in order.items():
        chosen=[];covered=set()
        for m in options:
            if m['category']in covered:continue
            covered.add(m['category']);i=m['slot']
            q=result(i)
            a,b=original(m['color']),original(m['layout'])
            check=float(np.sqrt(np.square(x[i].astype('i4')-data[a['image']]).mean()))
            assert abs(check-m['color']['rmse'])<1e-8
            t=normalized(pool(np.stack([x[i],data[b['image']]]),8)@L)
            assert abs(float(t[0]@t[1])-m['layout']['ncc'])<1e-4
            chosen.append(dict(output=q,rgb=a,luma=b,certified=m['certified']))
            if len(chosen)>=6:break
        sheets[key]=chosen
    wanted=['sunflowers','panda','dog','train','mountain','sunset']
    mode=1
    selected=[]
    for category in wanted:
        cl=p.labels.index(category)
        cells=[int(np.ravel_multi_index((cl,i,j,k),shape))for i,j,k in [(0,0,0),(mode,0,0),(0,1,0),(0,0,1)]]
        row=[result(i)for i in cells]
        sub=x[cells]
        d=descriptors(sub)
        for i,r in enumerate(row):r['change']=differences(sub[0],sub[i],d,0,i)
        selected.append(row)
    sheets['variation']=selected
    groups={'flowers':['daisy','dandelion','roses','sunflowers','tulips'],
            'animals':['panda','cat','dog','bird','butterfly'],
            'vehicles':['train','car','airplane','ship'],
            'landscapes':['waterfall','mountain','forest','beach','sunset']}
    for key,categories in groups.items():
        arr=[]
        for category in categories:
            a=[result(m['slot'])for m in rows if m['kind']=='natural'and m['category']==category and m['seed']<4]
            arr.append(a)
        sheets[key]=arr
    lines(root/'shown.jsonl',[rows[n]for n in sorted(verified)])
    np.stack(data).tofile(root/'cases.rgb')
    put(root/'cases.json',dict(sheets=sheets,count=len(data),images=digest(root/'cases.rgb'),shaped=len(verified),
          displayed=digest(root/'shown.jsonl'),credits=sorted(credits),font=p.spec['files']['Latent.ttf']))
    print('Validated all',len(verified),'displayed records',flush=True)
if __name__=='__main__':prepare(cli())
