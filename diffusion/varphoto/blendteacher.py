"""Training-only paired guidance. Measure visual transfer across classes.
Each row uses exactly the same initial Gaussian field, the same network,
the same schedule and no input image. Classifier-free score interpolation
can express blended surroundings but does not guarantee object binding.
"""
from candidates import *
from varvista.model import HALF_PI
PAIRS=[
 ('mountain','sunset'),('beach','sunset'),('forest','sunset'),('waterfall','forest'),
 ('ship','sunset'),('ship','mountain'),('airplane','sunset'),('airplane','mountain'),
 ('train','mountain'),('train','forest'),('sunflowers','sunset'),('sunflowers','mountain'),
 ('bird','forest'),('butterfly','daisy'),('cat','forest'),('dog','beach'),
 ('car','mountain'),('panda','forest')]
@torch.inference_mode()
def mix(net,left,right,seeds,weight,steps=36,cfg=2.6,initial=None):
    assert len(left)==len(right)==len(seeds)
    if initial is None:initial=varvista.initial_noise(seeds,'cuda')
    x=initial.float().to('cuda')
    y=torch.tensor([net.null]*len(left)+[net.classes.index(i) for i in left+right],device='cuda')
    alpha=torch.as_tensor(weight,dtype=torch.float32,device='cuda').view(-1,1,1,1)
    scale=torch.as_tensor(cfg,dtype=torch.float32,device='cuda').view(-1,1,1,1)
    for k in range(steps,0,-1):
        t=k/steps
        s=math.sin(HALF_PI*t);a=math.cos(HALF_PI*t)
        sp=math.sin(HALF_PI*(k-1)/steps);ap=math.cos(HALF_PI*(k-1)/steps)
        with torch.autocast(device_type='cuda',dtype=torch.bfloat16):
            v=net(x.repeat(3,1,1,1),torch.full_like(y,t,dtype=torch.float32),y)
        u,l,r=v.chunk(3)
        guide=u+scale*(torch.lerp(l,r,alpha)-u)
        x=ap*(a*x-s*guide).clamp(-1,1)+sp*(s*x+a*guide)
    return (x.permute(0,2,3,1).clamp(-1,1)*127.5+127.5).round().byte().contiguous().cpu().numpy()
def measure(key,checkpoint):
    configure();init()
    home=PH/key
    home.mkdir(exist_ok=True)
    path=varvista.OUT/checkpoint
    net=varvista.load(path)
    seeds=[6120430,8231064,39217618,4943161,10777872,6714563,31913062,19407144]
    factors=[0,.29,.48,1.]
    cfg=dict(generator=sha(path.read_bytes()),source=checkpoint,pairs=[list(x) for x in PAIRS],
      seeds=seeds,weights=factors,steps=32,cfg=2.65)
    if (home/'config.json').exists():assert cfg==read(home/'config.json')
    put(home/'config.json',cfg);credits(home)
    raw=[];start=time.perf_counter()
    for j,(a,b) in enumerate(PAIRS):
        ids=seeds*len(factors);n=len(ids)
        x=mix(net,[a]*n,[b]*n,ids,np.repeat(factors,len(seeds)).tolist(),steps=cfg['steps'],cfg=cfg['cfg'])
        raw.append(x.reshape(len(factors),len(seeds),64,96,3))
        print(a,b,round(time.perf_counter()-start,1),flush=True)
    x=np.stack(raw)
    np.save(home/'results.npy',x)
    for page in range(3):
        startrow=page*6;endrow=(page+1)*6
        board=Image.new('RGB',(1620,1008),'#10212b')
        ink=ImageDraw.Draw(board)
        title=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',19);mono=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',15)
        ink.text((14,10),'Paired scene guidance    /    '+checkpoint+'    /    same initial noise per column    /    OFFLINE TRAINING',font=title,fill='#eeeae1')
        for k,p in enumerate(PAIRS[startrow:endrow]):
            y=42+157*k
            for col,w in enumerate(factors):
                name=NAMES[p[0]] if w==0 else NAMES[p[1]] if w==1 else f'{NAMES[p[0]]} + {round(w*100)}% {NAMES[p[1]]}'
                left=14+400*col
                ink.text((left,y),name,font=mono,fill='#b7edc1' if w in (0,1) else '#ffbd83')
                for j,q in enumerate(x[startrow+k,col]):
                    board.paste(Image.fromarray(q),(left+j%4*98,y+20+j//4*66))
        ink.text((14,987),'Offline samples only   /   TF Flowers CC BY 2.0  ·  Wikimedia Commons CC0 metadata via PD12M  ·  See credits',font=mono,fill='#b9dabb')
        board.save(home/f'pair-{page}.png')
    enc=semantics.Encoder()
    _,s=batch_embed(enc,x.reshape(-1,64,96,3))
    s=s.reshape(*x.shape[:3],-1)
    stats=[]
    for i,(a,b) in enumerate(PAIRS):
        p,q=enc.groups.index(a),enc.groups.index(b)
        agg=[]
        for j,w in enumerate(factors):
            xx=s[i,j]
            agg.append(dict(weight=w,left=float(xx[:,p].mean()),right=float(xx[:,q].mean()),
                  top=int((xx.argmax(1)==p).sum()),balanced=float(np.minimum(xx[:,p],xx[:,q]).mean())))
        stats.append(dict(pair=[a,b],results=agg))
    put(home/'scores.json',dict(seconds=time.perf_counter()-start,proxy=stats,model=semantics.CHECKPOINT,
        caution='Higher score on both labels can reflect ambiguity, no guarantee of correct placement. This is an offline guidance study.'))
if __name__=='__main__':measure(*sys.argv[1:])
