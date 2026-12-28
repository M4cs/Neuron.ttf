"""Real Native parity against adjacent-color decision rules and common Vista tape."""
from ctxcollect import *
from native import Iris,Font,hb,decode,TTFont

def capture(f,line,step,parent):
    buf=hb.Buffer();buf.add_str(line);buf.guess_segment_properties()
    f.hb.set_variations({'PLAY':step})
    t=time.perf_counter()
    hb.shape(f.hb,buf)
    ms=(time.perf_counter()-t)*1000
    ids=np.fromiter((x.codepoint for x in buf.glyph_infos),'i4')
    m=f.meta
    assert m['paired']and len(ids)==3*N+1 and ids[-1]==m['end']
    run=ids[:-1].reshape(H,W,3)
    assert np.all(run[:,:,0]==np.array(m['xs'])[None,:]) and np.all(run[:,:,2]==np.array(m['ys'])[:,None])
    pos=np.array([(p.x_offset,p.y_offset,p.x_advance,p.y_advance) for p in buf.glyph_positions],'i4')
    assert np.array_equal(pos[-1],[0,0,f.W*f.scale,0])and not pos[:-1,2:].any()
    xy=pos[1:-1:3,:2].reshape(H,W,2)
    assert (xy[:,:,0]==np.arange(W)[None,:]*f.B*f.scale).all()
    assert (xy[:,:,1]==-np.arange(H)[:,None]*f.B*f.scale).all()
    z=run[:,:,1]-m['symbols'][0]
    assert z.min()>=0 and z.max()<len(parent)
    return z,parent[z],decode(z,f.book),ms,sha(ids),sha(pos)

def main(model,width):
    root=CTX/model/str(width)
    if (root/'report.json').exists():raise FileExistsError(root)
    true=BASE/model
    _,book,pal=loadcode(true)
    result=read(CTX/str(width)/'result.json')
    evidence=read(root/'build.json')
    assert result['tree']==digest(root/'tree.json')and result['table']==digest(root/'decoder.u16')
    assert evidence['font']==digest(root/'Latent.ttf')and evidence['parent']==digest(true/'Latent.ttf')
    tree=read(root/'tree.json')
    assert tree['depth']==1 and tree['features']==FEATURES
    branches=np.asarray(tree['branches'])
    _,u,v,d,a=branches.T
    assert len(np.unique(u))==len(u)and np.array_equal(v,np.arange(K,K+len(u)))
    mask=K+len(u)
    parent=np.r_[np.arange(K),u,K]
    route=np.full((2,K+1,17),-1,'i4')
    route[d,u,a]=v
    labels=np.vstack((book>>8,np.full((1,4),16,'i4')))
    assert labels.max()==16
    def predict(z):
        out=np.where(z==K,mask,z)
        for k,(_,offset,index)in enumerate(FEATURES):
            adjacent=np.roll(labels[z,index],-offset,axis=1)
            adjacent[:,0 if offset<0 else -1]=16
            q=route[k,z,adjacent]
            out=np.where(q>=0,q,out)
        return out.astype('i4')
    f=Font(root/'Latent.ttf')
    learned=np.fromfile(root/'decoder.u16','<u2').reshape(mask,-1)
    learned=np.vstack([learned,np.full((1,learned.shape[1]),ALPHA,'<u2')])
    assert np.array_equal(f.book,learned)and len(f.meta['symbols'])==len(parent)
    base=np.fromfile(CTX/str(width)/'base.u16','<u2').reshape(K,-1)
    args=read(true/'picks.json')
    m=Iris('lumen/'+model,False)
    records=[];times=[];lines=[];panels=[]
    for index in [0,1,2,3,4,12]:
        prompt,seed=args[index]
        line=m.text(prompt,seed)
        lines.append(line);frames=[]
        for step,(z,indices)in enumerate(m.sample(line)):
            pred=predict(z)
            ids,same,pixels,elapsed,gids,position=capture(f,line,step,parent)
            if not np.array_equal(pred,ids):
                bad=np.argwhere(pred!=ids)
                first=tuple(bad[0])
                raise ValueError((prompt,seed,step,len(bad),first,z[first],pred[first],ids[first]))
            assert np.array_equal(same,z)and np.array_equal(pixels,decode(pred,learned))
            changed=((ids>=K)&(ids!=mask))
            frames.append(dict(step=step,tokens=sha(z),ids=gids,pos=position,pixels=sha(pixels),ms=elapsed,
                branches=int(changed.sum()),masked=int((z==K).sum()),perimeter=int(changed[:,[0,-1]].sum())))
            times.append(elapsed)
        assert step==16 and frames[0]['masked']==N and frames[-1]['masked']==0
        ref=decode(z,base)
        upscale=2 if width==192 else 1
        image=lambda x:pal[x].repeat(upscale,axis=0).repeat(upscale,axis=1)
        p,q=image(ref),image(pixels)
        panels.append(np.stack([p,q,np.clip(np.abs(q.astype('i4')-p)*6,0,255).astype('u1')]))
        records.append(dict(prompt=prompt,seed=seed,tape=sha(line.encode()),trajectory=frames,
            changed=int(np.count_nonzero(ref!=pixels)),total=int(pixels.size)))
        print(width,prompt,seed,'native exact',len(frames),'stages',frames[-1]['branches'],'triggers',flush=True)
    np.stack(panels).tofile(root/'comparison.rgb')
    (root/'inputs.txt').write_bytes(('\n'.join(lines)+'\n').encode())
    report=dict(font=evidence['font'],inputs=digest(root/'inputs.txt'),rgb=digest(root/'comparison.rgb'),hb=hb.version_string(),
        width=width,stages=len(times),tokens=len(times)*N,pixels=len(times)*width*(width*2//3),
        shapeMs=dict(median=float(np.median(times)),p95=float(np.percentile(times,95))),
        changedPixelsFraction=float(sum(x['changed']for x in records)/sum(x['total']for x in records)),
        records=records)
    put(root/'report.json',report)
    print({k:v for k,v in report.items()if k!='records'},flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('model',type=label)
    p.add_argument('width',type=int,choices=[192,384])
    a=p.parse_args()
    main(a.model,a.width)
