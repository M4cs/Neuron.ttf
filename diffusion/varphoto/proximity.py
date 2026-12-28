"""Compare final native frames against the union of the three TRAIN pools.
This is a whole-image proximity measurement, not an originality certificate.
Also quantify how closely the student tracks its offline Gaussian examples.
"""
from candidates import *
import hashlib
def average(x):
    return x.reshape(-1,64,2,96,2,3).mean((2,4),dtype='f')
def training():
    a=read(STORE/'vista/provenance.json')['training']
    b=read(STORE/'vista/refine/control1/provenance.json')['data']
    assert a['seen']==a['total'] and all(v['minimum']>=1 for v in b['coverage'].values())
    assert a['flowers']['trainIds']==b['flowers']['trainIds']
    views=[];identities=set();seen=set();recs=set()
    for name,subset in [('flowers',a['flowers']),('pd12/ready',a['commons']),('pd12/focused',b['commons'])]:
        d=STORE/name
        assert sha((d/'rows.json').read_bytes())==subset['rows']
        rows=read(d/'rows.json')
        mm=np.load(d/'pixels.npy',mmap_mode='r')
        assert mm.shape[1:]==(128,192,3)
        src=hashlib.sha256()
        for j in subset['trainIds']:
            row=rows[j];assert j==row['index'] and row['split']=='train'
            key=row['resized'];raw=mm[j]
            assert sha(raw)==key
            src.update(raw)
            if name=='flowers':identities.add(('tf',j))
            else:
                identities.add(('commons',row['sha256']))
                recs.add(row['record'])
            if key in seen:continue
            seen.add(key)
            views.append(raw.copy())
        assert src.hexdigest()==subset['trainHash']
    d=STORE/'portrait/study'
    portraits=read(d/'inputs.json')
    mm=np.load(d/'raw.npy',mmap_mode='r')
    assert sha(mm)==portraits['sha']
    faces=[mm[i] for i,r in enumerate(portraits['inputs']) if r['usable']]
    assert all(r['source'] in recs for r in portraits['inputs'] if r['usable'])
    counts=dict(photos=len(identities),flower=len(a['flowers']['trainIds']),commonsRecords=len(recs),
                uniqueFullCrops=len(views),additionalAligned=len(faces),originalFit=a['total'],
                secondFit=sum(len(b[k]['trainIds']) for k in ('flowers','commons')))
    print('Union of TRAIN',counts,flush=True)
    return counts,np.stack(views),np.stack(faces)
def neighborhoods(m):
    bank=PH/m['shortlist']
    meta=read(bank/'result.json')
    assert m['digests']==meta['digests']
    buf=[]
    for j,digest in enumerate(m['digests']):
        v=np.load(bank/f'latent{j:03}.npy')
        assert sha(v)==digest and v.shape==(19,16,64,96,3)
        buf.append(v)
    return np.stack(buf).transpose(1,0,2,3,4,5).reshape(-1,64,96,3)
def quant(v):return dict(zip(('min','p10','median','p90','max'),np.percentile(v,[0,10,50,90,100]).tolist()))
def stats(query,bank):
    device='cuda'
    torch.backends.cuda.matmul.allow_tf32=False
    def rgb(x):return torch.as_tensor(x,device=device,dtype=torch.float32).reshape(len(x),-1)-127.5
    def low(x):
        h,w=x.shape[1:3]
        y=x.reshape(len(x),16,h//16,24,w//24,3).mean((2,4),dtype='f')@np.array([.299,.587,.114],'f')
        z=torch.as_tensor(y.reshape(len(x),-1),device=device)
        return torch.nn.functional.normalize(z-z.mean(-1,keepdim=True))
    assert query.shape[1:]==bank.shape[1:]
    n=len(query);s=len(bank)
    vals=torch.full((n,),torch.inf,device=device)
    arg=torch.zeros((n,),dtype=torch.long,device=device)
    high=torch.full((n,),-torch.inf,device=device)
    mirror=torch.zeros_like(arg)
    z=rgb(query)
    gray=low(query)
    for start in range(0,s,128):
        source=bank[start:start+128]
        for j,x in enumerate([source,np.ascontiguousarray(source[:,:,::-1])]):
            x0=rgb(x)
            score=(x0*x0).sum(-1)[None,:]-2*(z@x0.T)
            result,ix=score.min(-1)
            arg=torch.where(result<vals,ix+start+s*j,arg)
            vals=vals.minimum(result)
            match,idx=(gray@low(x).T).max(-1)
            mirror=torch.where(match>high,idx+start+s*j,mirror)
            high=high.maximum(match)
    ids=arg.cpu().numpy()
    # Recompute each selected distance in float64.
    error=[]
    for i,j in enumerate(ids):
        x=bank[j%s]
        if j>=s:x=x[:,::-1]
        error.append(float(np.sqrt(np.mean((x.astype('d')-query[i])**2))))
    return dict(size=s,exact=int(np.sum(np.asarray(error)==0)),rgbRMSE=quant(error),lumaCorrelation=quant(high.cpu().numpy()),
                slots=ids.tolist(),error=error,graySlots=mirror.cpu().tolist(),correlations=high.cpu().tolist())
def main(folder):
    configure();init()
    d=PH.parent/'comparisons'/folder
    info=read(d/'result.json')
    name=list(info['fonts'])[-1]
    assert sha((PH/name/'Latent.ttf').read_bytes())==info['fonts'][name]
    m=read(PH/name/'components.json')['teacher']
    x=np.load(d/'native.npy',mmap_mode='r')
    assert sha(x)==info['digest'] and x.shape==(2,19,32,128,192,3) and not m['check']
    counts,train,faces=training()
    native=np.array(x[-1]).reshape(-1,128,192,3)
    q=average(native)
    data=neighborhoods(m)
    allviews=np.concatenate([average(train),faces.astype('f')])
    result=dict(study=name,counts=counts,font=info['fonts'][name],digest=info['digest'],n=len(q),
             note='Horizontal mirrors included, slot modulo pool size. RGB RMSE on a 0 to 255 scale. 24 by 16 centered luma correlation. Whole-frame only.')
    for label,test,pool in [('train192',native,train),('train96',q,allviews),('responses96',q,data)]:
        r=stats(test,pool)
        print(label,r['size'],'exact',r['exact'],'RGB RMSE',r['rgbRMSE'],'luma r',r['lumaCorrelation'],flush=True)
        result[label]=r
    put(d/'proximity.json',result)
    page=Image.new('RGB',(6*201+16,52+5*170),'#10242b')
    g=ImageDraw.Draw(page)
    def text(x,y,t,size=14):g.text((x,y),t,fill='#effffb',font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',size))
    text(12,8,'Closest RGB matches to the actual font    /    Each row shows two triples    /    Native, TRAIN photograph, Gaussian teacher response',16)
    for pos,i in enumerate(np.argsort(result['train96']['error'])[:10]):
        ox=12+603*(pos%2);oy=38+170*(pos//2)
        text(ox,oy,f"{info['prompts'][i//32]}     seed {i%32}      |      nearest TRAIN {result['train96']['error'][i]:.1f}      |     nearest response {result['responses96']['error'][i]:.1f}")
        page.paste(Image.fromarray(native[i]),(ox,oy+22))
        for col,(key,b) in enumerate([('train96',allviews),('responses96',data)],1):
            j=result[key]['slots'][i]
            a=b[j%len(b)]
            img=Image.fromarray((a if j<len(b) else a[:,::-1]).round().astype('u1'))
            page.paste(img.resize((192,128),Image.Resampling.NEAREST),(ox+201*col,oy+22))
    text(12,page.height-24,'Private whole-frame comparison     /     TF Flowers CC BY 2.0    ·    PD12M Commons CC0    ·    Adjacent credits    /    Distances measured at 96 × 64')
    page.save(d/'nearest.png')
if __name__=='__main__':main(sys.argv[1])
