"""Select teacher response modes for a private studio fit. The score is used
for curation, never as a validation result. Use CPU Python for this script.
"""
from numerical import *
sys.path.insert(0,str(ROOT.parent/'varwild'))
from quality import Quality
def standard(x):
    return ((x-np.median(x))/(x.std()+1e-5)).clip(-4.,4.)
def coarse(x):
    n,h,w,c=x.shape
    return x.astype('f').reshape(n,8,h//8,12,w//12,c).mean((2,4)).reshape(n,-1)
def rank(rec,k,items,quality,count=32):
    x,z,s,v,ids,scales=[items[q] for q in ('x','z','s','aim','ids','cfg')]
    keys=list(rec['words'])
    y=keys.index(k);logit=s[:,y]
    margin=logit-np.delete(s,y,1).max(1)
    wanted=v[:,:3].mean(1)
    undesired=v[:,3:].max(1)
    clarity=quality.predict(z,k) if k in ('cat','dog','car','bird') else np.zeros(len(s))
    p=coarse(x)
    lum=x@np.array([.3,.6,.1],'f')
    contrast=np.std(lum,axis=(1,2))
    center=lum[:,13:51,25:71]
    level=np.mean(abs(np.diff(center,axis=1)),(1,2))+np.mean(abs(np.diff(center,axis=2)),(1,2))
    # Discourage fly-away textures, bands and speckle, and indecipherable washes.
    visibility=.40*standard(clarity)+.17*standard(np.minimum(contrast,55))+.14*standard(np.minimum(level,22))
    score=.65*standard(wanted-.68*undesired)+.55*standard(logit)+.26*standard(margin.clip(-4,5))+visibility
    # Filter metadata-shaped failures and ambiguous outcomes. Higher scores
    # are *not* human judgments. Keep the unscreened reference alongside.
    score[logit<s[:,keys.index('unsafe')]]=-1.e6
    captured=[];diversity=[]
    for j in range(count):
        vote=score.copy()
        delta=np.full(len(score),300.)
        sim=np.zeros(len(score))
        if captured:
            sim=(z@z[captured].T).max(1)
            delta=np.sqrt(((p[:,None]-p[captured][None])**2).mean(-1)).min(1)
            vote+=1.9*np.clip((.93-sim)/.19,0,1)+1.8*np.clip(delta/47,0,1)
            vote[delta<16]-=5
            vote[sim>.94]-=2.
        vote[captured]=-1.e7
        i=int(np.argmax(vote));assert score[i]>-1.e5
        captured.append(i);diversity.append([float(delta[i]),float(sim[i])])
    choices=[dict(seed=int(ids[i]),cfg=float(scales[i]),index=i) for i in captured]
    info=dict(n=len(x),recognized=int((margin>0).sum()),kept=len(choices),hits=int((margin[captured]>0).sum()),
         avgAim=float(wanted[captured].mean()),margin=float(margin[captured].mean()),minLayout=float(min(a for a,b in diversity)),
         maxSimilarity=float(max(b for a,b in diversity)),acceptance='offline label and subject screen + visual diversity')
    return choices,info,x[captured]
def contact(rows,path):
    w=168;h=112
    pic=Image.new('RGB',(8*(w+5)+15,(h+24)*len(rows)+64),'#13202a')
    d=ImageDraw.Draw(pic)
    d.text((9,8),'Offline Gaussian proposals      /      32 preferred neighborhoods per class      /      training only',font=typography(19,True),fill='#fff7e7')
    for i,(key,start,row) in enumerate(rows):
        for j,img in enumerate(row):
            x=10+(w+5)*j;y=39+(h+24)*i
            pic.paste(Image.fromarray(img).resize((w,h),Image.Resampling.NEAREST),(x,y))
            d.text((x,y+h+1),key+'   '+str(start+j),font=typography(15),fill='#c1e6e2')
    d.text((10,pic.height-23),'TF Flowers CC BY 2.0 / PD12M Commons CC0. Credits with each teacher bank.',fill='#c8c8cb',font=typography(13))
    pic.save(path)
def main(label):
    d=PH/'lumen'/label
    rec=read(d/'run.json')
    bank=read(d/'bank.json')
    fit=Quality();picks={};data={};rows=[]
    for k in bank['labels']:
        path=d/(k+'.npz')
        assert sha(path.read_bytes())==bank['sha'][k]
        with np.load(path) as q:
            picks[k],data[k],shots=rank(rec,k,q,fit)
        for j in range(0,32,8):rows.append((k,j,shots[j:j+8]))
        print(k,data[k],flush=True)
    contact(rows,d/'picks.png')
    put(d/'selection.json',dict(decisions=picks,reports=data,source=rec['config']['model'],teacher=rec['hash'],
        steps=rec['config']['steps'],bank=bank,selector=sha(Path(__file__).read_bytes()),n=32))
if __name__=='__main__':
    for s in sys.argv[1:]:main(s)
