"""Screen the private added categories with the same pinned offline encoder as Vista.
Selection sees no generated frames. Retain hashes for both crop and its source.
"""
from wide_source import g,STORE,EXTEND,META
from pathlib import Path
import math,collections,json,os,sys,re,hashlib,shutil,argparse
import numpy as np
from PIL import Image
WIDE=STORE/'broad'
ORIGINAL=tuple(g.read(STORE/'vista/provenance.json')['classes'])
FOCUS='bear deer elephant fish fox horse lion tiger zebra giraffe cow sheep goat rabbit squirrel frog lizard snake turtle monkey bee dragonfly snail mushroom cactus apple grapes pizza cake'.split()
ALIASES={'cow':'domestic cow standing in a pasture','fox':'red fox in the wild','cactus':'cactus with spines','frog':'green frog or toad','balloon':'hot air balloon in the sky','bee':'honeybee on a flower','fish':'fish swimming underwater','lion':'lion in the wild','tiger':'wild tiger with stripes','city':'city skyline with tall buildings','tram':'streetcar on tracks in the city','moon':'the moon in the night sky','windmill':'traditional windmill in a field','church':'church building with a steeple','iceberg':'iceberg floating on the sea','lake':'scenic lake with still water and trees','bridge':'bridge spanning a river','river':'river winding through a landscape','tree':'a single tree in a field','house':'house with a roof and windows','cave':'rocky cave entrance','garden':'flower garden in bloom','cake':'decorated cake on a plate','red panda':'red panda in a tree','motorcycle':'parked motorbike','bicycle':'bike with two wheels', 'temple':'temple or pagoda','helicopter':'flying helicopter','lighthouse':'coastal lighthouse','dragonfly':'dragonfly with wings spread','mountain':'snowy mountain and blue sky','bus':'passenger bus parked beside a street','castle':'medieval castle with towers','horse':'horse standing in a field','sheep':'a sheep with wool','deer':'a wild deer grazing','grapes':'a bunch of grapes on a vine','apple':'a fresh apple fruit','rainbow':'rainbow across the sky','snail':'snail with a spiral shell'}
HARD=('portrait','unsafe','art','paper','museum','brand','specimen')
def tags():
    from wide_catalog import WORDS
    return EXTEND+list(WORDS)
def install():
    import semantics as enc
    values={k:v for k,v in enc.POSSIBLE.items() if k in ORIGINAL or k in HARD}
    values.update(brand=['a business logo or mascot','an animated cartoon character','a graphic advertisement or watermark'],
        specimen=['a mounted dead animal','taxidermy in a museum','a diagram of a specimen with a ruler'],
        field=['field of grass','close up of rocks or dirt','sky and clouds'],
        other=['a piece of equipment','furniture or tools','a household item'])
    for k in list(ORIGINAL)+tags():
        if k in values:continue
        name={'balloon':'hot air balloon','panda':'red panda','roses':'rose flower','apple':'apple fruit','city':'city skyline','lion':'wild lion','tulips':'tulip flower','sunflowers':'sunflower','daisy':'daisy flower'}.get(k,k)
        values[k]=[name,ALIASES.get(k,name+' in a natural setting'),('a close up of '+name if k in FOCUS else 'a view of '+name)]
    enc.POSSIBLE=values
    return enc.Encoder()
def getrow(root,k,id_):
    assert k in tags() and re.fullmatch('[a-f0-9]{32}',id_)
    prefix=root/'frames'/k/id_
    r=g.read(prefix.with_suffix('.json'))
    assert r['record']==id_ and r['tag']==k and r['source']=='Wikimedia Commons' and r['license']==g.LICENSE
    return r
def images(row):
    p=WIDE/row['cohort']/'frames'/row['tag']/row['record']
    b=p.with_suffix('.rgb').read_bytes()
    assert g.sha(b)==row['resized']
    x=Image.frombytes('RGB',(192,128),b)
    raw=p.with_suffix('.hi').read_bytes()
    assert g.sha(raw)==row['large']
    zoom=Image.frombytes('RGB',(384,256),raw)
    w=126 if row['tag'] in FOCUS else 153
    h=(w*2)//3
    return x,zoom.crop((192-w,128-h,192+w,128+h)).resize((192,128),Image.Resampling.LANCZOS)
def candidates(name,count):
    d=WIDE/name
    rpt=d/'runs'/f'wide-{count}'
    info=g.read(rpt/'report.json')
    assert info['processed']==info['total'],info['processed']
    hits=sorted({(k,id_) for status,id_,k in g.load(rpt/'progress.jsonl') if status in ('ok','cached')})
    assert len(hits)==sum(info['accepted'].values())
    return [{**getrow(d,k,i),'cohort':name} for k,i in hits]
def screen(cohort,count,out):
    rows=candidates(cohort,count)
    enc=install()
    keys=enc.groups
    hard=[keys.index(x) for x in HARD]
    stage=WIDE/out
    stage.mkdir(exist_ok=True)
    config=dict(cohort=cohort,count=count,roster=g.sha(' '.join(r['record'] for r in rows).encode()),keys=keys,words=enc.words,
        filter=g.sha(Path(__file__).read_bytes()),mdl=sys.modules['semantics'].CHECKPOINT)
    if (stage/'config.json').exists():assert config==g.read(stage/'config.json')
    else:g.put(stage/'config.json',config)
    accepted=[];stat=collections.Counter();zs=[];bad=collections.Counter()
    for n in range(0,len(rows),48):
        chunk=rows[n:n+48]
        frames=[images(r) for r in chunk]
        z=enc.photos([v for pair in frames for v in pair])
        sim=enc.predict(z).cpu().numpy().reshape(len(chunk),2,-1)
        vec=z.cpu().numpy().reshape(len(chunk),2,-1)
        for r,arr,s,pics in zip(chunk,vec,sim,frames):
            target=keys.index(r['tag'])
            wanted=s[:,target];margin=wanted-np.delete(s,target,1).max(1)
            risk=s[:,keys.index('unsafe')].max()
            contrast=wanted-s[:,hard].max(1)
            rating=wanted+.30*margin.clip(-4,5)-np.array([0,.60 if r['tag'] in FOCUS else 1.02])
            i=int(rating.argmax())
            reason=None
            if risk>-5.1:reason='filter'
            elif contrast[0]<0 or contrast[i]<1.4:reason='negative'
            elif wanted[i]<-5.8 or margin[i]<.2 or margin[0]<-2.2:reason='weak'
            elif wanted[0]<-7.6:reason='small'
            if reason:bad[reason]+=1;continue
            h=g.sha(pics[i].tobytes())
            q=dict(r,choice=i,source192=r['resized'],resized=h,rating=float(rating[i]),score=float(wanted[i]),risk=float(risk),margin=float(margin[i]),category=r['tag'])
            accepted.append(q);zs.append(arr[[0,i]]);stat[r['tag']]+=1
        if (n//48)%10==0:print(n,len(rows),'kept',len(accepted),flush=True)
    g.put(stage/'rows.json',accepted)
    np.save(stage/'features.npy',np.asarray(zs,dtype='f2'))
    stats=dict(n=len(rows),kept=len(accepted),counts=dict(stat),rejected=dict(bad),
               hashes={k:g.sha((stage/k).read_bytes()) for k in ('rows.json','features.npy','config.json')})
    g.put(stage/'summary.json',stats)
    print(stats,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('source',choices=('base','extra','rare'))
    p.add_argument('count',type=int)
    p.add_argument('result')
    a=p.parse_args()
    assert re.fullmatch('[a-z][a-z0-9-]+',a.result)
    screen(a.source,a.count,a.result)
