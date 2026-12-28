"""Counterfactual alpha-preserving readouts, keyed only by current actor conditions."""
from stages import *
def subt(t):
    return t.reshape(-1,2,2,2,2).transpose(0,1,3,2,4).reshape(-1,4)
def test():
    replay=tapes()
    bg=tiles(replay(worlds))
    base=tiles(f['native'])
    mc=np.load(BASE/'factors.npz')['mixedCenters'].astype('f4')
    h=safe(mc.reshape(-1,16,17)**2)
    alpha=h[...,16]
    labels=h[...,:16].argmax(-1)
    fg=actors[mixed]-R-1
    out={}
    for k,t in [('alpha15',.15),('alpha30',.30),('alpha50',.50),('alpha70',.70)]:
        y=base.copy()
        y[mixed]=np.where(1.-alpha[fg]>t,labels[fg],bg[mixed])
        out[k]=undo(y)
    y=base.copy()
    y[mixed]=np.where(h[fg].argmax(-1)==16,bg[mixed],labels[fg])
    out['alphaMode']=undo(y)
    # A single reverse pass. Unchanged opaque controls, world evidence on every boundary.
    onepass=tiles(replay(np.where(mixed,worlds,fused)))
    codes=h.argmax(-1).astype('u1')
    y=onepass.copy()
    y[mixed]=np.where(codes[fg]==16,onepass[mixed],codes[fg])
    out['singleAlpha']=undo(y)
    # Compile-time reindexing control. A single tile code sees only the foreground layer.
    # Unlike the native routing experiment, this variant assumes the face and body are already aligned.
    u,ii=uniq(tiles(np.load(ROOT/'layers.npz')['actor'])[mixed])
    obs=np.eye(17,dtype='f4')[u]
    for key,cost in [('hard',np.eye(17,dtype='f4')[codes]),('soft',h)]:
        assigned=best(obs,cost)[ii]
        y=onepass.copy()
        y[mixed]=np.where(codes[assigned]==16,onepass[mixed],codes[assigned])
        out['align'+key]=undo(y)
    ping('alpha glyphs',len(np.unique(codes,axis=0)),len(np.unique(codes[fg],axis=0)))
    # Keep existing opaque route intact, render 4x4 actor controls over independently sampled background.
    # No source pixels, teacher or selector-specific labels enter the alpha tests above.
    full=np.load(ROOT/'layers.npz')['actor']
    tt=tiles(full)
    y=base.copy()
    y[mixed]=np.where(tt[mixed]==16,bg[mixed],tt[mixed])
    out['alphaTeacher']=undo(y)
    sub=np.unique(subt(book),axis=0)
    teacher=np.load(ROOT/'teachers.npz')['teacherMode']
    obs,ix=uniq(subt(tiles(teacher)))
    small=sub[best(np.eye(16,dtype='f4')[obs],np.eye(16,dtype='f4')[sub])[ix]]
    fine=small.reshape(-1,2,2,2,2).transpose(0,1,3,2,4).reshape(base.shape)
    # 241-entry masked alphabet. Encode only a single predicted ink color per transparent 2x2,
    # preserving the occupancy mask exactly. Opaque details use the existing book's quadrants.
    a=subt(tt)
    ip=a!=16
    n=np.zeros((len(a),17),dtype=np.uint8)
    np.add.at(n,(np.arange(len(n))[:,None],a),1)
    ink=n[:,:16].argmax(-1).astype('u1')
    fg=np.where(ip,ink[:,None],16)
    opaque=ip.all(-1)
    label,route=uniq(a[opaque])
    fg[opaque]=sub[best(np.eye(16,dtype='f4')[label],np.eye(16,dtype='f4')[sub])[route]]
    layer=fg.reshape(-1,2,2,2,2).transpose(0,1,3,2,4).reshape(base.shape)
    ping('241 alpha + 2338 opaque dictionary')
    for name,where in [('alpha2Mixed',mixed),('alpha2Ink',actors!=R)]:
        top=tiles(replay(np.where(where,worlds,fused)))
        top[where]=np.where(layer[where]==16,top[where],layer[where])
        out[name]=undo(top)
    x=tt.reshape(-1,16)
    # Deployment-independent sparse priority. Rank by foreground complexity and transparency count.
    distinct=np.zeros((len(x),17),dtype=bool)
    distinct[np.arange(len(x))[:,None],x]=True
    colors=distinct.sum(-1).reshape(mixed.shape)
    for name,q in [('mixed2',mixed),('ink2',actors!=R),('sparse2',mixed|(colors>=4))]:
        out[name]=undo(np.where(q[...,None],fine,base))
        ping(name,'sites',q.sum()/len(q),'percent',q.mean()*100)
    # Cost controls. Foreground detail selection uses numerical teacher and pre-sampling, no artwork.
    for budget in (64,128,256):
        est=np.where(tt==16,bg,tt)
        score=(est!=base).sum(-1)*(actors!=R)
        mask=np.zeros_like(mixed)
        for a,vals in zip(mask,score):
            a.ravel()[np.argsort(-vals.ravel(),kind='stable')[:budget]]=True
        out['post'+str(budget)]=undo(np.where(mask[...,None],fine,base))
    np.savez_compressed(ROOT/'detail.npz',**out)
    ref,z=masks()
    for k,x in out.items():
        scores=evaluate(ref,z,x)
        ping(k,*[f'{q}={scores[q]}' for q in ['all','ink','mixed','eye','spoke','gap']])
if __name__=='__main__':test()

