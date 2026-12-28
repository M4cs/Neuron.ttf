"""TRAIN-only nonlinear signal check. This CPU teacher has no runtime font implementation."""
from ctxlinear import *
import torch
from torch import nn
def run():
    t=time.monotonic()
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    torch.manual_seed(5151)
    z,code,pal,mask,y=train()
    base=np.load(CTX/'linear.npz')['cross'].astype('f4')[:61]
    colors=torch.from_numpy(pal[code].reshape(K,12).astype('f4')-100)
    weight=torch.from_numpy(base[1:])
    bias=torch.from_numpy(base[0]*28+100)
    def features(x):
        rgb=colors[x.long()]
        raw=rgb.flatten(1)@weight+bias
        mu=rgb[:,0].reshape(-1,4,3).mean(1)
        shift=rgb-mu.repeat(1,4)[:,None]
        f=torch.cat([mu/80,shift.flatten(1)/40],1)
        return f,raw
    addresses=[];labels=[]
    for j,(a,b)in enumerate(batch(z,mask,y)):
        pos=(j*5)%8
        addresses.append(a[pos::8,:5].copy())
        labels.append(b[pos::8].copy())
    inputs=torch.from_numpy(np.concatenate(addresses).astype('i4'))
    target=torch.from_numpy(np.concatenate(labels))
    del addresses,labels
    net=nn.Sequential(nn.Linear(63,96),nn.SiLU(),nn.Linear(96,64),nn.SiLU(),nn.Linear(64,48))
    optimizer=torch.optim.AdamW(net.parameters(),lr=.002,weight_decay=.0005)
    epochs=8;batchsize=4096
    loss=[]
    for epoch in range(epochs):
        order=torch.randperm(len(inputs))
        if epoch==6:optimizer.param_groups[0]['lr']=.0005
        se=0
        for idx in order.split(batchsize):
            x,initial=features(inputs[idx])
            pred=initial+net(x)*16
            mse=torch.nn.functional.mse_loss(pred,target[idx].float())
            optimizer.zero_grad(set_to_none=True)
            mse.backward();optimizer.step()
            se+=mse.item()*len(idx)
        loss.append(se/len(inputs))
        print(epoch,loss[-1],round(time.monotonic()-t,1),flush=True)
    train_elapsed=time.monotonic()-t
    torch.save(net.state_dict(),CTX/'signal.pt')
    tree=cKDTree(pal)
    with torch.no_grad():
        n=0;sse=0;palerror=0;probe=0;rawprobe=0;linear=0
        for j,(a,b)in enumerate(batch(z,mask,y,False)):
            f,initial=features(torch.from_numpy(a[:,:5].astype('i4')))
            output=(initial+net(f)*16).clamp(0,255).numpy()
            linear+=float(np.square(initial.clamp(0,255).numpy()-b).sum(dtype='f8'))
            sse+=float(np.square(output-b).sum(dtype='f8'));n+=b.size
            x=output[j%8::8];target=b[j%8::8]
            xp=pal[tree.query(x.reshape(-1,3),workers=1)[1]].reshape(-1,48)
            rawprobe+=float(np.square(x-target).sum(dtype='f8'));probe+=target.size
            palerror+=int(np.square(xp.astype('i4')-target).sum(dtype='i8'))
    stats=dict(fit=len(inputs),trainingMSE=loss,linear=linear/n,sse=sse,mse=sse/n,probe=probe//48,
          probeRaw=rawprobe/probe,probePalette=palerror/probe,cpuSeconds=train_elapsed,
          elapsed=time.monotonic()-t,checkpoint=filehash(CTX/'signal.pt'),torch=torch.__version__,
          parameters=sum(p.numel()for p in net.parameters()))
    print(stats,flush=True)
    assert abs(stats['linear']-read(CTX/'linear255.json')['cross']['raw'])<.001
    put(CTX/'signal.json',stats)
if __name__=='__main__':run()
