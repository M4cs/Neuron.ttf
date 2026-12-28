"""Recompute the numerical sampler and two ablations. Never load source target pixels here."""
from settings import *
from infer import Sampler
import argparse

def decode(book,z):
    n,h,w=z.shape
    return book[z].reshape(n,h,w,4,4).transpose(0,1,3,2,4).reshape(n,h*4,w*4)

def noise(m,n):
    lut=np.full(256,255,'u1')
    lut[np.frombuffer(m.alphabet.encode(),np.uint8)]=np.arange(32)
    s=''.join(m.text('',6400+i)[1:-1] for i in range(n))
    tape=lut[np.frombuffer(s.encode(),'u1')].reshape(n,-1)
    assert tape.shape==(n,m.n*2+1) and tape.max()<32
    return tape

def reverse(m,r,tape,base,mode):
    n,h,w=r.shape
    draws=tape[:,1:].reshape(n,h,w,2)
    order=draws[...,0].astype('i4')*m.steps//32
    rolls=draws[...,1]
    z=np.full_like(r,m.mask)
    groups=m.groups.astype('u1')
    assert groups.max()<=2 and m.draw.shape[1:]==(81,32)
    for t in range(m.steps):
        b=np.pad(groups[z],((0,0),(1,1),(1,1)))
        context=b[:,1:-1,:-2]+3*b[:,1:-1,2:]+9*b[:,:-2,1:-1]+27*b[:,2:,1:-1]
        sel=order==t
        z[sel]=m.draw[r[sel],context[sel],rolls[sel]]
    assert z.max()<m.mask
    latent=dict(mode=mode[r],independent=base[r,rolls],full=z)
    return {k:decode(m.decoder,v) for k,v in latent.items()},latent

def run(models,out):
    info=get(MIX/'test_transfer.json')
    assert info['conditionSource']==digest(D/'varbeasts'/'prior.json')
    assert digest(MIX/'test_transfer.npz')==info['export']
    with np.load(MIX/'test_transfer.npz') as held:
        assert held.files==['r']
        rep=held['r']
    assert rep.shape==(936,32,48)
    manifest={};same=None
    for name in models:
        folder=D/name
        m=Sampler(folder,folder,trace=False)
        checks=get(out/(name+'-checks.json'))
        assert hashes(folder).items()<=checks['files'].items()
        assert m.n==1536 and m.steps==8 and m.draw.shape[0]==12480
        with np.load(folder/'training.npz') as tr:
            counts=tr['counts'];support=tr['support']
        assert np.all(counts[:,0]>0) and np.all(counts[:,0]==counts.max(1))
        mode=support[:,0]
        base=np.fromfile(folder/'independent.u16','<u2').reshape(-1,32)
        tape=noise(m,len(rep))
        with np.load(out/(name+'.npz')) as f:
            raw=f['frames'];native=f['r'];taps=f['tape']
        assert sha(raw)==checks['pixels'] and sha(taps)==checks['tape'] and sha(native)==checks['conditions']
        signature=(sha(tape),sha(native),sha(taps),checks['files']['decoder.u8'],checks['files']['controlsPlan'],sha(m.groups))
        if same is None:same=signature
        assert same==signature
        manifest[name]={}
        for split,r,t in [('native',native,taps),('control',rep,tape)]:
            frames,codes=reverse(m,r,t,base,mode)
            if split=='native':
                assert np.array_equal(raw,frames['full'])
            manifest[name][split]=dict(count=len(t),r=sha(r),tape=sha(t),pixels={k:sha(v) for k,v in frames.items()},latent={k:sha(v) for k,v in codes.items()},codesChangedVsMode={k:float(np.mean(v!=codes['mode'])) for k,v in codes.items()})
            np.savez_compressed(out/(name+'-'+split+'.npz'),**frames,**{'z'+k:v for k,v in codes.items()})
            print(name,split,'verified',len(t),manifest[name][split]['codesChangedVsMode'],flush=True)
    put(out/'numerical.json',dict(samplers=manifest,conditionFile=info,seedStart=6400))
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--models',nargs='+',default=MODELS)
    ap.add_argument('--out',default='run')
    args=ap.parse_args()
    run(args.models,directory(args.out))
