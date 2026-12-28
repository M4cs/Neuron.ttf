"""Matched TRAIN-only controls for sparse evaluation probes."""
from ctxlinear import *
from projection import solve,post,layers,compress
from evaluate import bicubic,Quantizer

def baseline():
    z,code,pal,mask,y=train()
    with np.load(OUT/'training.npz') as fit:count,total=fit['count'][0],fit['sums'][0]
    mean,prior,_=solve(count,total,code,pal)
    field=post(mean,prior,count,8)
    quant=Quantizer(pal)
    table=quant.tree.query(field.reshape(-1,3))[1].reshape(K,16).astype('u1')
    table=compress(table,field,count,pal)
    assert layers(table)<=65535
    np.save(CTX/'centers.npy',table)
    calibration=np.flatnonzero(~mask)
    names=['repeat','tile','bicubic','bicubic255']
    errors=np.zeros((4,2),'f8')
    for k,i in enumerate(calibration):
        low=render(pal[code],z[i])
        high=bicubic(low)
        methods=[blocks(low.repeat(2,0).repeat(2,1),4),pal[table[z[i]]],
                 blocks(high,4),blocks(quant(high),4)]
        every=(k//12)%8
        for a,x in enumerate(methods):
            e=np.square(x.reshape(-1,48).astype('i4')-y[i].reshape(-1,48))
            errors[a]+=e.sum(dtype='i8'),e[every::8].sum(dtype='i8')
    n=len(calibration)*H*W*48
    results={name:dict(full=errors[j,0]/n,probe=errors[j,1]*8/n)for j,name in enumerate(names)}
    print(results,flush=True)
    expected=read(OUT/'ceiling.json')['scores']
    for key in ['repeat','bicubic','bicubic255']:assert abs(expected[key]['mse']-results[key]['full'])<1e-6
    put(CTX/'controls.json',dict(mse=results,calibration=len(calibration),positions=n//48,probePositions=n//(48*8),layers=layers(table)))
if __name__=='__main__':baseline()
