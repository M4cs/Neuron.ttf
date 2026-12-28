"""Numerical controlled experiments on the exact font transition table."""
from common import *
from types import SimpleNamespace
from scipy.ndimage import label
from metrics import biggest
PAL=np.asarray(get(OUT/'varpantry/codec.json')['palette'][:16],dtype='u1')
BOOK=np.fromfile(OUT/'varpantry/decoder.u8','u1').reshape(4096,4)
HIST=packed(OUT/'varpantry/training.npz')
HISTMODE=HIST['support'][np.arange(2304),HIST['counts'].argmax(1)]
PRIOR=np.fromfile(OUT/'varpantry/independent.u16','<u2').reshape(2304,32)
DRAW=np.fromfile(OUT/'varpantry/transition.u16','<u2').reshape(2304,81,32)
LEARNMODE=mode(DRAW)
def model(draw=DRAW):
    pre=get(OUT/'varpantry/prior.json')
    return SimpleNamespace(draw=draw,mask=4096,steps=8,groups=np.array([*pre['classes'],0],dtype='u1'),clear=pre['R'])
def runs(z):
    out=[]
    for binary in z:
        ids,n=label(binary,np.ones((3,3),bool))
        comp=np.bincount(ids.ravel())[1:]
        out.append((binary.sum(),len(comp),np.count_nonzero(comp==1),comp.max(initial=0),comp[comp>=16].sum()))
    a=np.asarray(out)
    return dict(componentsPerPair=float(a[:,1].mean()),isolatedChangesPerPair=float(a[:,2].mean()),
        pctChangesIsolated=float(a[:,2].sum()*100/max(1,a[:,0].sum())),meanLargestCluster=float(a[:,3].mean()),
        pctChangesInClusters16plus=float(a[:,4].sum()*100/max(1,a[:,0].sum())))
def artifacts(pix):
    # Center differs and all eight neighboring labels are identical. Borders excluded.
    c=pix[...,1:-1,1:-1]
    n=pix[...,:-2,:-2]
    hit=c!=n
    for i in range(3):
        for j in range(3):
            if (i,j)!=(1,1):hit&=pix[...,i:i+126,j:j+190]==n
    return hit
def compare(x,y,u,v,extra=None,structure=False):
    changed=u!=v
    blocked=np.abs(coarse(u,PAL)-coarse(v,PAL))
    strong=blocked.mean(-1)>=CONFIG['strongBlock']['threshold']
    out=dict(latent=float((x!=y).mean()*100),pixels=float(changed.mean()*100),
             strongCells=float(strong.mean()*100),rgb8MAE=float(blocked.mean()))
    if structure:
        out.update(runs(changed))
        out['meanLargestStrongBlock']=float(np.mean([biggest(c) for c in strong]))
    if extra:
        for k,mask in extra.items():
            field=mask.repeat(2,0).repeat(2,1)
            if field.any():out[k]=float(changed[:,field].mean()*100)
    return out
def spread(z,extra=None,structure=False):
    pix=decode(z,BOOK)
    a,b=PAIRS
    out=compare(z[a],z[b],pix[a],pix[b],extra,structure)
    out['unique']=count(pix)
    out['isolatedColorsPerImage']=float(artifacts(pix).sum()/len(z))
    return out
def pair(x,y,masks=None):
    a,b=decode(x,BOOK),decode(y,BOOK)
    out=compare(x,y,a,b,masks)
    out['newIsolatedColorsPerImage']=float(np.count_nonzero(artifacts(a)&~artifacts(b))/len(x))
    return out
def context(z,t,groups):
    # Recover each actual pre-reveal context after sampling with a strict time inequality.
    ct=np.zeros_like(t)
    c=np.pad(groups[z],((0,0),(1,1),(1,1)))
    time=np.pad(t,((0,0),(1,1),(1,1)),constant_values=99)
    for f,(y,x) in zip([1,3,9,27],[(1,0),(1,2),(0,1),(2,1)]):
        sl=np.s_[:,y:y+64,x:x+96]
        ct+=f*np.where(time[sl]<t,c[sl],0)
    return ct
def branching(m,z,q):
    r=q['r'][0]
    ct=context(z,q['timing'],m.groups)
    assert np.array_equal(m.draw[r,ct,q['roll']],z)
    cur=m.draw[r,ct,::4].reshape(-1,8)
    flat=m.draw[np.broadcast_to(r,ct.shape),0,::4].reshape(-1,8)
    info={key:float(value.mean()) for key,value in entropy(cur).items()}
    info.update(differentFromMasked=float(np.any(flat!=cur,-1).mean()),sameRollChanged=float((m.draw[r,0,q['roll']]!=z).mean()))
    return info
def fields(q):
    a=q['actor'][0]
    return dict(opaque=a<2304,mixed=a>2304,world=a==2304,object=q['objectMask'][0])
def classify(pix,template):
    ref=coarse(template,PAL).reshape(N,-1)
    modes,indices=np.unique(ref,axis=0,return_inverse=True)
    flat=coarse(pix,PAL).reshape(-1,ref.shape[1])
    dist=np.stack([np.mean((flat-u)**2,-1) for u in modes],-1)
    ix=dist.argmin(-1).reshape(N,N)
    return dict(classes=len(modes),accuracy=float((ix==indices.reshape(-1,1)).mean()*100))
def average(items):
    if isinstance(items[0],dict):
        return {k:average([r[k] for r in items]) for k in items[0] if all(k in r for r in items)}
    if isinstance(items[0],str):return None
    return float(np.mean(items))
def test(m,i):
    q=raw_cache(i);z=q['full'];r=q['r'];local=r[0];t=q['timing'];roll=q['roll']
    base=z[0];natural=z[D,D];masks=fields(q);matches=HISTMODE[r]
    control=dict(normal=natural,fixed=base,selector=z[:,0],
        timingOnly=list(replay(m,local,t,np.broadcast_to(roll[:1],roll.shape)))[-1],
        rollOnly=list(replay(m,local,np.broadcast_to(t[:1],t.shape),roll))[-1],
        learnedGreedy=list(replay(m,local,t,roll,override=LEARNMODE))[-1],
        noNeighbors=m.draw[local,0,roll],priorSample=PRIOR[local,roll])
    varianceInputs=decode(z,BOOK)
    var=variance(varianceInputs)
    low=variance(coarse(varianceInputs,PAL))
    scope=dict(opaqueSites=int(masks['opaque'].sum()),mixedSites=int(masks['mixed'].sum()),
        worldSites=int(masks['world'].sum()),objectCells=int(masks['object'].sum()),activeTapedSites=float((base!=base[:1]).any(0).mean()*100))
    score=dict(classification=classify(varianceInputs,decode(matches,BOOK)),scope=scope,
        variance=dict(labels=var,rgb8=low),crossedSpread=dict(varyTape=var['total']*var['residualAfterHeader']*N/(N-1),
        varySelector=var['total']*(100-var['tape'])*N/(N-1)),branching=branching(m,base,q))
    score['spread']={key:spread(value,None if key in ('normal','selector') else masks,key in ('normal','fixed','selector')) for key,value in control.items()}
    targets=dict(histogramMode=matches[0],noNeighborMode=LEARNMODE[local,0],
                 **{k:v for k,v in control.items() if k not in ('normal','selector','fixed')})
    score['paired']={key:pair(base,value,masks) for key,value in targets.items()}
    score['paired']['naturalMode']=pair(natural,matches)
    return score
def study():
    m=model()
    results=[]
    for i,prompt in enumerate(ALL):
        x=test(m,i);results.append(x);spread0=x['spread']
        print(i,prompt,'normal/fixed',round(spread0['normal']['pixels'],3),round(spread0['fixed']['pixels'],3),
              'selector coarse',round(x['variance']['rgb8']['header'],4),'isolated fraction',round(spread0['fixed']['pctChangesIsolated'],3),flush=True)
    groups={name:average(z) for name,z in [('handling',results[:3]),('legacy',results[3:]),('all',results)]}
    out=dict(cases=[dict(prompt=p,**x) for p,x in zip(ALL,results)],groups=groups)
    publish('attribution.json',out)
    for label0,x in groups.items():
        s=x['spread'];p=x['paired']
        print(label0,'natural, selector, fixed, timing, draws, vs mode, vs noNeighbor, coarse header',
            *[round(float(z),4) for z in [*[s[k]['pixels'] for k in ('normal','selector','fixed','timingOnly','rollOnly')],p['histogramMode']['pixels'],p['noNeighbors']['pixels'],x['variance']['rgb8']['header']]])
if __name__=='__main__':study()
