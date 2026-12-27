"""Train a binary text embedding and shared quantized transposed convolution.
The same 16 x 16 filters are tied across every class and every spatial block.
Runtime uses binary inputs, signed integer weights, integer bias, saturation
and rounding. No projected field is written to the font.
"""
import numpy as np
import torch
import sys,json,time
from data import W,H,N,root,train_n
D=1136
B=16
blocks=W*H//B**2
K=B*B
torch.set_num_threads(4)
def pack(x):
    return x.reshape(-1,H//B,B,W//B,B).transpose(0,1,3,2,4).reshape(-1,K)
def unpack(x):
    return x.reshape(-1,H//B,W//B,B,B).transpose(0,1,3,2,4).reshape(-1,N)
def features(folder=root):
    x=np.load(folder/'object-data.npy',mmap_mode='r')[:,:train_n]
    # Treat missing foreground as a separate bin. The categorical posterior
    # learns the relationship between uncertain boundaries and the setting.
    def regress(array,values,blend):
        weights=np.stack([(array==k).mean(1) for k in range(len(values))])
        expected=np.einsum('ncyx,n->cyx',weights,values)
        mode=np.asarray(values)[weights.argmax(0)]
        return (expected*blend+mode*(1-blend)).astype(np.float32)
    sub=regress(x,[0,12,23,34,45,56,67,78,89],.055)
    bg=regress(np.load(folder/'scene-data.npy')[:,:train_n],[4,16,28,40,52,64,76,88],.16)
    return sub,bg
# Alternating discrete latent optimization and ridge regression on a shared layer.
# A sweep minimizes the embedding loss in each binary coordinate with all
# others fixed. At export, the learned matrix and bias are signed integers.
def fit(bits=D,cycles=27):
    torch.manual_seed(9941)
    sub,bg=features()
    tr=np.concatenate([pack(sub),pack(bg)])
    y=torch.tensor(tr,dtype=torch.float32)
    avg=y.mean(0)
    centered=y-avg
    u,sv,vt=torch.linalg.svd(centered,full_matrices=False)
    f=torch.randn(K,bits)
    q=torch.linalg.qr(f.T).Q.T
    initial=u@torch.diag(sv.sqrt())@q
    embed=initial.sign().clamp(min=0)
    denom=torch.eye(bits)
    def project(embed):
        m=embed.mean(0)
        eq=embed-m
        weights=torch.linalg.solve(eq.T@eq+denom*4.,eq.T@centered)
        bias=avg-m@weights
        return weights,bias
    def sweep(z,w,b):
        # Updating columns of z through the residual gives exactly the
        # improvement of a single bit flip, avoiding new floating latents.
        residual=y-b-z@w
        for dim in torch.randperm(bits).tolist():
            v=w[dim,:]
            lm=(v*v).sum()
            e=z[:,dim]
            nz=((residual@v+lm*e)>.5*lm).float()
            residual.addcmul_((e-nz)[:,None],v[None,:])
            e.copy_(nz)
        return float(residual.square().mean().sqrt())
    start=time.time()
    for i in range(cycles):
        w,b=project(embed)
        if i>=cycles-8:
            w=w.round()
            b=(avg-embed.mean(0)@w).round()
        rmse=sweep(embed,w,b)
        if i%4==0 or i==cycles-1:
            print(i+1,'projection RMSE',round(rmse,3),'seconds',round(time.time()-start,1),flush=True)
    # Final integer refinement. Each coefficient is rounded from its
    # exact least-squares optimum with all remaining coefficients fixed.
    for epoch in range(8):
        m=embed.mean(0)
        xx=embed-m
        residual=centered-xx@w
        gram=xx.T@xx; mat=xx.T@centered
        for i in torch.randperm(bits).tolist():
            if gram[i,i]>0:w[i]+=torch.round((mat[i]-gram[i]@w)/gram[i,i])
        b=torch.round(avg-m@w)
        rmse=sweep(embed,w,b)
    print('Quantized final',rmse)
    model={k:t.numpy().astype(dtype) for k,t,dtype in [
       ('embedding',embed,'uint8'),('kernel',w,'int8'),('bias',b,'int16')]}
    z=forward(model)
    assert len(z)==len(sub)+len(bg)
    print('classes',len(z),'range',z.min(),z.max(),'active bits',embed.sum(1).float().mean().item(),
          'weights',float(w.min()),float(w.max()),'bias',float(b.min()),float(b.max()))
    np.savez_compressed(root/'projection.npz',**model)
def forward(model):
    e=model['embedding'].astype('int32')
    raw=e@model['kernel'].astype('int32')+model['bias']
    print("Pre-activation range",int(raw.min()),int(raw.max()))
    if raw.max()-raw.min()>=128:raise ValueError((raw.min(),raw.max()))
    return np.clip((unpack(raw)+2)//3,0,31).astype(np.int64)
if __name__=='__main__':
    fit(int(sys.argv[1]) if len(sys.argv)>1 else D)
