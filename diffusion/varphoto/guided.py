"""An offline-only control. Apply text guidance to a trained local VP teacher.
All initial states use pure Gaussian noise, never an input photograph. This is
training-set construction for the OpenType student, not an inference dependency.
"""
from candidates import *
import torch.nn.functional as F
from varvista.model import HALF_PI,encode_labels
AIMS={
'cat':('one cat with a clear face, two pointed ears, expressive eyes and a nose',
       'a cute domestic kitten looking at the camera, a pet portrait with whiskers',
       'a sharp photo of a tabby house cat, clearly visible face'),
'dog':('a portrait of a puppy looking at the camera, a nose and ears in focus',
       'one dog with clear eyes, nose, ears and muzzle, a beautiful pet',
       'a cute dog, centered, in focus, visible from head to chest'),
'car':('side profile of an entire car with two wheels visible on a street',
       'a photograph of an automobile, body, windows, headlights and tires visible',
       'a sharp photo of a single car parked on a street, the whole car in frame'),
'bird':('a photograph of a songbird with a beak, eyes, wings and a tail on a branch',
        'a clear photo of a colorful wild bird perched in profile, in focus',
        'a portrait of one beautiful songbird viewed from the side'),
'butterfly':('a colorful butterfly with both wings spread apart',
             'a sharp macro photo of a single butterfly on a leaf',
             'a symmetrical butterfly with detailed wings')
}
NEG=['an out of focus or cropped fragment of an object','an indistinct shapeless texture',
     'unrecognizable messy dark blotches','a blurry background with no subject',
     'a stylized illustration or cartoon instead of a photograph']
class Guide:
    def __init__(self,enc):
        self.net=enc.net.requires_grad_(False)
        proc=enc.proc.image_processor
        np.testing.assert_allclose(proc.image_mean,[.5]*3)
        np.testing.assert_allclose(proc.image_std,[.5]*3)
        anti=enc.text(NEG).clone().mean(0)
        self.aim={label:F.normalize(enc.text(list(terms)).clone().mean(0)-.68*anti,dim=0) for label,terms in AIMS.items()}
    def score(self,pixels,targets,i):
        # Two views share gradients. Vary crop, aspect and patch alignment.
        x=pixels.clamp(-1,1)
        m=2+i%5
        alt=x[:,:,m:-m,2*m:-2*m].flip(-1)
        def prep(y):
            return F.interpolate(y,(224,224),mode='bicubic',align_corners=False,antialias=True).clamp(-1,1)
        box=x
        if i%2==0:box=F.pad(x,(0,0,16,16),mode='replicate')
        with torch.autocast('cuda',dtype=torch.bfloat16):
            v=self.net.get_image_features(pixel_values=torch.cat((prep(box),prep(alt))))
        z=F.normalize(v.float(),dim=-1)
        return (sum(z.chunk(2))*targets).sum(-1)*.5
def smooth(g,radius=1):
    if radius==0:return g
    for _ in range(2):
        g=F.avg_pool2d(g,2*radius+1,stride=1,padding=radius,count_include_pad=False)
    return g
def guide_sample(model,guide,labels,seeds,steps,cfg,strength,method='full',initial=None,span=3):
    dev='cuda'
    model.requires_grad_(False)
    x=varvista.initial_noise(seeds,dev) if initial is None else initial.to(dev)
    y=encode_labels(model,labels,dev)
    q=torch.cat((torch.full_like(y,model.null),y))
    c=torch.as_tensor(cfg,device=dev,dtype=torch.float32).view(-1,1,1,1)
    w=torch.as_tensor(strength,device=dev,dtype=torch.float32).view(-1,1,1,1)
    targets=torch.stack([guide.aim[k] for k in labels])
    for i in range(steps,0,-1):
        t=i/steps
        s,a=math.sin(t*HALF_PI),math.cos(t*HALF_PI)
        sp,ap=math.sin((i-1)/steps*HALF_PI),math.cos((i-1)/steps*HALF_PI)
        steer=(i%span==1 and .16<t<.965 and method!='none')
        x=x.detach().requires_grad_(steer and method=='full')
        with torch.autocast('cuda',dtype=torch.bfloat16):
            u,v=model(torch.cat((x,x)),torch.full_like(q,t,dtype=torch.float32),q).chunk(2)
        v=u+c*(v-u)
        if steer:
            pred=(a*x-s*v)
            if method!='full':pred=pred.detach().requires_grad_(True)
            value=guide.score(pred,targets,i)
            g=torch.autograd.grad(value.sum(),x if method=='full' else pred)[0]
            g=smooth(g,round(2*t) if method!='raw' else 0)
            scale=g.square().mean((1,2,3),keepdim=True).sqrt().clamp_min(1e-8)
            g=(g/scale).clamp(-3.,3.)
            # The guided update is in velocity units; preserve the original
            # DDIM integration and sign convention. x_next = x cos - v sin.
            v=v.detach()-g*w*s
            x=x.detach()
        x=ap*(a*x-s*v).clamp(-1,1)+sp*(s*x+a*v)
    return (x.permute(0,2,3,1).clamp(-1,1)*127.5+127.5).round().byte().contiguous().cpu().numpy()
def trial(a):
    configure();init()
    d=PH/a.study;d.mkdir(exist_ok=True)
    src=varvista.OUT/a.checkpoint
    model=varvista.load(src);enc=semantics.Encoder();guide=Guide(enc)
    conf=dict(teacher=sha(src.read_bytes()),run=vars(a),aims=AIMS,negative=NEG,revision=semantics.CHECKPOINT,
              syntax='offline semantic teacher guidance, no input image',version=1)
    assert not (d/'config.json').exists() or read(d/'config.json')==json.loads(json.dumps(conf))
    put(d/'config.json',conf);credits(d)
    if 'refine/' in a.checkpoint:shutil.copyfile(STORE/'pd12/focused/CREDITS.txt',d/'COMMONS-CREDITS.txt')
    seeds=np.random.default_rng(a.seed).choice(70000000,a.count,replace=False)+16000000
    panels_in=[];headings=[];records=[]
    t0=time.perf_counter()
    for k in a.labels:
        for method in a.methods:
            weights=[0.] if method=='none' else a.strength
            for w in weights:
                save=d/(k+'-'+method+'-'+str(w)+'.npz')
                if save.is_file():x=np.load(save)['x']
                else:
                    blocks=[]
                    for i in range(0,len(seeds),a.batch):
                        ids=seeds[i:i+a.batch]
                        samples=guide_sample(model,guide,[k]*len(ids),ids,a.steps,a.cfg,w,method,span=a.span)
                        if method=='none':
                            ref=varvista.draw(model,[k]*len(ids),ids,a.steps,a.cfg)
                            assert np.array_equal(ref,samples),np.abs(samples.astype(float)-ref).max()
                        blocks.append(samples)
                    x=np.concatenate(blocks)
                    z,s=batch_embed(enc,x);np.savez(save,x=x,s=s,z=z,ids=seeds)
                s=np.load(save)['s'];j=enc.groups.index(k)
                top=int((s.argmax(1)==j).sum())
                score=float((s[:,j]-np.delete(s,j,axis=1).max(1)).mean())
                records.append(dict(label=k,method=method,strength=w,top=top,margin=score,digest=sha(x)))
                panels_in.append(x);headings.append(k+' '+method[:1]+' '+str(w))
                print(k,method,w,top,round(score,2),'elapsed',round(time.perf_counter()-t0,2),flush=True)
    for n in headings:NAMES[n]=n
    panels(panels_in,d/'sample.png','Offline steering  /  matched Gaussian noise  /  rows by method and strength',headings,m=min(8,a.count),scale=2)
    put(d/'result.json',dict(records=records,seconds=time.perf_counter()-t0,ids=seeds.tolist(),note='Scorer also used for optimization, check visually.'))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('study');p.add_argument('checkpoint')
    p.add_argument('--labels',nargs='+',choices=list(AIMS),default=['cat','dog','car','bird'])
    p.add_argument('--steps',type=int,default=36);p.add_argument('--seed',type=int,default=97421)
    p.add_argument('--count',type=int,default=8);p.add_argument('--batch',type=int,default=8)
    p.add_argument('--span',type=int,default=3);p.add_argument('--cfg',type=float,default=2.5)
    p.add_argument('--strength',nargs='+',type=float,default=[.2,.55,1.1])
    p.add_argument('--methods',nargs='+',choices=['none','full','pred','raw'],default=['none','full'])
    trial(p.parse_args())
