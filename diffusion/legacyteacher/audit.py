"""Model provenance, palette collisions, duplicate masks and semantic controls."""
from teacher import *
from actual import Release
from collections import Counter,defaultdict
import tarfile
def dump(name,data):
    (HOME/name).write_bytes(b''.join(line(q) for q in data))
def contracts():
    out=HOME/'out'
    m=read(out/'manifest.json'); n=m['n']
    assert m['codec']==sha(BANK/'codec.json') and m['rows']==sha(out/'rows.jsonl')
    entries=rows(out/'rows.jsonl');assert len(entries)==n
    arrays={}
    for name,t in m['files'].items():
        assert sha(out/name)==t['sha256']
        arrays[name]=np.fromfile(out/name,t['dtype']).reshape(t['shape'])
    a=arrays['foreground.u8']; large=arrays['foreground2x.u8']; c=arrays['codes.u16']
    d=arrays['centers.u8']; p=arrays['probabilities.f32']
    assert all(np.array_equal(large[:,j::2,k::2],a) for j in range(2) for k in range(2))
    assert np.array_equal(d,p.argmax(3)) and np.allclose(p.sum(3),1) and np.all(d[0]==16)
    assert np.max(c)<m['K'] and len(np.unique(c))==m['K']
    b=d[c][:,:,:,::2,::2].transpose(0,1,3,2,4).reshape(n,64,96)
    assert np.array_equal(a==16,b==16)
    assert all(v['id']==i and v['prompt']==v['spellings'][0] and v['reconstruction']==float((a[i]==b[i]).mean()) for i,v in enumerate(entries))
    assert len({v['sourceId'] for v in entries})==len(entries)==len({v['name'] for v in entries})
    labels=[s for v in entries for s in v['spellings']]
    assert len(labels)==len(set(labels))
    return entries,a,b,c,p
def lineage(entries):
    notices=HOME/'notices';notices.mkdir(exist_ok=True)
    atlas=DIFF/'atlas/data'
    data=DIFF/'expand/data'
    fluent=atlas/'iconify-json-fluent-emoji-flat-1.2.6.tgz'
    assert sha(fluent)=='7d064769dee690815f823bc5bcc511d957198caf9f5edd8dd9c1aa48a6aeb175'
    assert sha(atlas/'wordnet.zip')=='cbda5ea6eef7f36a97a43d4a75f85e07fccbb4f23657d27b4ccbc93e2646ab59'
    licenses={}
    for name in ['Fluent-LICENSE.txt','WordNet-LICENSE.txt']:
        assert sha(data/name)==sha(atlas/name)
        (notices/name).write_bytes((data/name).read_bytes())
        licenses[name]=sha(notices/name)
    with tarfile.open(fluent) as tf:
        icons=json.load(tf.extractfile('package/icons.json'))['icons']
    av=read(DIFF/'atlas/out/vocab.json')['objects']
    ex=read(DIFF/'expand/out/inventory.json')
    assert len(av)==1099 and len(ex)==851
    assert [q[0] for q in av]+[q['name'] for q in ex]==VOC['objects'][:1950]
    assert read(MODEL/'subjects.json')==['none']+VOC['objects']
    assert read(MODEL/'scenes.json')==['paper']+VOC['scenes']
    a=read(DIFF/'ultra/corpus/shapes.json'); b=read(DIFF/'expand/out/extra84.json')
    records=[]
    for row in entries:
        i=row['sourceId']-1; key=row['name']
        assert i<1950 and VOC['objects'][i]==key
        if i<1099:
            name,category,scene,altitude=av[i];source='Fluent'
            assert key in icons
            shape=a[key]
        else:
            r=ex[i-1099]; assert r['source']=='studio' and r['name']==key
            category=r['category'];scene=r['scene'];altitude=r['altitude']
            source='Studio';shape=b[key]
        assert shape[0]==84
        records.append(dict(id=row['id'],name=key,sourceId=i+1,origin=source,category=category,
             legacyDefaultScene=scene,legacyAltitude=altitude,sample84=digest(line(shape))))
    dump('provenance.jsonl',records)
    files=['expand/SOURCES.md','atlas/data/iconify-json-fluent-emoji-flat-1.2.6.tgz','atlas/data/wordnet.zip',
        'atlas/out/vocab.json','expand/out/inventory.json','ultra/corpus/shapes.json','expand/out/extra84.json',
        'hd/out/Neuron.ttf','hd/out/Parser.ttf','hd/out/vocab.json','hd/out/subjects.json','hd/out/scenes.json']
    return dict(counts=dict(Counter(q['origin'] for q in records)),notices=licenses,sha={n:sha(DIFF/n) for n in files},
                rows=sha(HOME/'provenance.jsonl'))
def duplicates(items,a,b,c,p):
    arr={}
    for key,x in [('foreground',a),('matte',a<16),('decoded',b),('grid',c)]:
        match=defaultdict(list)
        for q,pix in zip(items,x):match[digest(pix.tobytes())].append(q)
        groups=[v for v in match.values() if len(v)>1]
        cross=[v for v in groups if len({q['split'] for q in v})>1]
        arr[key]=dict(distinct=len(match),collisions=len(groups),crossSplit=len(cross),groups=[[q['name'] for q in g] for g in groups])
        if key=='matte':
            shared=set(q['id'] for g in cross for q in g)
            h=np.array([q['split']!='train' and q['id'] not in shared for q in items])
            ink=a[h]!=16
            arr['disjointHeldMasks']=dict(count=int(h.sum()),ink=float((a[h][ink]==b[h][ink]).mean()),
                  exact=float((a[h]==b[h]).mean()),iou=float(((a[h]<16)&(b[h]<16)).sum()/((a[h]<16)|(b[h]<16)).sum()))
    used=np.bincount(c.ravel(),minlength=len(p))
    mean_confidence=p.max(-1).mean((1,2)); arr['motifs']=dict(active=int(np.count_nonzero(used)),emptyIDFraction=float(used[0]/used.sum()),
            meanPosterior=float((used@mean_confidence)/used.sum()),mattePosterior=float(p[0,:,:,16].mean()))
    return arr
def quantization(items,a,b):
    lut,dist=palette()
    raw=np.memmap(HOME/'raw/states.u8',mode='r',dtype='u1',shape=(len(VOC['objects']),len(SEEDS),64,96))
    weighted=[];rows0=[]
    for q,x,rec in zip(items,a,b):
        j=q['sourceId'];z=raw[j-1];ink=x!=16
        ids,counts=np.unique(z[z>=8]-8,return_counts=True)
        err=dist[j,ids]
        weighted.append([counts@err,counts.sum()])
        rows0.append(dict(name=q['name'],id=q['id'],rawSlots=len(ids),inkColors=len(np.unique(x[ink])),
            decodedColors=len(np.unique(rec[ink])),inkAgreement=float((x[ink]==rec[ink]).mean()),
            meanOKLab=float(counts@err/counts.sum()),uniqueSeeds=len({digest(v.tobytes()) for v in z}),
            uniqueRemappedSeeds=len({digest(lut[j][v].tobytes()) for v in z}),
            uniqueMasks=len({digest((v>=8).tobytes()) for v in z})))
    dump('fidelity.jsonl',rows0)
    e,n=np.sum(weighted,axis=0)
    return dict(meanOKLab=float(e/n),rawSlots=dict(Counter(q['rawSlots'] for q in rows0)),
         inkColors=dict(Counter(q['inkColors'] for q in rows0)),decodedColors=dict(Counter(q['decodedColors'] for q in rows0)),
         uniqueSeeds=dict(Counter(q['uniqueSeeds'] for q in rows0)),uniqueRemappedSeeds=dict(Counter(q['uniqueRemappedSeeds'] for q in rows0)),
         uniqueMasks=dict(Counter(q['uniqueMasks'] for q in rows0)),
         worst10=sorted(rows0,key=lambda q:q['inkAgreement'])[:10])
CONTEXT=[('in the mountains','mountains',None),('in the city at sunset','city','sunset'),('in a forest at night','forest','night'),
         ('in space','space',None),('by the lake at sunrise','lake','sunrise'),('by the harbor','harbor',None),
         ('underwater','underwater',None),('in the ocean','ocean',None)]
def contexts(items):
    r=Release('hd',False)
    result={};fail=[]
    for color,attr in [('',0),('blue ',5)]:
        for tail,scene,illum in CONTEXT:
            sceneId=1+VOC['scenes'].index(scene)
            bank=(len(VOC['scenes'])+1+VOC['lights'].index(illum)) if illum else sceneId
            changes=Counter();total=0
            for q in items:
                source=q['sourceId']
                for form in q['spellings']:
                    article='an ' if (color+form)[0] in 'aeiou' else 'a '
                    text=article+color+form+' '+tail
                    v=r.parse(text+' 0107');total+=1
                    expected=[1,7,attr,source]+[0]*6+[bank,sceneId,0,0]
                    if v==expected:changes['exact']+=1;continue
                    changes['failed']+=1
                    diffs=[]
                    for name,wrong in [('object',v[3]!=source),('scene',v[11]!=sceneId),('light',v[10]!=bank),
                            ('extra',any(v[4:10])),('color',v[2]!=attr),('layout',v[12]!=0),('camera',v[13]!=0)]:
                        if wrong:changes[name]+=1;diffs.append(name)
                    fail.append(dict(id=q['id'],text=text,expected=expected,actual=v,changes=diffs))
            result[(color or 'default ')+'| '+tail]=dict(total=total,**dict(changes))
    dump('parser-errors.jsonl',fail)
    summary=Counter()
    for m in result.values():summary.update(m)
    return dict(total=dict(summary),rows=result,failureDigest=sha(HOME/'parser-errors.jsonl'))
def main():
    entries,a,b,c,p=contracts()
    obj=dict(lineage=lineage(entries),counts=dict(Counter(v['placement'] for v in entries)),
             duplicates=duplicates(entries,a,b,c,p),quantization=quantization(entries,a,b))
    obj['parser']=contexts(entries)
    save(HOME/'audit.json',obj)
    print(obj['lineage']['counts'],obj['counts'],obj['parser']['total'])
    print({k:v.get('distinct',v) for k,v in obj['duplicates'].items()})
    print({k:v for k,v in obj['quantization'].items() if k!='worst10'})
if __name__=='__main__':main()
