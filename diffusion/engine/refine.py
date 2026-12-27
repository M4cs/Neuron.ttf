"""Fit a second, quantized projection to error left by the base encoder.

Each four-site neighborhood learns a signed basis and low-bit coefficients
by least squares under a discrete constraint. The small shared matrix and
the new hidden channels are concatenated with the old transposed convolution,
giving exactly one ordinary binary hidden vector and int8 kernel per block.
Labels, text and any spatial routing are outside this optimization.
"""
from pathlib import Path
import json,shutil,sys,argparse
import numpy as np
from grow import read,save

def refine(pr,y,bits):
    w0=pr['kernel'].astype(np.float32)
    b0=pr['bias'].astype(np.float32)
    x0=pr['embedding'].astype(np.float32)
    error=y-(x0@w0+b0)
    K=error.shape[1];B=int(np.sqrt(K))
    assert B*B==K and B%2==0
    # Four hidden directions for each 2x2 receptive field. Choose the
    # basis orientation and integer offsets on the actual training loss.
    groups=np.arange(K).reshape(B//2,2,B//2,2).transpose(0,2,1,3).reshape(-1,4)
    signs=np.array([[1,1,1,1],[1,-1,1,-1],[1,1,-1,-1],[1,-1,-1,1]],np.float32)
    extra=np.empty((len(x0),K*bits),np.uint8)
    delta=np.zeros((K*bits,K),np.int8)
    bias=b0.copy()
    lo=-(1<<(bits-1));hi=-lo-1
    for j,cols in enumerate(groups):
        r=error[:,cols]
        best=np.inf
        # The two inequivalent sign orbits of a 4-D Hadamard frame.
        for s in (1,-1):
            ker=signs.copy();ker[:,0]*=s
            # Pick a separate, data-dependent offset in every direction.
            z=r@ker.T*.25
            t=np.rint(z)
            p=t.clip(lo,hi)
            q=t.clip(lo+1,hi+1)
            shift=((q-z)**2).sum(0)<((p-z)**2).sum(0)
            code=np.where(shift,q,p)
            loss=np.square(z-code).sum()
            if loss<best:
                best=loss
                selected=(code,lo+shift.astype(np.int16),ker)
        code,origin,ker=selected
        bias[cols]+=origin@ker
        for k in range(bits):
            ix=j*4+K*k
            extra[:,ix:ix+4]=((code-origin).astype(np.uint8)>>k)&1
            delta[ix:ix+4,cols]=ker*(1<<k)
    learned=np.concatenate([pr['embedding'],extra],axis=1).astype(np.uint8)
    weights=np.concatenate([pr['kernel'],delta],axis=0).astype(np.int8)
    actual=learned.astype('float32')@weights.astype('float32')+bias
    print('Integer range',actual.min(),actual.max(),flush=True)
    assert np.array_equal(bias,bias.astype('int16'))
    active=np.any(y!=0,axis=1)
    rmse=lambda x:float(np.mean(np.square(x[active]))**.5)
    summary={'baseFeatures':int(w0.shape[0]),'extraFeatures':K*bits,'bits':bits,
       'beforeRMSE':rmse(error),'afterRMSE':rmse(y-actual),'maxError':float(np.max(np.abs(y-actual))),
       'minActivation':int(actual.min()),'maxActivation':int(actual.max())}
    return {**pr,'embedding':learned,'kernel':weights,'bias':bias.astype(np.int16)},summary

def run(src,dst,y,bits):
    pr=dict(np.load(src/'projection.npz',allow_pickle=False))
    new,summary=refine(pr,y,bits)
    spec=read(src,'spec');notes=read(src,'training')
    added=sum(a.size for a in new.values())-sum(a.size for a in pr.values())
    notes['params']+=int(added)
    notes['residualFit']=summary
    spec['features']=new['embedding'].shape[1]
    spec['baseFeatures']=summary['baseFeatures']
    spec['origin']=min(-17,summary['minActivation']-1)
    spec['modulus']=max(124,summary['maxActivation']-spec['origin']+2)
    checkpoint=dict(np.load(src/'weights.npz',allow_pickle=False))
    checkpoint.update({'projection.'+k:v for k,v in new.items()})
    assert src.resolve()!=dst.resolve()
    dst.mkdir(exist_ok=True,parents=True)
    for k in ['scenes.json','subjects.json','inks.json','language.json','noise.txt','reverse.u8']:
        shutil.copyfile(src/k,dst/k)
    np.savez_compressed(dst/'projection.npz',**new)
    np.savez_compressed(dst/'weights.npz',**checkpoint)
    new['bias'].astype('int16').tofile(dst/'bias.i16')
    new['kernel'].astype('int8').tofile(dst/'matrix.i8')
    np.packbits(new['embedding'],axis=1,bitorder='little').tofile(dst/'learned.bin')
    save(dst,'spec',spec);save(dst,'training',notes)
    print('Expanded',notes['params'],summary,flush=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('src',type=Path)
    parser.add_argument('dst',type=Path)
    parser.add_argument('--bits',type=int,choices=[2,3,4],default=3)
    parser.add_argument('--targets',type=Path)
    args=parser.parse_args()
    if args.targets:data=np.load(args.targets)
    else:
        from targets import targets
        data=targets(args.src)
    run(args.src,args.dst,data,args.bits)
