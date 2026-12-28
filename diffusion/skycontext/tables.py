"""Lower source network, marginal, bit-histogram and directional conditionals to 16 quantiles."""
from core import *
import torch,time
torch.set_num_threads(1)
METHODS=['mode','independent','blank','netMode','net','binary','edgeMode','edge','netCold','netWarm','edgeCold','edgeWarm']
def head(i):return get(OUT/(LEVELS[i]+'-head.npz'))
def neural(i,d):
    root=folder(i)
    verify(root/'weights.npz',read(root/'sampler.json')['weights'])
    params=get(root/'weights.npz')
    w={k:v.astype('float64') for k,v in params.items()}
    counts=d['counts'].astype('float64')
    with np.errstate(divide='ignore'):base=np.log(counts/counts.sum(1,keepdims=True))
    c=np.arange(81)
    cc=np.stack([(c//(3**j))%3 for j in range(4)],1)
    onehot=np.eye(3)[cc].reshape(81,12)
    logits=np.empty((len(counts),81,counts.shape[1]),dtype='float64')
    for ix in range(0,len(counts),64):
        r=slice(ix,ix+64)
        field=np.repeat(w['r.weight'][r,None],81,axis=1)
        h=np.concatenate((field,np.broadcast_to(onehot,(len(field),*onehot.shape))),axis=2)
        for j in (0,2,4):
            h=h@w[f'net.{j}.weight'].T+w[f'net.{j}.bias']
            if j<4:h=h/(1+np.exp(-h))
        logits[r]=base[r,None]+h
    return logits
def logits(i,kind,d):
    if kind=='net':return neural(i,d)
    if kind=='marginal':
        with np.errstate(divide='ignore'):return np.log(d['counts'].astype('float64'))[:,None,:]
    p=OUT/f'{LEVELS[i]}-{kind}-weights.npz'
    verify(p,read(ROOT/(LEVELS[i]+'-fit.json'))[kind]['sha256'])
    with np.errstate(divide='ignore'):return np.log(get(p)['probability'])

def quantize(a,support,temp):
    n,b,c=a.shape
    if temp==0:
        labels=np.take_along_axis(support[:,None],a.argmax(2)[:,:,None],axis=2)
        return np.repeat(labels,16,axis=2)
    roll=(torch.arange(16,dtype=torch.float64)+.5)/16
    table=np.empty((n,b,16),'<u2')
    for k in range(0,n,128):
        sl=slice(k,k+128)
        score=torch.from_numpy(a[sl])
        q=(score/temp).softmax(2).cumsum(2)
        q=torch.round(q*2**40)/2**40
        q[:,:,-1]=1
        ids=torch.searchsorted(q,roll.expand(*q.shape[:2],16).contiguous()).numpy()
        table[sl]=np.take_along_axis(support[sl,None],ids,axis=2)
    return table
def edge_role(kind):return 'edge' if kind.startswith('edge') else 'binary'
def tablepath(i,name):return OUT/f'{LEVELS[i]}-{name}.npz'
def readtable(i,name):
    f=tablepath(i,'net' if name=='blank' else name)
    tbl=get(f)['q']
    return tbl[:,:1] if name=='blank' else tbl
def generate(i,name,r,inputs):
    return run(r,inputs,readtable(i,name),codes(i,edge_role(name)),i)
def emit(i):
    t=time.perf_counter()
    d=head(i)
    support=d['support']
    base=read(folder(i)/'sampler.json')['temperature']
    report={}
    settings={'marginal':{'mode':0,'independent':base},'net':{'net':base,'netMode':0,'netCold':.25,'netWarm':.80},
           'binary':{'binary':base},'edge':{'edge':base,'edgeMode':0,'edgeCold':.25,'edgeWarm':.80}}
    for role,variants in settings.items():
        z=logits(i,role,d)
        for name,temperature in variants.items():
            table=quantize(z,support,temperature)
            if name=='net':assert np.array_equal(table,original(i))
            if name=='independent':
                indep=np.fromfile(folder(i)/'independent.u16','<u2').reshape(-1,32)
                assert np.array_equal(table[:,0],indep[:,::2]) and np.array_equal(indep[:,::2],indep[:,1::2])
            if name=='mode':assert np.array_equal(table[:,0,0],support[:,0])
            path=tablepath(i,name)
            np.savez_compressed(path,q=table)
            report[name]=dict(temperature=temperature,bins=16,contexts=table.shape[1],draws=table.size,
                decisions=hashlib.sha256(table.tobytes()).hexdigest(),nonconstant=float((table[:,:,0]!=table[:,:,-1]).mean()))
        del z
    print(i,'quantized',len(report),'net exact',round(time.perf_counter()-t,1),flush=True)
    return report
if __name__=='__main__':
    preflight();style_preflight()
    save(ROOT/'tables.json',{LEVELS[i]:emit(i) for i in range(3)})
