"""Select batches of Gaussian neighborhoods for offline teacher compression.
This is a training experiment. No images, scores or seed IDs go into the input.
Raw fixed samples, an independent probe and nearest-neighbor checks are separate.
"""
from vista import *
from encode import *
import math
sys.path.insert(0,str(ROOT.parent/'varwild'))
import semantics
import cv2
from PIL import ImageDraw,ImageFont
semantics.POSSIBLE.update({
'daisy':['white daisy with a yellow center','field of daisies','a close-up of a single daisy'],
'dandelion':['fluffy white dandelion seed head','dandelion clock','yellow dandelion flowers'],
'roses':['a beautiful rose flower','a bunch of roses','a rose bush in bloom'],
'sunflowers':['a blooming sunflower','a sunflower field','big yellow sunflower against the sky'],
'tulips':['a single tulip','blooming tulips','flower beds of tulips'],
'bad':['a blurry out of focus photo','a distorted image with artifacts','a photo with a large watermark'],
'fragment':['a blurry closeup of fur','unrecognizable objects','a tiny object in a field'],
})
def credits(d):
    for file in ['TF-FLOWERS-CREDITS.txt','COMMONS-CREDITS.txt','LICENSE-Metadata.txt']:
        shutil.copyfile(PH/'proof'/file,d/file)
def project(x):
    u=x.astype('f')/255
    k=np.stack([cv2.resize(i,(12,8),interpolation=cv2.INTER_AREA) for i in u])
    return k.reshape(len(k),-1)
def panels(pixels,filename,heading,labels,m=8,scale=1):
    w,h=96*scale,64*scale
    count=len(pixels)
    canvas=Image.new('RGB',(120+m*(w+4)+12,72+(h+6)*count),'#101b23')
    d=ImageDraw.Draw(canvas)
    def label(x,y,s,sz=14,color='#eef4e8'):
        d.text((x,y),s,fill=color,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',sz))
    label(12,9,heading,18)
    for i,(k,row) in enumerate(zip(labels,pixels)):
        label(12,40+i*(h+6)+h//2-9,NAMES[k],15)
        for j,r in enumerate(row[:m]):
            canvas.paste(Image.fromarray(r).resize((w,h),Image.Resampling.NEAREST),(118+j*(w+4),40+i*(h+6)))
    label(12,canvas.height-22,'Offline training only    /    TF Flowers CC BY 2.0   ·   PD12M Commons CC0   ·   See adjacent credits',13,'#97ccbb')
    canvas.save(filename)
def batch_embed(enc,x):
    out=[]
    for start in range(0,len(x),48):
        out.append(enc.photos([Image.fromarray(i) for i in x[start:start+48]]))
    v=torch.cat(out)
    return v.cpu().numpy().astype('f'),enc.predict(v).cpu().numpy().astype('f')
def choose(k,pix,z,s,keys,m):
    i=keys.index(k)
    hard=[keys.index(v) for v in ['bad','unsafe','paper','museum','thing','art','portrait','fragment']]
    bad=s[:,hard].max(1)
    want=s[:,i]
    margin=want-np.delete(s,i,axis=1).max(1)
    # Standardize within family to avoid favoring a particular subject.
    rank=want+.27*margin.clip(-4,8)+.16*(want-bad).clip(-8,10)
    score=(rank-np.median(rank))/(rank.std()+.01)
    q=project(pix)
    ix=[]; bonus=np.zeros(len(s))
    for j in range(m):
        if j:
            sim=(z@z[ix].T).max(1)
            delta=np.sqrt(((q[:,None]-q[ix][None])**2).mean(-1)).min(1)
            bonus=1.8*np.clip((.91-sim)/.20,0,1)+1.35*np.clip(delta/.16,0,1)
            bonus[delta<.04]-=5
        order=score+bonus
        order[ix]=-1000.
        pos=int(order.argmax());ix.append(pos)
    def metrics(mask):
        return dict(n=len(mask),top=int((s[mask].argmax(1)==i).sum()),avg=float(want[mask].mean()),margin=float(margin[mask].mean()),unsafe=int((want[mask]<s[mask,keys.index('unsafe')]).sum()))
    assert len(ix)==len(set(ix))
    return ix,dict(all=metrics(list(range(len(s)))),kept=metrics(ix),top8=metrics(ix[:8]))
def main(a):
    configure();init()
    cv2.setNumThreads(1)
    d=PH/a.study;d.mkdir(exist_ok=True)
    teacher=varvista.OUT/a.checkpoint
    conf=dict(teacher=sha(teacher.read_bytes()),source=teacher.name,steps=a.steps,n=a.n,count=a.count,
             seed=a.seed,cfg=a.cfg,classes=list(NAMES),version=1,
             selection='teacher, no source images, offline only',screen=semantics.CHECKPOINT)
    if (d/'config.json').exists():assert conf==read(d/'config.json')
    put(d/'config.json',conf);credits(d)
    model=varvista.load(teacher)
    assert tuple(NAMES)==tuple(model.classes) and a.count>=a.n
    rng=np.random.default_rng(a.seed)
    # The same noise panel for each subject permits paired semantic control tests.
    ids=rng.choice(84_000_000,a.count,replace=False)+10000000
    guidance=np.resize(np.array(a.cfg,'f'),len(ids))
    enc=semantics.Encoder();d0=time.perf_counter()
    kept=[];raw=[];reports={};allSeeds={}
    for ii,k in enumerate(NAMES):
        save=d/(k+'.npz')
        if not save.exists():
            a0=[]
            for i in range(0,len(ids),40):
                sub=ids[i:i+40].tolist()
                a0.append(varvista.draw(model,[k]*len(sub),sub,steps=a.steps,cfg=guidance[i:i+40].tolist()))
            x=np.concatenate(a0)
            z,s=batch_embed(enc,x)
            np.savez(save,x=x,z=z,s=s,ids=ids,cfg=guidance)
        r=np.load(save)
        x,z,s=r['x'],r['z'],r['s']
        assert np.array_equal(r['ids'],ids) and np.array_equal(r['cfg'],guidance)
        ix,rec=choose(k,x,z,s,enc.groups,a.n)
        allSeeds[k]=[dict(seed=int(ids[j]),cfg=float(guidance[j]),index=int(j)) for j in ix]
        reports[k]=rec
        kept.append(x[ix]);raw.append(x[:8])
        print(k,rec['all']['top'],rec['kept']['top'],'of',a.count,a.n,'time',round(time.perf_counter()-d0,1),flush=True)
    panels(raw,d/'raw.png','Equal Gaussian input per column  /  '+teacher.stem+'  /  before screening',list(NAMES))
    panels(kept,d/'picked.png','Diversified training centers  /  '+teacher.stem+'  /  recognition model filtered',list(NAMES))
    put(d/'selection.json',dict(**conf,selector=semantics.POSSIBLE,decisions=allSeeds,metrics=reports,seconds=time.perf_counter()-d0))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('study');p.add_argument('checkpoint')
    p.add_argument('--n',type=int,default=32);p.add_argument('--count',type=int,default=224)
    p.add_argument('--steps',type=int,default=36);p.add_argument('--seed',type=int,default=9137302)
    p.add_argument('--cfg',nargs='+',type=float,default=[2.0,2.5,3.0,3.5])
    main(p.parse_args())
