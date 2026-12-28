"""Independent numerical comparisons and attributed contact sheets. CPU-only."""
import argparse,itertools
from metrics import *
from proof import board,render,panels
CREDIT='PRIVATE / OFFLINE / REAL REFERENCES CC BY 2.0 / CREDITS IN ADJACENT JSON AND LICENSE.TXT / RGB RMSE ON 0-255'
def show(x):
    return np.clip(x,0,255).round().astype('u1')
def credits(name,pics,meta):
    refs=[]
    for split,row in pics:
        assert row['license']=='CC BY 2.0' and row['split']==split
        refs.append({k:row[k] for k in ('index','key','category','split','credit','license','sha256','resized')})
    dump(BASE/(name+'.credits.json'),dict(source='https://storage.googleapis.com/download.tensorflow.org/example_images/flower_photos.tgz',
        license='https://creativecommons.org/licenses/by/2.0/',licenseFile='LICENSE.txt',sheet=name+'.png',
        transformations='EXIF orientation, center-fitted RGB 192x128, mean of 2x2 cells and rounded to 96x64, integer enlargement for comparison.',
        references=refs,cells=meta))
def reference_sheet(name,gen,labels,seeds,guide,bank,k=0):
    cols=['SYNTHETIC'];photos=[];captions=[];refs=[];cells=[]
    for split in bank:cols+=[split+' / 24',split+' / 96']
    assert len(cols)>=3
    for i in range(5):
        q=np.flatnonzero((labels==i)&(guide==1.7))[k]
        photos.append(gen[q]);captions.append('SEED '+str(seeds[q])+' CFG 1.7')
        cells.append(dict(label=C[i],seed=int(seeds[q]),cfg=1.7,kind='generated'))
        for split,(rows,y,x,nn) in bank.items():
            for mode in ('thumb','native'):
                ids,d=nn[mode]
                row=rows[ids[q]]
                photos.append(x[ids[q]])
                captions.append('ID '+str(row['index'])+' / RMSE '+str(round(float(d[q]),2)))
                refs.append((split,row))
                cells.append(dict(mode=mode,index=row['index'],kind=split,rmse=float(d[q])))
    credits(name,refs,cells)
    render(board(name,'Petals / nearest photos / seed '+str(seeds[k]),CREDIT,cols,C,show(np.array(photos)),labels=captions))
def real_sheet(name,gen,labels,seeds,guide,bank):
    cols=['TRAIN PHOTO','HELD PHOTO','CFG 1.0','CFG 1.7','CFG 2.5']
    photos=[];captions=[];refs=[];cells=[]
    for i in range(5):
        for split in ('train','test'):
            rows,y,x,nn=bank[split]
            src=min(np.flatnonzero(y==i),key=lambda j:rows[j]['sha256'])
            row=rows[src]
            photos.append(x[src]);captions.append('ID '+str(row['index']))
            refs.append((split,row))
            cells.append(dict(index=row['index'],kind=split))
        for g in (1.,1.7,2.5):
            q=np.flatnonzero((labels==i)&(guide==g))[0]
            photos.append(gen[q]);captions.append('SEED '+str(seeds[q]))
            cells.append(dict(label=C[i],seed=int(seeds[q]),cfg=g,kind='generated'))
    credits(name,refs,cells)
    render(board(name,'Petals / real and sampled',CREDIT,cols,C,show(np.array(photos)),labels=captions))
def summarize(q,y,seeds,groups,lines,pred):
    out={}
    for g in sorted(set(groups)):
        j=groups==g
        ans=dict(count=int(j.sum()),proxy={k:acc(y[j],p[j]) for k,p in pred.items()},
            nearest={},texture=texture(q[j]),differences=differences(q[j],y[j],seeds[j]))
        for split,(rows,labels,images,nn) in lines.items():
            ans['nearest'][split]=stats(q[j],y[j],labels,{k:(a[j],b[j]) for k,(a,b) in nn.items()})
        out[str(g)]=ans
    return out
def indexed(q,y,seeds,groups,lines,pred):
    out=[]
    for j in range(len(q)):
        r=dict(i=j,seed=int(seeds[j]),category=C[y[j]],cfg=float(groups[j]),sha256=sha(q[j]),
               proxy={key:C[p[j]] for key,p in pred.items()})
        for split,(rows,_,_,nn) in lines.items():
            r[split]={k:dict(index=rows[a[j]]['index'],rmse=round(float(b[j]),5)) for k,(a,b) in nn.items()}
        out.append(r)
    return out
def load_samples(q):
    with np.load(q,allow_pickle=False) as f:
        gen,y,seeds,guide,steps=[f[k] for k in ('pix','labels','seeds','guidance','steps')]
    assert gen.shape==(len(y),64,96,3) and gen.dtype==np.uint8 and len(y)==len(seeds)==len(guide)
    return gen,y,seeds,guide,int(steps)
def rollout(all_panels=False):
    rows,labels,images=ref('train')
    desc=describe(images)
    summaries=[]
    paths=sorted(BASE.glob('panel-*.npz'))
    for q in paths:
        name='compare-'+q.stem[6:]
        fn=BASE/(name+'.json')
        if fn.exists() and not all_panels:
            rec=read(fn)
            assert rec['panelSHA256']==sha(q.read_bytes())
        else:
            x,y,seeds,guide,steps=load_samples(q)
            nn=nearest(x,images)
            bank={'train':(rows,labels,images,nn)}
            p=predict(desc,labels,describe(x))
            rec=dict(panel=q.name,panelSHA256=sha(q.read_bytes()),steps=steps,scores=summarize(x,y,seeds,guide,bank,p),
                    examples=indexed(x,y,seeds,guide,bank,p))
            dump(fn,rec)
            reference_sheet(name,x,y,seeds,guide,bank)
        for g,res in rec['scores'].items():
            n=res['nearest']['train']
            summaries.append(dict(step=int(q.stem[6:]),cfg=float(g),
                     mixed=res['proxy']['mixed']['balanced'],gradient=res['proxy']['grayGradient']['balanced'],
                     color=res['proxy']['color']['balanced'],medianNative=n['native']['rmse']['p50'],
                     minNative=n['native']['rmse']['min'],medianThumb=n['thumb']['rmse']['p50'],
                     minWithFlip=n['nativeEither']['rmse']['min'],detail=res['texture']['luminanceDetail']['p50'],
                     medianOtherClass=res['differences']['rgb']['sameSeedOtherClass']['p50']))
    dump(BASE/'monitor.json',summaries)
    print(summaries[-2])
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--all',action='store_true')
    rollout(p.parse_args().all)
