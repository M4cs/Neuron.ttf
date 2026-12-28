"""Independent photo comparisons. Only frozen evaluations may use held data."""
from metrics import *
from proof import board,render,display
from pathlib import Path
CREDIT='PRIVATE / OFFLINE / PHOTO CREDITS IN ADJACENT JSON AND LICENSE FILES / RGB RMSE ON 0-255'
def show(x):
    return np.clip(x,0,255).round().astype('u1')
def credits(name,pics,meta):
    refs=[]
    for split,row in pics:
        assert row['split']==split
        if row['dataset']=='flowers':assert row['license']=='CC BY 2.0'
        refs.append(row)
    dump(BASE/(name+'.credits.json'),dict(
        source={'flowers':'https://storage.googleapis.com/download.tensorflow.org/example_images/flower_photos.tgz',
                'commons':'Private PD12M Wikimedia Commons subset. See commons credit file and original index.'},
        creditFiles={k:v['credits'] for k,v in read(BASE/'provenance.json')['training'].items() if k in ('flowers','commons')},
        flowersLicense='https://creativecommons.org/licenses/by/2.0/',licenseFile='tf-LICENSE.txt',sheet=name+'.png',
        transformations='192x128 prepared RGB, mean of 2x2 cells rounded to 96x64, integer enlargement for comparison.',
        references=refs,cells=meta))
def reference_sheet(name,gen,labels,seeds,guide,bank,k=0):
    cols=['SYNTHETIC']
    for split in bank:cols+=[split+' / 24',split+' / 96']
    names=classes()
    for b in range(0,len(names),7):
        photos=[];captions=[];refs=[];cells=[]
        for i in range(b,min(len(names),b+7)):
            q=np.flatnonzero((labels==i)&(guide==1.7))[k]
            photos.append(gen[q]);captions.append('SEED '+str(seeds[q])+' CFG 1.7')
            cells.append(dict(label=names[i],seed=int(seeds[q]),cfg=1.7,kind='generated'))
            for split,(rows,y,x,nn) in bank.items():
                for mode in ('thumb','native'):
                    ids,d=nn[mode]
                    row=rows[ids[q]]
                    photos.append(x[ids[q]])
                    captions.append(display(row['category'])+' / ERR '+str(round(float(d[q]),2)))
                    refs.append((split,row))
                    cells.append(dict(mode=mode,dataset=row['dataset'],index=row['index'],kind=split,rmse=float(d[q])))
        key=name+'-'+str(1+b//7)
        credits(key,refs,cells)
        render(board(key,'Vista / nearest photos / seed '+str(seeds[k]),CREDIT,cols,
             list(map(display,names[b:b+7])),show(np.array(photos)),labels=captions))
def real_sheet(name,gen,labels,seeds,guide,bank):
    names=classes()
    cols=['TRAIN PHOTO','HELD PHOTO','CFG 1.0','CFG 1.7','CFG 2.5']
    for b in range(0,len(names),7):
        photos=[];captions=[];refs=[];cells=[]
        for i in range(b,min(len(names),b+7)):
            for split in ('train','test'):
                rows,y,x,nn=bank[split]
                ids=np.flatnonzero(y==i)
                if not len(ids):
                    photos.append(np.full((64,96,3),246,'u1'));captions.append('NONE')
                    cells.append(dict(kind=split,index=None));continue
                src=min(ids,key=lambda j:rows[j]['resized'])
                row=rows[src]
                photos.append(x[src]);captions.append('ID '+str(row['index']))
                refs.append((split,row))
                cells.append(dict(index=row['index'],dataset=row['dataset'],kind=split))
            for g in (1.,1.7,2.5):
                q=np.flatnonzero((labels==i)&(guide==g))[0]
                photos.append(gen[q]);captions.append('SEED '+str(seeds[q]))
                cells.append(dict(label=names[i],seed=int(seeds[q]),cfg=g,kind='generated'))
        key=name+'-'+str(1+b//7)
        credits(key,refs,cells)
        render(board(key,'Vista / real and sampled',CREDIT,cols,
              list(map(display,names[b:b+7])),show(np.array(photos)),labels=captions))
def summarize(q,y,seeds,groups,lines,pred):
    out={};names=classes()
    for g in sorted(set(groups)):
        j=groups==g
        ans=dict(count=int(j.sum()),proxy={k:acc(y[j],p[j],len(names)) for k,p in pred.items()},
            nearest={},texture=texture(q[j]),differences=differences(q[j],y[j],seeds[j]))
        for split,(rows,labels,images,nn) in lines.items():
            ans['nearest'][split]=stats(q[j],y[j],labels,{k:(a[j],b[j]) for k,(a,b) in nn.items()})
        out[str(g)]=ans
    return out
def indexed(q,y,seeds,groups,lines,pred):
    out=[];names=classes()
    for j in range(len(q)):
        r=dict(i=j,seed=int(seeds[j]),category=names[y[j]],cfg=float(groups[j]),sha256=sha(q[j]),
               proxy={key:names[p[j]] for key,p in pred.items()})
        for split,(rows,_,_,nn) in lines.items():
            r[split]={k:dict(dataset=rows[a[j]]["dataset"],index=rows[a[j]]['index'],rmse=round(float(b[j]),5)) for k,(a,b) in nn.items()}
        out.append(r)
    return out
def load_samples(q):
    with np.load(q,allow_pickle=False) as f:
        gen,y,seeds,guide,steps=[f[k] for k in ('pix','labels','seeds','guidance','steps')]
    assert gen.shape==(len(y),64,96,3) and gen.dtype==np.uint8 and len(y)==len(seeds)==len(guide)
    return gen,y,seeds,guide,int(steps)
def final():
    f=frozen()
    post=read(BASE/'postfit.json')
    assert post['frozen']==f
    if (BASE/'analysis.json').exists():raise RuntimeError('Evaluation already recorded')
    q,y,seeds,g,steps=load_samples(BASE/'samples.npz')
    assert sha(q)==post['generated']['samples'] and steps==40
    names=classes()
    rows,labels,images=ref('train')
    test,held_y,held_x=ref('test')
    desc=describe(images)
    pred=predict(desc,labels,describe(q))
    held_pred=predict(desc,labels,describe(held_x))
    real={k:acc(held_y,v,len(names)) for k,v in held_pred.items()}
    print('Held mixed proxy',real['mixed']['balanced'],flush=True)
    tr=nearest(q,images)
    te=nearest(q,held_x)
    bank={'train':(rows,labels,images,tr),'test':(test,held_y,held_x,te)}
    held_tr=nearest(held_x,images)
    print('Held-to-train median RMSE',np.median(held_tr['native'][1]),flush=True)
    scores=summarize(q,y,seeds,g,bank,pred)
    dump(BASE/'examples.json',indexed(q,y,seeds,g,bank,pred))
    reference_sheet('nearest',q,y,seeds,g,bank)
    real_sheet('reference',q,y,seeds,g,bank)
    # Compare to the original teacher at exactly the same seeds and guidance.
    old_q,old_y,old_s,old_g,old_steps=load_samples(PETALS/'samples.npz')
    assert old_steps==steps
    j=np.isin(old_s,np.unique(seeds)); mask=y<5
    assert all(np.array_equal(x[j],z[mask]) for x,z in ((old_s,seeds),(old_y,y),(old_g,g)))
    old_pred=predict(desc,labels,describe(old_q[j]))
    old={str(v):{k:acc(old_y[j][old_g[j]==v],p[old_g[j]==v],len(names)) for k,p in old_pred.items()} for v in np.unique(g)}
    from copies import compare_all
    copy=compare_all(q,y,seeds,g,images,rows,held_x)
    summary=dict(teacher=f['teacher'],samples=sha(q),classes=names,steps=steps,
            trainCount=len(rows),testCount=len(test),count=len(q),heldToTrain=stats(held_x,held_y,labels,held_tr),
            heldProxy=real,heldTexture=texture(held_x),petalsSharedProxy=old,scores=scores,copies=copy)
    assert frozen()==f
    dump(BASE/'analysis.json',summary)
    for k,w in scores.items():print('CFG',k,'old+new proxy',w['proxy']['mixed']['old'],w['proxy']['mixed']['new'],
                    'new gradient proxy',w['proxy']['grayGradient']['new'],'min RMSE',w['nearest']['train']['native']['rmse']['min'])
    print('Crop search',copy['sampleToTrain'])
if __name__=='__main__':final()
