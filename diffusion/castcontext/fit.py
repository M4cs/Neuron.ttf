"""Matched CPU or GPU fits. All three layouts see identical sampled rows and disclosure schedules."""
from inputs import np,ROOT,HIGH,K,R,T,METHODS,save,load,sha,frozen,neighbor_ids,training_labels,params
from pairfit import PairNet
import torch,time,argparse
from torch.nn import functional as F
torch.set_num_threads(1)

def run(names,device):
    if device=="cuda":
        torch.cuda.set_per_process_memory_fraction(.12)
        torch.backends.cuda.matmul.allow_tf32=False
    d=frozen()
    r,y=training_labels(d)
    y[y<0]=-100
    table=np.empty((*r.shape,6),dtype="int16")
    table[...,0]=r
    table[...,1]=y
    spec=load(HIGH/"fit.json")
    assert spec["steps"]==T
    seed,batch,updates=[spec[k] for k in ("seed","batch","updates")]
    for name in names:
        tags,pairs,radix,k=params(name)
        for j,src in enumerate(neighbor_ids(d["z"])):
            table[...,j+2]=tags[j,src]
        data=torch.from_numpy(table.reshape(-1,6)).to(device)
        group=torch.tensor(pairs,dtype=torch.long,device=device)
        torch.manual_seed(seed)
        net=PairNet(d["counts"],k).to(device)
        opt=torch.optim.AdamW(net.parameters(),lr=.003,fused=device=="cuda")
        lr=torch.optim.lr_scheduler.CosineAnnealingLR(opt,updates,eta_min=.00018)
        torch.manual_seed(seed+1)
        def sample(n):
            samples=data[torch.randint(len(data),(n,),device=device)].long()
            steps=torch.randint(T,(n,5),device=device)
            adjacent=samples[:,2:]*(steps[:,1:]<steps[:,:1])
            h=group[0,adjacent[:,0]+radix*adjacent[:,1]]
            v=group[1,adjacent[:,2]+radix*adjacent[:,3]]
            return samples[:,0],samples[:,1],torch.stack([h,v],1)
        history=[]
        start=time.perf_counter()
        for step in range(1,updates+1):
            place,label,context=sample(batch)
            loss=F.cross_entropy(net(place,context),label)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            lr.step()
            if step==1 or step%500==0:
                with torch.no_grad():
                    vr,vy,vc=sample(131072)
                    row=dict(step=step,empirical=float(F.cross_entropy(net.prior[vr],vy)),
                       reverse=float(F.cross_entropy(net(vr,vc),vy)))
                    history.append(row)
                    if step==1 or step%2500==0:print(name,row,round(time.perf_counter()-start,1),flush=True)
        target=ROOT/(name+".npz")
        np.savez_compressed(target,**{key:p.detach().cpu().numpy() for key,p in net.named_parameters()})
        save(ROOT/(name+".json"),dict(training=sha(HIGH/"training.npz"),dictionary=sha(ROOT/"dictionary.npz"),
           weights=sha(target),seed=seed,drawSeed=seed+1,updates=updates,batch=batch,steps=T,torch=str(torch.__version__),
           device=device,history=history,peakReserved=int(torch.cuda.max_memory_reserved()) if device=="cuda" else 0))
        del data
if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("names",nargs="*")
    cli.add_argument("--device",default="cuda" if torch.cuda.is_available() else "cpu")
    args=cli.parse_args()
    run(args.names or METHODS,args.device)
