"""Compare one-pass replay with each checkpoint rendered separately."""
from verify import read,font,meta,N,W,H,em,tape,speeds,hb,np,time
import sys
def shape(phrase,noise=tape):
    frames=meta['replay']
    t=len(frames)
    buf=hb.Buffer()
    font.set_variations({'PLAY':17})
    buf.add_str(phrase+'|'+noise);buf.guess_segment_properties()
    start=time.perf_counter()
    hb.shape(font,buf)
    elapsed=time.perf_counter()-start
    a=np.fromiter((g.codepoint for g in buf.glyph_infos),dtype='int32')
    if meta.get('filmStart') is not None:
        assert len(a)==(t+1)*N+2 and a[0]==meta['head'] and a[-1]==2,(phrase,len(a))
        run=a[1:-1].reshape(N,t+1)
        assert np.array_equal(run[:,0],np.arange(N)+meta['filmStart'])
        pos=np.array([(q.x_offset,q.y_offset,q.x_advance) for q in buf.glyph_positions],np.int32)
        assert pos[:,2].sum()==W*(em//H) and not pos[:-1,2].any()
        where=pos[1:-1,:2].reshape(N,t+1,2)[:,1:]
        x=(np.arange(N)%W)[:,None]
        y=(np.arange(N)//W)[:,None]+H*np.arange(t-1,-1,-1)[None,:]
        assert (where[:,:,0]==x*(em//H)).all() and (where[:,:,1]==-y*(em//H)).all()
        return run[:,1:][:,::-1].T,elapsed
    assert len(a)==3*N*t+2 and a[0]==meta['head'] and a[-1]==2,(phrase,len(a),a[:22],a[-8:])
    run=a[1:-1].reshape(-1,3)
    pos=np.array([(q.x_offset,q.y_offset,q.x_advance) for q in buf.glyph_positions],np.int32)
    assert pos[:,2].sum()==W*(em//H) and not pos[:-1,2].any()
    where=pos[2:-1:3,:2]
    x,y=run[:,0]-meta['x'][0],run[:,2]-meta['y'][0]
    assert np.array_equal(where,np.stack((x,-y),1)*(em//H)),(where[:5],x[:5],y[:5])
    assert np.array_equal((y%H)*W+x,np.repeat(np.arange(N),t))
    order=np.argsort(y*W+x)
    assert np.array_equal((y*W+x)[order],np.arange(t*N))
    return run[order,1].reshape(t,-1),elapsed
def check(phrase,noise=tape):
    strip,elapsed=shape(phrase,noise)
    print('Full strip',phrase,strip.size,'sampled cells',round(elapsed,3),'seconds',flush=True)
    speeds.clear()
    for frame,step in zip(strip,meta['replay']):
        expected=read(phrase+'|'+noise,step)[:,2]
        bad=np.where(frame!=expected)[0]
        if len(bad):raise AssertionError((phrase,step,len(bad),bad[:10],frame[bad[:10]],expected[bad[:10]]))
    print('All %d frames match | independent %.3f s | %.2fx faster | final %.3f s'%(len(speeds),sum(speeds)/1000,sum(speeds)/1000/elapsed,speeds[-1]/1000),flush=True)
if __name__=='__main__':
    for phrase in (sys.argv[1:] or ['a cow jumping over the moon','a blue toad driving a car','a fox wearing a crown wearing sunglasses driving a car 8012']):
        check(phrase)
