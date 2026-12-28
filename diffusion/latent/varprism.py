"""Project learned distributions into controls by the expected decoded cost.

Keep the original 12,480-way vocabulary, native reverse chain, codebook and
fallback unchanged. Condition on the teacher, not the supervision. Score both
output scales, marginalizing the native quantile and masks, rather than ranking
only the distance to the average of assigned training examples.
"""
from varwings import *
class Prism(Hub):
    def __init__(self,name,base=OUT/'vartone',balance=.17,penalty=.55):
        super().__init__(name,base)
        r=len(self.centres)
        alt=torch.as_tensor(np.fromfile(OUT/'varjoint50bank'/'small.u8','u1').reshape(-1,4),device=DEVICE).long()
        full=torch.as_tensor(np.fromfile(base/'decoder.u8','u1').reshape(-1,16),device=DEVICE).long()
        # P(masked or already visible neighbor) under the reveal model.
        # Empirical marginal per binary class with uniform reveal and known T.
        prior=get(base/'prior.json');s=get(base/'sampler.json')
        bins=np.arange(81)[:,None]//(3**np.arange(4))%3
        v=np.arange(s['steps'])[:,None,None]/s['steps']
        probs=np.where(bins==0,1-v,v/2.).prod(-1).mean(0)
        assert abs(probs.sum()-1)<1.e-8
        quant=s['levels'];freq=torch.tensor(probs/quant,dtype=torch.float32,device=DEVICE)
        z=np.fromfile(base/'transition.u16','<u2').reshape(-1,81,32)
        ids=torch.tensor(z[:,:,::32//quant].astype('i4'),device=DEVICE).long()
        self.basis=[]
        pal=torch.tensor(PALETTE.astype('float32')/255.,device=DEVICE)
        matrix=torch.eye(16,device=DEVICE)+penalty*(1-torch.cdist(pal,pal,p=1)/3)
        for book in (full,alt):
            groups=book.shape[1];parts=[]
            for t in ids.split(512):
                ix=book[t].reshape(len(t),81*quant,groups)
                out=torch.zeros(len(t),81*quant,groups,16,device=DEVICE)
                out.scatter_(-1,ix[...,None],1.)
                parts.append((freq.repeat_interleave(quant)@out.flatten(2)).reshape(len(t),groups,16))
            pred=torch.cat(parts)
            self.basis.append((pred@matrix).flatten(1))
        centers=safe(self.centres.reshape(-1,16,16).square())
        self.balance=balance
        self.basis=torch.cat([self.basis[0],self.basis[1]*4*balance],1).contiguous()
        self.hist.update(sharpen=dict(budget='fixed',low=balance,color=penalty,posterior=digest(base/'transition.u16')))
    @torch.no_grad()
    def choose(self,x):
        x=safe(x.reshape(-1,16,16))
        y=x.view(-1,2,2,2,2,16).mean((2,4)).view(-1,4,16)
        v=torch.cat([x,y],1).flatten(1)
        return torch.cat([(a@self.basis.T).max(1).indices for a in v.split(6144)])
    @torch.no_grad()
    def paint(self,ink,alpha):
        v,blank,full=split(ink,alpha)
        n=len(self.centres)
        r=torch.full((len(v),),n,dtype=torch.long,device=DEVICE)
        if full.any():r[full]=self.choose(v[full,:,:16])
        mixed=~(blank|full)
        if mixed.any():r[mixed]=n+1+assign(v[mixed].sqrt().reshape(-1,272),self.edge)[0]
        return r.cpu().numpy().astype('<u2').reshape(-1,32,48)
    @torch.no_grad()
    def background(self,ink):
        return self.choose(patches(ink)).cpu().numpy().astype('<u2').reshape(-1,32,48)
def test(name='varprism'):
    hub=Prism(name)
    locations(hub,True)
    b=identity(hub,birds())
    pairs(hub,b);motion(hub,b);text(hub,b)
    hub.hist.update(identities=b['count'],portraits=len(b['custom']),layouts=len(b['relations']),motions=len(b['templates']))
    hub.finish(['a pelican riding a bicycle in a rainbow valley','a cow jumping over the moon','a rabbit running through a forest','a fox snowboarding','a raccoon surfing','a spaceship approaching a planet'])
if __name__=='__main__':test()
