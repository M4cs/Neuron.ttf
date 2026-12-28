"""Unfiltered common-seed draws, compositional tests and color readout. Private study."""
from wide_filter import *
from wide_prompts import HUES,SCENES
from wide_terms import DISPLAY
import argparse,itertools,time,io
from PIL import ImageDraw, ImageFont
WANT='fox bicycle frog castle rainbow bus tiger lighthouse apple mushroom house windmill motorcycle pizza moon elephant lake zebra'.split()
MATCHED=[('bus','red'),('bicycle','blue'),('bridge','night'),('house','snow'),('castle','snow')]
REFERENCE=4288245
def verify_name(v):
    if not re.fullmatch('[a-z0-9-]+',v):raise ValueError(v)
    return v
def notices(data,d):
    for n in ['TF-FLOWERS-CREDITS.txt','COMMONS-CREDITS.txt','LICENSE-Metadata.txt']:
        shutil.copyfile(WIDE/data/n,d/n)
def font(size,bold=False):
    for name in (('segoeuib.ttf' if bold else 'segoeui.ttf'),'DejaVuSans.ttf'):
        try:return ImageFont.truetype(name,size)
        except OSError:pass
    return ImageFont.load_default()
def sheet(path,images,labels,title,legend,scale=2,footer=None):
    assert len(images)==len(labels)
    rows=len(images);cols=len(images[0])
    h,w=images.shape[-3:-1]
    h*=scale;w*=scale
    sx=148
    bg='#111b20';ink='#f5f2e6';mint='#89e4be'
    pic=Image.new('RGB',(sx+14+cols*(w+5),104+rows*(h+6)+32),bg)
    d=ImageDraw.Draw(pic)
    d.text((14,7),title,fill=ink,font=font(23,True))
    d.text((15,42),legend,fill=mint,font=font(15))
    for j in range(cols):d.text((sx+j*(w+5),72),'Seed '+str(j+1),fill='#b2bcc3',font=font(13))
    for i,label in enumerate(labels):
        y=99+i*(h+6)
        d.text((14,y+h//2-11),label,fill=ink,font=font(15,True))
        for j,arr in enumerate(images[i]):
            pic.paste(Image.fromarray(arr).resize((w,h),Image.Resampling.NEAREST),(sx+j*(w+5),y))
    d.text((14,pic.height-30),footer or 'Private training study    /    PD12M Commons, catalog CC0    /    TF Flowers CC BY 2.0    /    Notices in this folder',fill='#a8bcbd',font=font(13))
    pic.save(path)
def labels(m):
    return [DISPLAY.get(x,x) for x in m]
def pairs(names,attrs):
    ps=[(n,None) for n in names]
    if attrs:ps.extend((n,a)for n,a in MATCHED if n in names)
    return ps
def common_samples(net,ps,seeds,steps,cfg):
    import varvista
    from varvista import draw
    jobs=[(k,a,j) for k,a in ps for j in seeds]
    raws=[]
    for i in range(0,len(jobs),40):
        chunk=jobs[i:i+40]
        params={}
        if net.attributes:
            params=dict(view=[a if a in HUES else None for _,a,_ in chunk],setting=[a if a in SCENES else None for _,a,_ in chunk])
        raws.append(draw(net,[k for k,_,_ in chunk],[j for _,_,j in chunk],steps=steps,cfg=cfg,**params))
    return np.concatenate(raws).reshape(len(ps),len(seeds),64,96,3)
def setup():
    import torch
    torch.set_num_threads(1)
    torch.cuda.set_per_process_memory_fraction(.37)
    torch.backends.cuda.matmul.allow_tf32=True;torch.backends.cudnn.allow_tf32=True
def embed(enc,pix):
    import torch
    z=[];s=[]
    for i in range(0,len(pix),64):
        batch=[Image.fromarray(r)for r in pix[i:i+64]]
        v=enc.photos(batch);z.append(v.cpu().numpy());s.append(enc.predict(v).cpu().numpy())
    return np.concatenate(z),np.concatenate(s)
def col_metric(pix,cue):
    a=pix.astype('f');r,g,b=a.transpose(3,0,1,2)
    if cue=='blue':return (b-(r+g)/2).mean((1,2))
    if cue=='red':return (r-(b+g)/2).mean((1,2))
    if cue=='night':return -a.mean((1,2,3))
    if cue=='snow':return ((a.min(-1)>170)&(np.ptp(a,axis=-1)<42)).mean((1,2))*100
def measure(enc,ps,seeds,x,root,prefix):
    def pdist(v,metric='euclidean'):
        i,j=np.triu_indices(len(v),k=1)
        if metric=='cosine':
            u=v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-6)
            return 1-(u[i]*u[j]).sum(1)
        return np.linalg.norm(v[i]-v[j],axis=1)
    names=[k for k,a in ps if a is None]
    targets=[enc.groups.index(k) for k in names]
    z,score=embed(enc,x.reshape(-1,64,96,3))
    np.savez(root/'assessment.npz',features=z.astype('f2'),scores=score,keys=enc.groups)
    s=score[:,targets].reshape(len(ps),len(seeds),-1)
    a=s.argmax(2)
    rows=[];hit=[]
    for i,(name,cue)in enumerate(ps):
        v=names.index(name);ok=a[i]==v
        pix=x[i]
        pr=pix.reshape(len(pix),8,8,12,8,3).mean((2,4))
        rm=pdist(pr.reshape(len(pix),-1))/(12*8*3)**.5
        gr=pr@np.array([.299,.587,.114])
        center=(gr-gr.mean((1,2),keepdims=True)).reshape(len(gr),-1)
        shape=pdist(center,'cosine')
        rec=dict(key=name,cue=cue,top=int(ok.sum()),top3=int((s[i].argsort(1)[:,-3:]==v).any(1).sum()),hits=ok.tolist(),
             confusion=collections.Counter(names[t] for t in a[i] if t!=v).most_common(3),rms=float(np.median(rm)),
             shape=float(np.nanmedian(shape)),close=int((shape<.05).sum()),margin=float(np.median(s[i,:,v]-np.delete(s[i],v,1).max(1))))
        if cue:
            d=col_metric(pix,cue)-col_metric(x[v],cue)
            rec.update(cueDelta=float(np.median(d)),moves=int((d>0).sum()))
        rows.append(rec)
    summary={}
    for part,subset in [('existing',rows[:len(ORIGINAL)]),('new',rows[len(ORIGINAL):len(names)]),('pairs',rows[len(names):])]:
        if not subset:continue
        summary[part]=dict(n=len(subset)*len(seeds),correct=sum(i['top'] for i in subset),top3=sum(i['top3'] for i in subset),
                    any=sum(i['top']>0 for i in subset),medianShape=round(float(np.median([i['shape'] for i in subset])),3))
    g.put(root/'scores.json',dict(panel=prefix,summary=summary,rows=rows))
    print(prefix,summary,flush=True)
    for r in rows[len(names):]:print(r['key'],r['cue'],'hits',r['top'],'moves',r['moves'],'median',round(r['cueDelta'],2),flush=True)
def inspect(a):
    import varvista as p,torch
    setup()
    run=WIDE/verify_name(a.run)
    note=g.read(run/'run.json')
    seeds=np.random.default_rng(a.seed).choice(86000000,size=a.n,replace=False).tolist()
    enc=None
    for step in a.step:
        src=run/f'ema-{step:05}.pt'
        assert src.is_file()
        net=p.load(src)
        names=list(net.classes)
        assert names==note['labels']
        ps=pairs(names,bool(net.attributes))
        root=run/f'panel-{step:05}-{a.seed}-{a.n}-{a.steps}-{a.cfg}'
        root.mkdir(exist_ok=True)
        notes=dict(step=step,model=g.sha(src.read_bytes()),names=names,ps=[list(k)for k in ps],seeds=seeds,steps=a.steps,cfg=a.cfg)
        if (root/'inputs.json').exists():assert g.read(root/'inputs.json')==notes
        else:g.put(root/'inputs.json',notes)
        notices(note['settings']['data'],root)
        start=time.monotonic()
        if (root/'frames.npy').is_file():x=np.load(root/'frames.npy')
        else:
            x=common_samples(net,ps,seeds,a.steps,a.cfg)
            np.save(root/'frames.npy',x)
        del net
        print(src.name,x.shape,round(time.monotonic()-start,1),'s',flush=True)
        example=[k for k in WANT if k in names][:10]
        label=f'Offline teacher at {step:,} updates    /    first {min(6,a.n)} seeds in order    /    unfiltered 96 × 64 draws'
        sheet(root/'first.png',x[[names.index(k) for k in example],:6],example,'Photographic diffusion    /    New subjects',label)
        if len(ps)>len(names):
            both=[i for i in range(len(names),len(ps))for i in (names.index(ps[i][0]),i)]
            sheet(root/'pairs.png',x[both,:6],[' '.join(v for v in (ps[i][1],ps[i][0])if v)for i in both],'Shared modifiers    /    Same starting noise',label)
        for j in range(0,len(names),14):
            sheet(root/f'all-{j:02}.png',x[j:j+14,:6],labels(names[j:j+14]),'Photographic diffusion    /    All categories',label)
        if not a.images_only:
            if enc is None:enc=install()
            measure(enc,ps,seeds,x,root,src.name)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('run');p.add_argument('step',type=int,nargs='+')
    p.add_argument('--n',type=int,default=16);p.add_argument('--seed',type=int,default=REFERENCE)
    p.add_argument('--steps',type=int,default=32);p.add_argument('--cfg',type=float,default=3.5)
    p.add_argument('--images-only',action='store_true')
    inspect(p.parse_args())
