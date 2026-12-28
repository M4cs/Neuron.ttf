"""Deduplication, group-disjoint split, reproducible crops and source receipts.
The blind holdout is assigned as whole connected components of known authors,
known capture groups, and strong visual similarities. Unknown authors stay unknown.
"""
from gather import *
import numpy as np
from scipy.fft import dctn
from PIL import ImageDraw,ImageFont
class Families:
    def __init__(self,n):self.parent=list(range(n))
    def root(self,i):
        while self.parent[i]!=i:
            self.parent[i]=self.parent[self.parent[i]];i=self.parent[i]
        return i
    def join(self,i,j):
        a=self.root(int(i));b=self.root(int(j))
        if a!=b:self.parent[max(a,b)]=min(a,b)
def material(r,config):
    path=prefix(r)
    if r['crop']==0:
        b=path.with_suffix('.rgb').read_bytes()
    else:
        hi=path.with_suffix('.hi').read_bytes()
        assert sha(hi)==r['large']
        b=Image.frombytes('RGB',(384,256),hi).crop(config['windows'][r['crop']]).resize((192,128),Image.Resampling.LANCZOS).tobytes()
    assert sha(b)==r['resized'] and r['source']=='Wikimedia Commons' and r['license']==LICENSE
    return np.frombuffer(b,dtype='u1').reshape(128,192,3)
def sign(u):
    coef=dctn(u,axes=(1,2),norm='ortho')[:,:8,:8].reshape(len(u),-1)[:,1:]
    return coef>np.median(coef,1)[:,None]
def dedup(rows,pix,z,v):
    n=len(rows)
    duplicate=Families(n);related=Families(n)
    by=collections.Counter()
    for key in ['owner','session','resized','source192','sha256','record','md5']:
        lookup={}
        for i,r in enumerate(rows):
            x=r[key]
            if x:
                if x in lookup:
                    related.join(i,lookup[x])
                    if key not in ('owner','session'):duplicate.join(i,lookup[x])
                    by[key]+=1
                else:lookup[x]=i
    luma=pix.reshape(n,32,4,32,6,3).mean((2,4),dtype='f')@np.array([.299,.587,.114],'f')
    a=sign(luma).astype('f')*2-1
    b=sign(luma[:,:,::-1]).astype('f')*2-1
    tiny=pix.reshape(n,8,16,12,16,3).mean((2,4),dtype='f')
    z=z.astype('f');v=v.astype('f')
    z/=np.linalg.norm(z,axis=1,keepdims=True);v/=np.linalg.norm(v,axis=1,keepdims=True)
    links=[]
    for lo in range(0,n,320):
        s=slice(lo,min(n,lo+320))
        sim=np.maximum(z[s]@z.T,v[s]@v.T)
        h=(63.-np.maximum(a[s]@a.T,a[s]@b.T))*.5
        ii,jj=np.nonzero(((sim>.926)|(h<=7))&(np.arange(n)[None,:]>np.arange(s.start,s.stop)[:,None]))
        for i,j in zip(ii,jj):
            corr=float(sim[i,j]);bits=int(h[i,j]);i+=lo
            u=tiny[i];w=tiny[j]
            error=float(min(((u-w)**2).mean(),((u-w[:,::-1])**2).mean())**.5)
            twin=bool(corr>.981 or (bits<=5 and error<19) or (corr>.952 and error<14))
            if twin or corr>.938 or bits<=5 or (bits<=7 and corr>.89):
                related.join(i,j)
                if twin:duplicate.join(i,j)
                by['visualNear' if twin else 'visualLink']+=1
                links.append(dict(i=int(i),j=int(j),cos=round(corr,6),h=bits,rgb=round(error,3),duplicate=twin))
    choice={};linksBy=collections.defaultdict(list)
    for i,r in enumerate(rows):
        linksBy[related.root(i)].append(r['record'])
        h=duplicate.root(i)
        if h not in choice or r['rating']>rows[choice[h]]['rating']:choice[h]=i
    hashGroup={k:sha(('Commons/1/'+','.join(sorted(keys))).encode())[:24] for k,keys in linksBy.items()}
    kept=sorted(choice.values())
    for i,r in enumerate(rows):
        r['group']=hashGroup[related.root(i)]
        r['duplicateOf']=rows[choice[duplicate.root(i)]]['record']
    return kept,links,by
def partition(rows,labels):
    # Use category totals only when balancing. No images inform holdout selection.
    hist=collections.defaultdict(lambda:np.zeros(len(labels),'i4'))
    for r in rows:hist[r['group']][labels.index(r['tag'])]+=1
    groups=sorted(hist)
    bins=np.array([hist[i] for i in groups])
    target=bins.sum(0)*.14
    rng=np.random.default_rng(472911)
    options=(rng.random((768,len(groups)),dtype=np.float32)<.14)
    totals=options.astype('i4')@bins
    loss=(((totals-target)/np.maximum(target,1))**2).sum(1)
    loss+=((totals<3)|(totals>=bins.sum(0)*.45)).sum(1)*3
    sel=options[loss.argmin()]
    order=rng.permutation(len(groups))
    count=(sel.astype('i4')@bins)
    for g in order:
        alt=count+(-1 if sel[g] else 1)*bins[g]
        d=((alt-target)**2-(count-target)**2)/np.maximum(target,1)**2
        if d.sum()<-1.e-10 and np.all((alt>=2)|(count<2)):
            sel[g]=not sel[g];count=alt
    held=set(np.array(groups)[sel])
    return ['test' if r['group'] in held else 'train' for r in rows]
def preview(d,labels,rows,x,name='training'):
    # Provide even class coverage sorted by match confidence. No held images.
    selected=[]
    page=Image.new('RGB',(1080,len(labels)*93+63),'#111b22')
    text=ImageDraw.Draw(page)
    labelFont=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',17)
    small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',14)
    text.text((10,7),'TRAINING SAMPLE     /     Wikimedia Commons · PD12M · CC0     /     Scores from low to high',font=labelFont,fill='#fcf5eb')
    for k,title in enumerate(labels):
        search=sorted([r for r in rows if r['tag']==title and r['split']=='train'],key=lambda r:r['score'])
        y=k*93+38
        text.text((10,y+30),title,font=small,fill='#8ae6cb')
        for j,i in enumerate(np.linspace(0,len(search)-1,8).astype('i4')):
            r=search[i]
            im=Image.fromarray(x[r['index']]).resize((120,80),Image.Resampling.LANCZOS)
            page.paste(im,(86+124*j,y))
            selected.append(r['record'])
    text.text((10,page.height-20),'Source credits and identifiers are in the accompanying CREDITS.txt. These are training photographs.',font=small,fill='#cee2df')
    page.save(d/(name+'.png'));put(d/(name+'.json'),selected)
def build(trial,key,reject=None):
    assert re.fullmatch('[a-z0-9-]+',key)
    src=ROOT/'runs'/trial/'aim'
    d=ROOT/key;d.mkdir(exist_ok=True)
    assert not (d/'frozen.json').exists()
    cfg=read(src/'model.json')
    labels=cfg['classes']
    incoming=load(src/'review.jsonl')
    rejected=set(read(ROOT/reject)) if reject else set()
    selected=[i for i,r in enumerate(incoming) if r['disposition']=='keep' and r['record'] not in rejected]
    rows=[incoming[i] for i in selected]
    z=np.load(src/'z.npy')[selected];v=np.load(src/'original.npy')[selected]
    print('Materializing',len(rows),'of',len(incoming),flush=True)
    data=np.stack([material(r,cfg) for r in rows])
    keep,links,causes=dedup(rows,data,z,v)
    audit=dict(checked=len(incoming),reviewed=len(rows),kept=len(keep),rejectedByInspection=sorted(rejected),causes=causes,links=links,source=sha((src/'review.jsonl').read_bytes()),
         input=[(r['record'],r['duplicateOf'],r['group']) for r in rows])
    put(d/'audit.json',audit)
    rows=[rows[i] for i in keep]
    pixels=np.ascontiguousarray(data[keep]);del data
    split=partition(rows,labels)
    for j,r in enumerate(rows):
        r.update(index=j,category=r['tag'],split=split[j])
    for field in ['group','owner','session','source192','resized','sha256','record','md5']:
        a={r[field] for r in rows if r['split']=='train' and r[field]}
        b={r[field] for r in rows if r['split']=='test' and r[field]}
        assert a.isdisjoint(b),field
    assert len({r['resized'] for r in rows})==len(rows)
    results={}
    for k in labels:
        b=[r for r in rows if r['tag']==k]
        a=[r for r in b if r['split']=='train']
        groups=collections.Counter(r['group'] for r in a)
        results[k]=dict(train=len(a),test=len(b)-len(a),unknownOwners=sum(not r['owner'] for r in b),
           groups=len(groups),testGroups=len({r['group'] for r in b if r['split']=='test'}),maxBurst=max(groups.values()),effective=sum(min(4,m) for m in groups.values()))
        print(k,len(a),len(b)-len(a),'groups',len(groups),'largest',max(groups.values()),flush=True)
    record=dict(classes=labels,version=VERSION,source='Spawning/PD12M · Wikimedia Commons only',license=LICENSE,
        inputCount=len(incoming),beforeDedup=len(selected),kept=len(keep),train=split.count('train'),test=split.count('test'),
        transform='JPEG draft RGB, exif orientation, Lanczos center-fit, one of seven source crops selected with SigLIP 2',
        split='Group assigned after duplicate and session grouping. Multi-label group balance by count only. No guarantee for unknown creators.',
        stats=results,tp='train/test target 86/14, balanced per class when possible',pixelHash=sha(pixels),sourceDigest=audit['source'],audit=sha((d/'audit.json').read_bytes()))
    np.save(d/'pixels.npy',pixels)
    put(d/'rows.json',rows);put(d/'index.json',record)
    credits=['Training subset · Wikimedia Commons photos marked CC0 by the PD12M metadata.',
             'Collection: Spawning/PD12M, revision '+VERSION,
             'https://huggingface.co/datasets/Spawning/PD12M',
             'Jordan Meyer, Nick Padgett, Cullen Miller, Laura Exline. PD12M (2024).',
             'Photo license: '+LICENSE,'Metadata: https://cdla.dev/permissive-2-0/',
             'Local transformations: orientation correction, center fit and a single source crop for offline training.',
             'Public-domain designations originate with the collection. Photographer IDs are not available for every source.',
             'ID, class, source, public link, sha256 of original bytes']
    credits+=['\t'.join([r['record'],r['tag'],r['source'],r['url'],r['sha256']]) for r in rows]
    (d/'CREDITS.txt').write_text('\n'.join(credits)+'\n','utf8',newline='\n')
    licenseText=(ROOT/'CDLA-Permissive-2.0.txt').read_bytes()
    assert sha(licenseText)=='4531a67d443284d93ffed0803df5b10634aff21c3d77e381f2d48af01d875868'
    (d/'LICENSE-Metadata.txt').write_bytes(licenseText)
    preview(d,labels,rows,pixels)
    print('Done',record['train'],record['test'],record['pixelHash'],flush=True)
if __name__=='__main__':build(*sys.argv[1:])
