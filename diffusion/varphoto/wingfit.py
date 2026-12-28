"""Fit conditional dependencies between three major latent regions.
Keep all learned patch priors, directions, local steps and responses fixed.
No additional image is stored. Default rows pass through untouched.
"""
from vista import *
from studio import finite,learner
import numpy as np,shutil
def wings(source,program,target,edition,beta=.35,align=False,halo=False,which=('cat','dog')):
    configure()
    src=PH/program;bank=PH/source;d=PH/target
    assert d!=src and d.parent==PH and beta>=0
    assert not (d/'Latent.ttf').exists()
    d.mkdir(exist_ok=True)
    for f in ['codec.json','transition.u16','sampler.json','independent.u16','decoder.u16','clusters.u16','direction.u16','world.u16',
            'components.json','controls.json','TF-FLOWERS-CREDITS.txt','COMMONS-CREDITS.txt','LICENSE-Metadata.txt']:
        shutil.copyfile(src/f,d/f)
    prior=read(src/'prior.json');ring=prior['ring']
    codec=read(src/'codec.json');codec.update(edition='Neuron '+edition)
    import hashlib
    sha=lambda b:hashlib.sha256(b).hexdigest()
    m=read(bank/'result.json')
    assert m==read(d/'components.json')['teacher'] and list(NAMES)==m['classes']
    assert 'wings' not in ring and ring['V']==2 and ring['S']==6 and ring['pack']>=3
    teach=[]
    for n,key in enumerate(m['digests']):
        batch=np.load(bank/f'latent{n:03}.npy')
        assert sha(batch)==key
        teach.append(batch)
    rates={};w=[];changes={};repair={}
    if halo:
        import torch
        from encode import init
        from detailer import load_up
        from studio import render
        init()
        c=torch.tensor(np.load(PH/'centers.npy'),device='cuda')
        upscale=load_up()
        assert read(d/'components.json')['upscale']=='neural'
    base=np.fromfile(d/'clusters.u16','<u2').reshape(-1,2,2,64,96)
    direction=np.fromfile(d/'direction.u16','<u2').reshape(64,96)
    assert not np.any(direction!=direction[:1]) and direction.max()<5
    assert len(base)==len(ring['even'])
    for j,key in enumerate(NAMES):
        for n,batch in enumerate(teach):
            slot=j*len(teach)+n
            direct=ring['even'][slot]
            head=slot*2
            if key not in which:
                w.extend([[direct[0],direct[2]] for _ in range(2)])
                continue
            q=learner(batch[j],2,return_probs=True)
            assert np.array_equal(head+np.apply_along_axis(finite,-1,q[:,::2].mean(0)),direct)
            if halo:
                proj=learner(batch[j],2)[0]
                restored=render(proj,len(teach),2,c,upscale)
                assert np.array_equal(restored.reshape(2,2,64,96),base[slot]),'Unexpected discrepancy in original fields'
                revised=render(proj,len(teach),2,c,upscale,halo=True)
                diff=revised!=restored
                boundary=np.flatnonzero(np.diff(direction[0]))
                touched=np.flatnonzero(diff.any((0,1)))
                assert set(touched)<=set(boundary)|set(boundary+1)
                assert not diff[[0,3]].any()
                repair[slot]=int(diff.sum())
                base[slot]=revised.reshape(2,2,64,96)
            if align:
                # Binary mixture labels are exchangeable. The shared odd conditional
                # assumes a common meaning, so match each region to the center by
                # maximizing agreement of TRAIN soft assignments before pooling.
                membership=q[:,:,0]-q[:,:,1]
                perm=(membership.T@membership[:,2]<0).astype(int)
                assert not perm[2]
                changes[slot]=perm.tolist()
                before=base[slot].copy()
                for a,flip in enumerate(perm):
                    if flip:q[:,a]=q[:,a,::-1].copy()
                    if a>=5:continue
                    columns=np.flatnonzero(direction[0]==a)
                    for r in range(2):
                        for t in range(2):
                            base[slot,r,t][:,columns]=before[r^flip,t^perm[a+1]][:,columns]
                assert np.array_equal(np.sort(before.reshape(4,-1),axis=0),np.sort(base[slot].reshape(4,-1),axis=0))
                ring['even'][slot]=(head+np.apply_along_axis(finite,-1,q[:,::2,:].mean(0))).tolist()
                bridge=np.full((2,2,2),.05)
                for i in range(1,6,2):
                    bridge+=np.einsum('na,nb,nc->abc',q[:,i-1],q[:,(i+1)%6],q[:,i])
                ring['bridge'][head:head+2]=(head+np.apply_along_axis(finite,-1,bridge)).tolist()
            x=np.stack([q[:,2].T@q[:,a]+beta for a in (0,4)],axis=1)
            table=head+np.apply_along_axis(finite,-1,x)
            assert (table>=head).all() and (table<=head+1).all()
            w.extend(table.tolist())
            rates.setdefault(key,[]).extend((np.maximum((table==head).mean(-1),(table==head+1).mean(-1))).ravel().tolist())
    ring.update(wings=w)
    if align or halo:
        base.tofile(d/'clusters.u16')
        rec=read(d/'components.json')
        rec['posterior']=sha((d/'clusters.u16').read_bytes())
        rec['relabelled']=align
        rec['onePixelHalo']=halo
        put(d/'components.json',rec)
        print('Relabelled',sum(sum(a) for a in changes.values()),'of',6*len(changes),'vertices')
    if halo:print(sum(repair.values()),"posterior cells with a corrected one-pixel halo")
    detail=dict(halo=halo,repairs=repair,align=align,permutations=changes,parent=program,source=source,fit=list(which),beta=beta,average={k:float(np.mean(x)) for k,x in rates.items()},
            features='Conditional P(left | center, style) and P(right | center, style), fit on 16 soft regional memberships. Other classes keep original probabilities.',
            prev=sha((src/'prior.json').read_bytes()),clusters=sha((d/'clusters.u16').read_bytes()))
    put(d/'wings.json',detail);put(d/'prior.json',prior);put(d/'codec.json',codec)
    print(target,len(w),'rows. Mean probability of most likely off-center states',detail['average'])
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('source');ap.add_argument('program');ap.add_argument('target');ap.add_argument('edition')
    ap.add_argument('--beta',default=.35,type=float)
    ap.add_argument('--align',action='store_true')
    ap.add_argument('--halo',action='store_true')
    wings(**vars(ap.parse_args()))
