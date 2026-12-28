"""Training crop selector and explicit hard negatives, no application dependency.
Sample one crop only per accepted source image. All alternatives stay in memory.
"""
from semantics import *
POSSIBLE.update({
    'specimen':['a dead bird laid out on a grid next to a measuring ruler and paper label','a taxidermy animal specimen tagged on a table in a museum','a pinned bird or insect on a measuring grid in a specimen collection'],
    'sign':['a close up of a poster with text on it','a sign with a drawing on paper','a page from an old book'],
    'indoor':['a toy model on a table','a vase or an archaeological artefact','a sculpture in an art gallery'],
    'letters':['a large label full of text and numbers','a close up of an object with lettering','the name on the side of a vehicle'],
    'machine':['interior of a car, ship or train','a closeup detail of a mechanical component','a control panel or aircraft cockpit'],
    'fragment':['a close up of an animal paw','a closeup of fur or feathers','an isolated animal skull or bone'],
    'empty':['empty sky or sea','a map or plan with lines on it','a closeup of a plant leaf or stem'],
    'illustration':['a colorful cartoon illustration or drawing','a painting of a landscape','a digital render or vector illustration'],
})
POSSIBLE['car']=['a car parked outside','a single automobile viewed from the side','a truck or van']
POSSIBLE['bird']=['a live bird perched in a tree in the wild','a flying bird outdoors','a water bird swimming on a pond']
KEYS=list(POSSIBLE)
HARD=[KEYS.index(k) for k in ('paper','art','museum','portrait','unsafe','sign','indoor','letters','machine','fragment','empty','illustration','specimen')]
FOCUS={'panda','cat','dog','bird','butterfly','train','car','airplane','ship'}
REAL={'mountain','beach','forest','sunset','waterfall'}
CHOICES=[(0,0,384,256),(48,32,336,224),(0,52,228,204),(78,52,306,204),(156,52,384,204),(78,0,306,152),(78,104,306,256)]
def windows(k):
    return len(CHOICES) if k in FOCUS else 2
def view(r):
    p=prefix(r)
    hi=p.with_suffix('.hi').read_bytes()
    assert sha(hi)==r['large']
    return Image.frombytes('RGB',(384,256),hi)
def crops(r):
    a=view(r)
    low=prefix(r).with_suffix('.rgb').read_bytes()
    assert sha(low)==r['resized']
    return [Image.frombytes('RGB',(192,128),low)]+[a.crop(q).resize((192,128),Image.Resampling.LANCZOS) for q in CHOICES[1:windows(r['tag'])]]
def choose(r,imgs,s,v):
    k=r['tag'];target=KEYS.index(k)
    n=len(s)
    wanted=s[:,target]
    other=np.delete(s,target,1).max(-1)
    hard=s[:,HARD].max(-1)
    margin=wanted-other
    raw=wanted+.36*margin.clip(-3,5)
    # Cropping has a cost to protect framing. No merging across images.
    expense=np.array([0,.38,1.13,.86,1.13,1.28,1.28])[:n]
    score=raw-expense
    i=int(score.argmax())
    reason='keep'
    lower={'panda':-3.3,'bird':-5.1,'dog':-5.75,'cat':-5.9,'car':-6.45,'forest':-5.55,'butterfly':-4.4}.get(k,-5.8)
    caption=r['caption'].lower()
    if k in ('bird','butterfly') and re.search(r'\b(pinned|specimen|attached|tag|label|dead|ruler|grid|graph paper|museum|surface|measurements|stuffed|board|table|display case|tray|identification|cardboard|sheet of paper)\b',caption):reason='specimen'
    elif k=='bird' and s[0,KEYS.index('specimen')]>-6.5:reason='specimen'
    elif 'paw' in caption or "shooting target" in caption:reason='fragment'
    elif np.max(s[:,KEYS.index('unsafe')])>-5.1:reason='safety'
    elif wanted[0]-hard[0]<-.75 or wanted[i]-hard[i]<1.3:reason='unwanted'
    elif margin[i]<.3 or margin[0]<-2 or wanted[i]<lower:reason='weak'
    elif i>0 and wanted[0]<lower-2:reason='tiny'
    elif k in FOCUS and wanted[i]<-4.75 and margin[i]<1.4:reason='uncertain'
    elif k in REAL and margin[i]<.55 and wanted[i]<-3:reason='fuzzy'
    elif k=='car' and s[i,KEYS.index('letters')]>-5.8:reason='letters'
    a=np.asarray(imgs[i])
    chroma=a.max(-1).astype('f')-a.min(-1)
    y=a.mean(2)
    if reason=='keep' and (chroma.mean()<4 or y.std()<14 or (y>248).mean()>.32 or (y<7).mean()>.43):reason='tonal'
    row={**r,'crop':i,'source192':r['resized'],'resized':sha(imgs[i].tobytes()),'disposition':reason,'predicted':KEYS[int(s[i].argmax())],
         'margin':float(margin[i]),'rating':float(score[i]),'score':float(wanted[i]),'risk':float(s[i,KEYS.index('unsafe')]),'model':CHECKPOINT}
    return row,v[i],v[0]
def evaluate(tag):
    d=ROOT/'runs'/tag
    dest=d/'aim'
    dest.mkdir(exist_ok=True)
    cache=ROOT/'embeddings2';cache.mkdir(exist_ok=True,parents=True)
    recs=load(d/'progress.jsonl')
    pairs=sorted(set((k,i) for status,i,k in recs if status in ('ok','cached')))
    assert all(k in LABELS and re.fullmatch('[0-9a-f]{32}',i) for k,i in pairs)
    encoder=Encoder()
    digest=sha(json.dumps(POSSIBLE,sort_keys=True).encode())
    put(dest/'model.json',dict(method='one crop per image',architecture='google/siglip2-base-patch16-224',checkpoint=CHECKPOINT,labels=POSSIBLE,classes=LABELS,windows=CHOICES))
    rows=[];orig=[];vectors=[]
    start=time.perf_counter()
    for startrow in range(0,len(pairs),48):
        batch=[];u=[]
        for k,q in pairs[startrow:startrow+48]:
            r=read(ROOT/'frames'/k/(q+'.json'))
            assert r['record']==q and r['tag']==k and r['source']=='Wikimedia Commons' and r['license']==LICENSE
            f=cache/(q+'.npz')
            b=crops(r)
            if f.exists():
                with np.load(f,allow_pickle=False) as v:
                    assert v['photo']==r['resized'] and v['key']==digest and v['model']==CHECKPOINT
                    packed=(v['s'],v['v'])
            else:
                u.extend(b);packed=None
            batch.append((f,r,b,packed))
        if u:
            zs=torch.cat([encoder.photos(u[i:i+64]) for i in range(0,len(u),64)])
            ls=encoder.predict(zs).cpu().numpy();vs=zs.cpu().numpy().astype('float16')
        j=0
        for f,r,b,packed in batch:
            if packed is None:
                y=ls[j:j+len(b)];z=vs[j:j+len(b)];j+=len(b)
                np.savez(f,s=y,v=z,photo=r['resized'],key=digest,model=CHECKPOINT)
            else:y,z=packed
            record,a,old=choose(r,b,y,z)
            rows.append(record);vectors.append(a);orig.append(old)
        if startrow%384==0:print(startrow,'/',len(pairs),round(time.perf_counter()-start,2),'s',flush=True)
    np.save(dest/'z.npy',np.stack(vectors));np.save(dest/'original.npy',np.stack(orig))
    (dest/'review.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),'utf8',newline='\n')
    report={}
    for k in LABELS:
        b=[r for r in rows if r['tag']==k]
        keep=[r for r in b if r['disposition']=='keep']
        report[k]=dict(total=len(b),kept=len(keep),crop=sum(r['crop']!=0 for r in keep),reasons=collections.Counter(r['disposition'] for r in b))
        print(k,report[k]['total'],len(keep),report[k]['crop'],flush=True)
    put(dest/'counts.json',dict(seconds=time.perf_counter()-start,batch=tag,results=report))
if __name__=='__main__':evaluate(sys.argv[1])
