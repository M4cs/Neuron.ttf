"""Distill a small residual learner into integer quarter-tile addresses from TRAIN fit only."""
from ctxquads import *
import torch
from torch import nn
def run():
    t=time.monotonic()
    torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.manual_seed(652)
    z,code,pal,mask,y=train()
    tabs=dict(np.load(CTX/'qf.npz'))
    qdict=np.load(CTX/'qdict.npz')['table']
    decoded=pal[qdict].reshape(K,12)
    tree=cKDTree(decoded)
    lut={};features=[];baseline=[]
    for i,(h,v)in enumerate(PAIR):
        # Reorient each quadrant so that the shared learner always sees the outer top-left.
        perm=(np.arange(4)^i)
        ind=np.arange(12).reshape(4,3)[perm].ravel()
        center=pal[code].astype('f4').reshape(-1,12)[:,ind]
        start=tabs['center%d'%i][:,ind]
        v1=tabs['vec%d_%d_4'%(i,h)][:,ind]
        v2=tabs['vec%d_%d_4'%(i,v)][:,ind]
        ref=(start[:,None,None,:]+v1[None,:,None,:]+v2[None,None,:,:]).reshape(-1,12)
        x=np.empty((K,4,4,48),'f4')
        x[:,:,:,:12]=(center[:,None,None,:]-100)/80
        x[:,:,:,12:24]=(start-np.tile(center[:,:3],(1,4)))[:,None,None,:]/40
        x[:,:,:,24:36]=v1[None,:,None,:]/20
        x[:,:,:,36:]=v2[None,None,:,:]/20
        features.append(x.reshape(-1,48));baseline.append(ref)
        for d in (h,v):
            key='%d_%d'%(i,d)
            lut['c'+key]=(tabs['c'+key]//512).astype('<u2')
            lut['n'+key]=tabs['n'+key].astype('<u2')
            lut['pair'+key]=tabs['lut'+key+'_4'].reshape(512,512)
    def ids(a):
        result=[]
        for i,dirs in enumerate(PAIR):
            idx=a[:,0].astype('i4')+K*i
            for d in dirs:
                key='%d_%d'%(i,d)
                idx=idx*4+lut['pair'+key][lut['c'+key][a[:,0]],lut['n'+key][a[:,d]]]
            result.append(idx)
        return np.stack(result,axis=1)
    feature=torch.from_numpy(np.concatenate(features))
    base=torch.from_numpy(np.concatenate(baseline))
    addresses=[];labels=[]
    orientation=np.stack([QUAD[i].reshape(4,3)[np.arange(4)^i].ravel()for i in range(4)])
    for j,(a,b)in enumerate(batch(z,mask,y)):
        pos=(3*j)%32
        addresses.append(ids(a[pos::32]).reshape(-1))
        labels.append(b[pos::32][:,orientation].reshape(-1,12))
    index=torch.from_numpy(np.concatenate(addresses).astype('i8'))
    target=torch.from_numpy(np.concatenate(labels).astype('f4'))
    net=nn.Sequential(nn.Linear(48,64),nn.SiLU(),nn.Linear(64,32),nn.SiLU(),nn.Linear(32,12))
    opt=torch.optim.AdamW(net.parameters(),lr=.002)
    loss=[]
    for epoch in range(7):
        if epoch==5:opt.param_groups[0]['lr']=.0005
        se=0
        for k in torch.randperm(len(index)).split(4096):
            idx=index[k]
            pred=base[idx]+16*net(feature[idx])
            err=nn.functional.mse_loss(pred,target[k])
            opt.zero_grad(set_to_none=True);err.backward();opt.step()
            se+=err.item()*len(k)
        loss.append(se/len(index));print(epoch,loss[-1],time.monotonic()-t,flush=True)
    torch.save(net.state_dict(),CTX/'student.pt')
    with torch.no_grad():
        raw=torch.cat([(base[k]+16*net(feature[k])).clamp(0,255)for k in torch.arange(len(base)).split(32768)]).numpy()
    cell=raw.reshape(4,K*16,4,3)
    forecast=np.stack([cell[i][:,np.arange(4)^i]for i in range(4)]).reshape(-1,12)
    route=tree.query(forecast,workers=1)[1].astype('<u2')
    lut.update(route=route,table=qdict)
    np.savez_compressed(CTX/'student.npz',**lut)
    # No floats enter the final lookup path. Report the raw estimate as a diagnostic.
    sse=0;rawsse=0;n=0;probe=0;npix=0
    for j,(a,b)in enumerate(batch(z,mask,y,False)):
        addr=ids(a)
        actual=decoded[route[addr]]
        target=b[:,QUAD]
        delta=np.square(actual.astype('i4')-target)
        sse+=int(delta.sum(dtype='i8'));n+=delta.size
        probe+=int(delta[j%8::8].sum(dtype='i8'));npix+=delta[j%8::8].size
        rawsse+=float(np.square(forecast[addr]-target).sum(dtype='f8'))
    report=dict(positions=n//48,raw=rawsse/n,output=sse/n,probe=probe/npix,parameters=sum(p.numel()for p in net.parameters()),
        bytes=sum(v.nbytes for v in lut.values()),routeBytes=route.nbytes,routeEntries=len(route),trainMSE=loss,elapsed=time.monotonic()-t,
        sha=filehash(CTX/'student.npz'),checkpoint=filehash(CTX/'student.pt'))
    print(report,flush=True);put(CTX/'student.json',report)
if __name__=='__main__':run()
