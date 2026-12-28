"""Statistical review of a stratified cluster sample. No images are authorized for distribution."""
from decode import ROOT,OUT,data,digest
from collections import Counter,defaultdict
import itertools,numpy as np,re,json
def save(path,d):path.write_bytes((json.dumps(d,indent=2,sort_keys=True,allow_nan=False)+'\n').encode())
def duplicate_info(rr,x):
    m=x[...,3]>0
    groups=defaultdict(list)
    for i,r in enumerate(rr):groups[r['subject']].append(i)
    a,b=np.array([pair for ids in groups.values() for pair in itertools.combinations(ids,2)],int).T
    best_iou=np.zeros(len(a))
    best_ink=np.full(len(a),256.)
    candidate=np.zeros(len(a),bool)
    for y in (x,x[:,:,::-1]):
        for i in range(0,len(a),4096):
            s=slice(i,i+4096)
            u,v=x[a[s]],y[b[s]]
            mask=(u[...,3]>0)|(v[...,3]>0)
            intersect=(u[...,3]>0)&(v[...,3]>0)
            size=mask.sum((1,2))
            iou=intersect.sum((1,2))/size
            # Transparent mismatch contributes 255 per channel. Shared foreground is mean absolute RGB error.
            error=np.abs(u[...,:3].astype('int16')-v[...,:3]).mean(-1)
            delta=np.where(intersect,error,np.where(mask,255,0)).sum((1,2))/size
            candidate[s]|=(iou>=.90)&(delta<=20)
            best_iou[s]=np.maximum(best_iou[s],iou)
            best_ink[s]=np.minimum(best_ink[s],delta)
    rows=[(int(a[i]),int(b[i]),float(best_iou[i]),float(best_ink[i])) for i in np.flatnonzero(candidate)]
    save(OUT/'near.json',rows)
    def canonical(mask):
        return min(np.packbits(mask).tobytes(),np.packbits(mask[:,::-1]).tobytes())
    signatures=[canonical(p) for p in m]
    seen=set()
    masks=set()
    visible=set()
    for i,r in enumerate(rr):
        seen.add(r['rgba'])
        masks.add(signatures[i])
        v=np.where(x[i,:,:,3:]!=0,x[i],0)
        visible.add(min(v.tobytes(),v[:,::-1].tobytes()))
    return dict(withinSubjectPairs=len(a),near=len(rows),nearCrossSplit=sum(rr[i]['split']!=rr[j]['split'] for i,j,_,_ in rows),
                sameOrMirroredMaskExcess=len(rr)-len(masks),sameOrMirroredVisibleExcess=len(rr)-len(visible),
                exactRGBAExcess=len(rr)-len(seen),similarShapePairs=int((best_iou>=.9).sum()))
def summary(rr,x):
    result={}
    for source in ['train','validation','all']:
        idx=np.array([i for i,r in enumerate(rr) if source=='all' or r['split']==source])
        sample=[rr[i] for i in idx]
        counts=Counter(r['subject'] for r in sample)
        values=np.array(list(counts.values()))
        n=len(sample)
        alpha=x[idx,...,3]
        fill=(alpha>0).mean((1,2))
        result[source]=dict(n=n,distinctSubjects=len(values),distinctCaptions=len({r['caption'] for r in sample}),
            quartiles=np.percentile(values,[0,25,50,75,100]).tolist(),top10share=sum(v for _,v in counts.most_common(10))/n,
            singletonSubjects=int((values==1).sum()),atLeast3=int((values>=3).sum()),atLeast5=int((values>=5).sum()),
            atLeast10=int((values>=10).sum()),empty=int((fill==0).sum()),opaque=int((fill==1).sum()),
            fillPercentiles=np.percentile(fill,[1,25,50,75,99]).tolist(),meanVisible=float(fill.mean()),
            alphaValues=np.unique(alpha).astype(int).tolist(),top=counts.most_common(8))
    seen={r['subject'] for r in rr if r['split']=='train'}
    result['validation']['unseenSubjectRows']=sum(r['split']=='validation' and r['subject'] not in seen for r in rr)
    result['duplicates']=duplicate_info(rr,x)
    terms=r'mario|luigi|pokemon|pikachu|kirby|minecraft|creeper|sonic|yoshi|pac[ -]?man|zelda|disney|sanrio|gundam|batman|spongebob|marvel|lego|nintendo|star wars|spider[ -]?man|transformers|ferrari|bmw|iphone|apple logo'
    matches=[i for i,r in enumerate(rr) if re.search(r'\b(?:'+terms+r')\b',r['caption'],re.I)]
    save(OUT/'keywords.json',matches)
    result['keywordHits']=len(matches)
    result['format']='uint8 RGBA, native 16x16, upstream Parquet order within sampled groups'
    result['labels']=digest((OUT/'sample.jsonl').read_bytes())
    result['pixels']=digest((OUT/'sample.u8').read_bytes())
    result['manifest']=digest((ROOT/'sample-manifest.json').read_bytes())
    save(ROOT/'audit.json',result)
    print('stats',result['train'],'duplicates',result['duplicates'],'flagged',len(matches),flush=True)
if __name__=='__main__':summary(*data())
