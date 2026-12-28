"""Training-time residual super-resolution of spatial means only.
The released TTF contains only the clustered categorical conditioning field.
"""
from encode import *
import torch.nn as nn, math
WIDTH=40
OUT=(PH.parent if PROFILE else PH)/'magnify'
class Residual(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv=nn.Sequential(nn.Conv2d(WIDTH,WIDTH,3,padding=1),nn.SiLU(),nn.Conv2d(WIDTH,WIDTH,3,padding=1))
    def forward(self,x):return x+.25*self.conv(x)
class Enhance(nn.Module):
    def __init__(self):
        super().__init__()
        self.net=nn.Sequential(nn.Conv2d(3,WIDTH,3,padding=1),*[Residual() for _ in range(6)],nn.Conv2d(WIDTH,12,3,padding=1),nn.PixelShuffle(2))
    def forward(self,p):
        r=self.net(p-.5)
        return base(p)+r.float()
def base(p):return F.interpolate(p,scale_factor=2,mode='bicubic',align_corners=False)
def small(x):
    return F.interpolate(x,scale_factor=.5,mode='bicubic',align_corners=False,antialias=True)
def run(steps=6000):
    init(204338)
    OUT.mkdir(exist_ok=True)
    torch.backends.cudnn.benchmark=False
    train,data=dataset()
    meta=read(CACHE/'index.json')
    assert len(train)==3125
    xx=torch.as_tensor(data,device='cuda').float().div_(255)
    inp=small(xx.permute(0,3,1,2)).permute(0,2,3,1).contiguous()
    net=Enhance().to('cuda',memory_format=torch.channels_last)
    opt=torch.optim.AdamW(net.parameters(),lr=.0006,betas=(.9,.99),weight_decay=.0001,fused=True)
    n=48;side=28
    def offset(length):return torch.arange(length,device='cuda',dtype=torch.long)
    def randint(maxi):return torch.randint(maxi,(n,1,1),device='cuda')
    def crop(a,scale):
        yy=scale*y+offset(scale*side)[None,:,None]; xx=scale*x+offset(scale*side)[None,None,:]
        t=a[b,yy,xx].permute(0,3,1,2)
        return t.flip(3) if step%2 else t
    def smooth(q):return torch.sqrt(.000002+q.square()).mean()
    start=time.perf_counter()
    checkpoints=[]
    for step in range(1,steps+1):
        b=randint(len(train));y=randint(64-side+1);x=randint(96-side+1)
        lr=.00003+.00048*min(step/180,1)*(.5+.5*math.cos(math.pi*step/steps))
        for g in opt.param_groups:g['lr']=lr
        opt.zero_grad(set_to_none=True)
        p=crop(inp,1)
        truth=crop(xx,2)
        with torch.autocast('cuda',dtype=torch.bfloat16):guess=net(p)
        err=(truth-guess)[:,:,4:-4,4:-4]
        loss=smooth(err)+.14*(smooth(err[:,:,1:]-err[:,:,:-1])+smooth(err[:,:,:,1:]-err[:,:,:,:-1]))
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(),1.0)
        opt.step()
        if step==1 or step%500==0 or step==steps:
            info=dict(step=step,seconds=time.perf_counter()-start,loss=loss.item(),psnr=float(-10*torch.log10(err.square().mean())))
            print(info,flush=True)
            checkpoints.append(info)
            assert np.isfinite(info['loss'])
            torch.save({'weights':net.state_dict(),'step':step},OUT/'current.pt')
            put(OUT/'training.json',checkpoints)
    net.eval()
    torch.save(dict(weights=net.state_dict(),step=steps),OUT/'up.pt')
    put(OUT/'receipt.json',dict(train=len(train),digest=sha(' '.join(t['resized'] for t in train).encode()),photos=meta['pixelHash'],params=sum(x.numel() for x in net.parameters()),steps=steps,patches=n*steps,seconds=time.perf_counter()-start,weights=sha((OUT/'up.pt').read_bytes())))
    shutil.copyfile(CACHE/'LICENSE.txt',OUT/'TF-FLOWERS-CREDITS.txt')
    test(net)
def load_net():
    d=read(OUT/'receipt.json')
    assert d['weights']==sha((OUT/'up.pt').read_bytes())
    net=Enhance().to('cuda',memory_format=torch.channels_last)
    net.load_state_dict(torch.load(OUT/'up.pt',map_location='cuda',weights_only=True)['weights'])
    return net.eval()
def load_up():
    net=load_net()
    @torch.inference_mode()
    def resize(v):
        x=torch.as_tensor(v,device='cuda',dtype=torch.float32).permute(0,3,1,2)/255
        return net(x).clamp_(0,1).permute(0,2,3,1).cpu().numpy()*255
    return resize
@torch.inference_mode()
def test(net):
    rows=read(CACHE/'rows.json')
    held=[r for r in rows if r['split']=='test']
    assert not set(r['owner'] for r in held)&set(r['owner'] for r in rows if r['split']=='train')
    arrays=np.load(CACHE/'pixels.npy',mmap_mode='r')
    refs=arrays[[r['index'] for r in held]]
    import cv2
    from studio import large
    scores={key:[] for key in ['bicubic','sharpen','residual']}
    for arr in np.array_split(refs,16):
        hi=torch.as_tensor(arr,device='cuda').float().permute(0,3,1,2)/255
        lo=small(hi)
        sharp=torch.tensor(large(lo.permute(0,2,3,1).cpu().numpy()*255),device='cuda').permute(0,3,1,2)/255
        for key,out in zip(scores,[base(lo),sharp,net(lo)]):
            e=out.clamp(0,1)-hi
            err=e.square().mean((1,2,3))
            edge=e.diff(dim=3).abs().mean((1,2,3))+e.diff(dim=2).abs().mean((1,2,3))
            scores[key].extend(torch.stack([-10*err.log10(),edge*127.5],1).cpu().tolist())
    report={key:dict(meanPSNR=float(np.mean(x,0)[0]),meanAbsEdgeError=float(np.mean(x,0)[1])) for key,x in scores.items()}
    put(OUT/'reconstruction.json',dict(n=len(held),metrics=report,sha=sha(refs),details=scores))
    print('Held low-resolution reconstruction only',len(held),report,flush=True)
if __name__=='__main__':
    if '--test' in sys.argv:init();test(load_net())
    else:run()
