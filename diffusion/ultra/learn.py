"""A text-conditional, sixteen-state D3PM on the pixel lattice. No tiles,
alpha channel, foreground pass, decoder artwork or presentation layers.
"""
from pathlib import Path
import numpy as np,json,sys,time
import torch
from torch import nn
import torch.nn.functional as F
from data import root,W,H,N,train_n
from project import forward,blocks,B
T=8
C=16
BINS=32
TEMPERATURE=0.565
CONDITIONS=320
CONTEXTS=C*16
# Alternate tests of membership in the two main drawing roles and of
# light-dark contrast. On each step all four neighbors supply one bit.
MASKS=[8,4,8,4,8,4,8,4]
alpha=torch.cos(torch.linspace(0,np.pi/2,T+1))**2
alpha[0]=1.
alpha[-1]=0.
torch.set_num_threads(5)
torch.manual_seed(274168)
def q(a):return torch.eye(C)*a+(1-a)/C
def inputs(directory=root):
    pr=np.load(directory/'projection.npz',allow_pickle=False)
    codes=forward(pr)
    subjects=json.loads((directory/'subjects.json').read_bytes())
    scenes=json.loads((directory/'scenes.json').read_bytes())
    assert len(codes)==len(subjects)+len(scenes)
    return subjects,scenes,pr,codes
class Score(nn.Module):
    """The first linear layer applies the same cross-shaped convolution to
    the four state channels at every position, conditioned on the text and time.
    All later layers are pointwise. Quantization follows posterior mixing.
    """
    def __init__(self):
        super().__init__()
        self.cond=nn.Embedding(CONDITIONS,128)
        self.center=nn.Embedding(C,40)
        self.prior=nn.Sequential(nn.Linear(128,176),nn.SiLU(),nn.Linear(176,112),nn.SiLU(),nn.Linear(112,C))
        self.conv=nn.Sequential(nn.Linear(128+40+4+4,432),nn.SiLU(),nn.Linear(432,512),nn.SiLU(),
                                nn.Linear(512,384),nn.SiLU(),nn.Linear(384,256),nn.SiLU(),nn.Linear(256,C))
        self.register_buffer('hot',torch.eye(C))
    def forward(self,idx,patch,a,ablate=False):
        z=self.cond(idx)
        noisy=self.hot[patch[:,0]]
        prior=self.prior(z)
        center_evidence=torch.log(a*noisy+(1-a)/C)
        base=prior+center_evidence
        if ablate:return base
        step=torch.cat([a,a.square(),(1-a).sqrt(),1-a],1)
        h=torch.cat([z,self.center(patch[:,0]),patch[:,1:].float()*2-1,step],1)
        return base+a*self.conv(h)
class Set:
    def __init__(self):
        labels,scenes,pr,codes=inputs()
        self.fx=torch.tensor(codes[:len(labels)],dtype=torch.long)
        self.bx=torch.tensor(codes[len(labels):]//4,dtype=torch.long)
        # Separate the two studio-background conditions from landscape inks.
        self.bx[0]=8+(self.bx[0]>=5).long()
        self.ov=torch.from_numpy(np.load(root/'object-data.npy')).flatten(2)
        self.bv=torch.from_numpy(np.load(root/'scene-data.npy')).flatten(2)
        self.masks=torch.tensor([0]+MASKS[::-1])
        self.trainingSize=train_n;self.size=self.ov.shape[1]
        i=torch.arange(N)
        self.links=torch.stack([i,i-1,i+1,i-W,i+W],1)
        self.inside=(self.links>=0)&(self.links<N)
        self.inside[:,1]&=i%W!=0;self.inside[:,2]&=i%W!=W-1
        self.links.clamp_(0,N-1)
    def batch(self,n,train=True,only=None):
        o=torch.randint(1,len(self.fx),(n,))
        o[torch.rand(n)<.24]=0
        b=torch.randint(0,len(self.bx),(n,))
        b[torch.rand(n)<.15]=0
        if only=='scenes':o.zero_()
        if only=='objects':b.zero_()
        p=torch.randint(0,N,(n,))
        u=torch.randint(0 if train else self.trainingSize,self.trainingSize if train else self.size,(2,n))
        neighbor=self.links[p]
        ink=self.ov[o[:,None],u[0,:,None],neighbor].long()
        world=self.bv[b[:,None],u[1,:,None],neighbor].long()
        clean=torch.where(ink!=0,ink+7,world)
        condition=self.fx[o,p]*10+self.bx[b,p]
        t=torch.randint(1,T+1,(n,1))
        a=alpha[t]
        random=torch.randint(C,clean.shape)
        xt=torch.where(torch.rand(clean.shape)<a,clean,random)
        xt[~self.inside[p]]=0
        xt[:,1:]=((xt[:,1:] & self.masks[t])!=0).long()
        return (condition,xt,a),clean[:,0]
@torch.inference_mode()
def evaluate(net,batch):
    inp,y=batch
    yhat=net(*inp)
    base=net(*inp,ablate=True)
    return [float(v) for v in [F.cross_entropy(base,y),F.cross_entropy(yhat,y),(yhat.argmax(1)==y).float().mean()]]
def train(steps=11800):
    data=Set()
    net=Score()
    opt=torch.optim.AdamW(net.parameters(),lr=.0024,weight_decay=.0001)
    scheduler=torch.optim.lr_scheduler.CosineAnnealingLR(opt,steps,eta_min=.00018)
    valid=data.batch(65536,False)
    init=time.time()
    for it in range(1,steps+1):
        pos,target=data.batch(4096)
        logits=net(*pos)
        loss=F.cross_entropy(logits,target)
        opt.zero_grad(set_to_none=True);loss.backward();opt.step();scheduler.step()
        if it%300==0 or it==steps or it==1:
            values=evaluate(net,valid)
            print(it, 'held-out prior / full / accuracy',*[round(v,5) for v in values],round(time.time()-init,1),'s',flush=True)
    objects,scenes,pr,codes=inputs()
    params=sum(t.numel() for t in net.parameters())
    params+=sum(w.size for w in pr.values())
    result={'updates':steps,'trainingObservations':steps*4096,'examplesPerClass':train_n,
            'validationExamplesPerClass':data.size-train_n,'params':int(params),'denoiser':sum(t.numel() for t in net.parameters()),
            'classes':[len(objects)-1,len(scenes)-1],'validationDraws':len(valid[1]),'measured':values}
    for k in ['objects','scenes']:result[k]=evaluate(net,data.batch(65536,False,k))
    print(result,flush=True)
    (root/'training.json').write_text(json.dumps(result,indent=2)+'\n')
    tensors={k:v.detach().numpy() for k,v in net.state_dict().items()}
    np.savez_compressed(root/'weights.npz',**tensors,**{'projection.'+k:pr[k] for k in pr})
    return net.eval()
def load(file=root/'weights.npz'):
    net=Score()
    weights=np.load(file,allow_pickle=False)
    net.load_state_dict({k:torch.from_numpy(v) for k,v in weights.items() if not k.startswith('projection.')})
    return net.eval()
@torch.inference_mode()
def lower(net,path=root):
    # Condition-major, then stencil. The 256 inputs are the center
    # followed by west, east, north and south one-bit observations.
    r=torch.arange(CONTEXTS)[:,None]
    obs=torch.cat([r%C,(r//C//(2**torch.arange(4)))%2],1)
    obs=obs.repeat(CONDITIONS,1)
    loc=torch.arange(CONDITIONS).repeat_interleave(CONTEXTS)
    matrix=[]
    for t in range(T,0,-1):
        a,b=alpha[t],alpha[t-1]
        previous=q(b)
        transition=q(a/b)
        post=previous[None,:,:]*transition.T[obs[:,0]][:,None,:]
        post/=post.sum(2,keepdims=True)
        result=[]
        for i in range(0,len(loc),16384):
            x=obs[i:i+16384]
            logits=net(loc[i:i+len(x)],x,a.expand(len(x),1))
            evidence=torch.log(a*net.hot[x[:,0]]+(1-a)/C)
            result.append(((logits-evidence)/TEMPERATURE+evidence).softmax(1))
        clean=torch.cat(result,0)
        one=(clean[:,:,None]*post).sum(1)
        cuts=(one.cumsum(-1)[:,:-1]*BINS).round().clamp(0,BINS).byte().numpy().reshape(CONDITIONS,CONTEXTS,C-1)
        matrix.append(cuts)
    matrix=np.stack(matrix)
    matrix.tofile(path/'reverse.u8')
    print('Compiled',matrix.size//(C-1),'pixel distributions.',flush=True)
def metadata(path=root):
    labels,scenes,projection,codes=inputs(path)
    spec={'model':'Neuron XL','masks':MASKS,'subjects':labels,'scenes':scenes,'w':W,'h':H,'steps':T,'symbols':C,
       'schedule':alpha.tolist(),'bins':BINS,'conditions':CONDITIONS,'stencils':CONTEXTS,'block':B,
       'alphabet':'~+*#?!$%/=:_@^;.', 'modulus':124,'origin':-17,'temperature':TEMPERATURE,'features':int(projection['embedding'].shape[1]),'blocks':blocks}
    (path/'spec.json').write_text(json.dumps(spec,separators=(',',':'))+'\n')
    # Make the neural projection weights directly accessible to plain Node.
    projection['kernel'].astype('int8').tofile(path/'matrix.i8')
    projection['bias'].astype('int16').tofile(path/'bias.i16')
    np.packbits(projection['embedding'],axis=1,bitorder='little').tofile(path/'learned.bin')
if __name__=='__main__':
    net=load() if '--lower' in sys.argv else train(int(sys.argv[1]) if len(sys.argv)>1 else 11800)
    lower(net)
    metadata()
