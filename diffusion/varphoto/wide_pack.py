"""Freeze a photo cohort by source before fitting the broad teacher. No held pixels in train.npy."""
from wide_filter import *
import divide
from scipy.fft import dctn
import itertools,time
PINS={'flowers':('9e6c4f0dd789aba94621767ee0c8cc3af95e9718ef8c05c9e9fc62df640ad17f','16a4ee439a934ff02fc6a871131e7e5887abc9e7eb177d6eb697b366b3424203'),
       'pd12/focused':('0e68e88851b6a8a97f6adad3072796f4df3ad5d4b42a7107e656c7e337306a0a','b474142170c1218b15d676d2aaff6d37b8c2abaea040f62f03173b182493b75c')}
def digest(x):return hashlib.sha256(np.ascontiguousarray(x)).hexdigest()
def sketch(x):
    l=x.reshape(len(x),32,4,32,6,3).mean((2,4),dtype='f')@np.array([.299,.587,.114],'f')
    a=divide.sign(l).astype('f')*2-1
    b=divide.sign(l[:,:,::-1]).astype('f')*2-1
    return a,b
def old():
    sources=[];held=[];sk=[];rows=[];xx=[]
    for path,(rh,ph) in PINS.items():
        d=STORE/path
        assert g.sha((d/'rows.json').read_bytes())==rh
        rr=g.read(d/'rows.json')
        p=np.load(d/'pixels.npy',mmap_mode='r')
        assert len(p)==len(rr) and digest(p)==ph
        sources+=rr
        held.extend(r for r in rr if r['split']=='test')
        for i in range(0,len(p),384):sk.append(sketch(p[i:i+384])[0])
        for r in rr:
            if r['split']!='train':continue
            if r['category'] in ('cat','dog','bird','car') and r['viewScore']<.7:continue
            x=p[r['index']]
            assert digest(x)==r['resized']
            rows.append(dict(category=r['category'],cohort=path,sourceIndex=r['index'],caption=r.get('caption',''),
                id=r.get('record',r.get('id')),group=path+'/'+str(r.get('group',r.get('owner'))),resized=r['resized'],
                weight=r.get('focusWeight',1.),split='train'))
            xx.append(x)
    assert len(rows)==8737 and len(held)==1212
    return sources,held,np.concatenate(sk),rows,np.stack(xx)
def pooled(x):
    return ((x.reshape(len(x),64,2,96,2,3).sum((2,4),dtype='uint16')+2)//4).astype('u1')
def freeze(out,stages,min_total):
    assert re.fullmatch(r'[a-z0-9-]+',out) and out not in stages
    d=WIDE/out
    assert not (d/'index.json').exists() and d.resolve()==d
    prior,held,oldsk,oldrows,oldx=old()
    exclude={key:{r.get(key) for r in prior if r.get(key)} for key in ('resized','record','md5','sha256','session','owner','source192')}
    print('Retaining',len(oldx),'training rows.',flush=True)
    rows=[];zs=[];px=[];excluded=collections.Counter()
    receipts={}
    for stage in stages:
        assert re.fullmatch(r'screen-[a-z0-9-]+',stage)
        src=WIDE/stage
        manifest=g.read(src/'summary.json')
        receipts[stage]=manifest['hashes']
        assert all(g.sha((src/k).read_bytes())==h for k,h in manifest['hashes'].items())
        rr=g.read(src/'rows.json');z=np.load(src/'features.npy')
        assert len(rr)==len(z)==manifest['kept']
        for r,v in zip(rr,z):
            if any(r.get(k) in bad for k,bad in exclude.items()):excluded['prior source']+=1;continue
            assert r['source']=='Wikimedia Commons' and r['license']==g.LICENSE and r['cohort'] in ('base','extra','rare')
            source=dict(r,resized=r['source192'])
            b=np.asarray(images(source)[r['choice']])
            assert digest(b)==r['resized']
            px.append(b);rows.append(r);zs.append(v)
    px=np.stack(px);zs=np.stack(zs)
    ok=[]
    # Screen near duplicates against ALL old sources, including measurements, without exposing test images to training.
    for i in range(0,len(px),256):
        u,v=sketch(px[i:i+256])
        bits=(63-np.maximum(u@oldsk.T,v@oldsk.T).max(1))*.5
        ok.extend((i+np.flatnonzero(bits>5)).tolist())
    excluded['prior pHash']=len(px)-len(ok)
    rows=[rows[i] for i in ok];px=px[ok];zs=zs[ok]
    keep,links,by=divide.dedup(rows,px,zs[:,0],zs[:,1])
    excluded['duplicate']=len(rows)-len(keep)
    stats=collections.Counter(rows[i]['category'] for i in keep)
    filtered={k:stats[k] for k in sorted(stats) if stats[k]<min_total or len({rows[i]['group'] for i in keep if rows[i]['category']==k})<8}
    keep=[i for i in keep if rows[i]['category'] not in filtered]
    tags=sorted({rows[i]['category'] for i in keep})
    new=[rows[i] for i in keep]
    split=divide.partition(new,tags)
    for r,sp in zip(new,split):
        r['split']=sp
        r['id']=r['record']
        r['weight']=float(np.clip(.85+.052*r['margin'],.8,1.4))
    train=[i for i,t in enumerate(split) if t=='train']
    test=[i for i,t in enumerate(split) if t=='test']
    assert {new[i]['group'] for i in train}.isdisjoint(new[i]['group']for i in test)
    assert {new[i]['resized']for i in train}.isdisjoint(new[i]['resized']for i in test)
    assert set(r['category'] for r in new if r['split']=='test')==set(tags)
    assert all(new[i]['license']==g.LICENSE for i in train)
    fitted=oldrows+[new[i] for i in train]
    assert len(set(r['resized']for r in fitted))==len(fitted)
    tt=np.concatenate([pooled(oldx),pooled(px[np.asarray(keep)[train]])])
    ht=pooled(px[np.asarray(keep)[test]])
    assert len(fitted)==len(tt)
    d.mkdir(exist_ok=True)
    np.save(d/'train.npy',tt);np.save(d/'held.npy',ht)
    g.put(d/'train.json',fitted);g.put(d/'held.json',[new[i] for i in test])
    g.put(d/'dedup.json',dict(rows=[r['record'] for r in rows],links=links,counts=dict(by),hashes=receipts))
    g.put(d/'sources.json',new)
    shutil.copyfile(STORE/'flowers/LICENSE.txt',d/'TF-FLOWERS-CREDITS.txt')
    shutil.copyfile(META/'focused/CREDITS.txt',d/'COMMONS-CREDITS.txt')
    shutil.copyfile(META/'CDLA-Permissive-2.0.txt',d/'LICENSE-Metadata.txt')
    with (d/'COMMONS-CREDITS.txt').open('a',encoding='utf8',newline='\n') as f:
        f.write('\nAdditional training records from Wikimedia Commons via PD12M '+g.VERSION+' with catalog designation '+g.LICENSE+'\n')
        for r in fitted[len(oldrows):]:f.write(r['record']+'\t'+r['url']+'\t'+r['sha256']+'\n')
    count=lambda ids:dict(sorted(collections.Counter(new[i]['category']for i in ids).items()))
    meta=dict(classes=list(ORIGINAL)+tags,base=len(oldrows),train=len(fitted),test=len(test),originalHeld=len(held),filtered=filtered,
              excluded=dict(excluded),trainCounts=count(train),testCounts=count(test),minTotal=min_total,
              newTrainGroups=len(set(new[i]['group']for i in train)),newHeldGroups=len(set(new[i]['group']for i in test)),
              newUnknownOwner=sum(new[i]['owner'] is None for i in train),hashes={k:g.sha((d/k).read_bytes()) for k in ['train.json','held.json','dedup.json','sources.json']},
              trainSHA=digest(tt),heldSHA=digest(ht),program=g.sha(Path(__file__).read_bytes()))
    g.put(d/'index.json',meta)
    print('Frozen',len(meta['classes']),meta['train'],'training',meta['test'],'added holdouts',meta['newTrainGroups'],'new train groups',flush=True)
    print('kept',meta['trainCounts'],'filtered',filtered,'excluded',excluded)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('out')
    p.add_argument('stages',nargs='+')
    p.add_argument('--min-total',type=int,default=23)
    o=p.parse_args()
    freeze(o.out,o.stages,o.min_total)
