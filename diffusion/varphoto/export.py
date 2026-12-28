"""Finite quantile export. This path never reads a photo, a synthetic frame
or the image a caller wants to generate."""
from score import *
def export(out,temperature=.68,levels=16,guidance=1.25,scale=0):
    m,book,palette=load_book()
    path=PH/'score.npz'
    assert sha(path.read_bytes())==read(PH/'fit.json')['score']
    raw=np.load(PH/'training.npz')
    learned=np.load(path)
    net=MaskScore(dict(R=MAX_R,top=TOP),torch.tensor(raw['counts']))
    net.load_state_dict({k:torch.as_tensor(learned[k]) for k in net.state_dict()})
    support=torch.tensor(raw['support'].astype('i4')).long()
    light=torch.tensor((palette[book].mean(1)@np.array([.3,.59,.11])).astype('f'))
    # Sorting by luminance changes how matched quantiles correlate, not the mass of any output.
    order=torch.argsort(light[support],dim=1,stable=True)
    with torch.inference_mode():
        env=contexts(None,'cpu')
        r=torch.arange(MAX_R)
        data=net(r.repeat_interleave(81),env.repeat(MAX_R,1)).view(MAX_R,81,-1)
        empty=data[:,:1]
        logit=empty+guidance*((data-empty).nan_to_num(nan=0))
        if scale:
            # Optional energy term calibrated on the training centroids only.
            x=torch.as_tensor(palette[book],dtype=torch.float32)[support]
            y=torch.as_tensor(np.load(PH/'centers.npy'),dtype=torch.float32).reshape(MAX_R,1,4,3)
            deviation=x-y
            mu=deviation.mean(2,keepdim=True)
            # Penalize color drift without flattening high-frequency contours.
            energy=.82*mu.square().mean((2,3))+.18*deviation.square().mean((2,3))
            logit=logit-energy[:,None,:]/(2*scale*scale)
        p=(logit/temperature).softmax(-1)
        assert torch.allclose(p.sum(-1),torch.ones_like(p[:,:,0]),atol=.00001)
        c=p.gather(-1,order[:,None,:].expand_as(p)).double().cumsum(-1)
        q=((torch.arange(levels)+.5)/levels).double().expand(MAX_R,81,levels).contiguous()
        ids=torch.searchsorted(c,q)
        table=support.gather(1,order).gather(1,ids.flatten(1)).view(MAX_R,81,levels)
        result=table.repeat_interleave(32//levels,-1).numpy().astype('<u2')
    out.mkdir(exist_ok=True,parents=True)
    result.tofile(out/'transition.u16');result[:,0].tofile(out/'independent.u16')
    book.tofile(out/('decoder.u16' if m.get('inkBits')==16 else 'decoder.u8'))
    m['edition']='Neuron Iris' if not PROFILE else 'Neuron Vista'
    if PROFILE:
        for src,dst in [('CREDITS.txt','COMMONS-CREDITS.txt'),('LICENSE-Metadata.txt','LICENSE-Metadata.txt')]:shutil.copyfile(MIX/src,out/dst)
    m['credits'][0][1]='Neuron.ttf by Max Bridgland. Experimental photographic diffusion in OpenType.'
    put(out/'codec.json',m)
    shutil.copyfile(CACHE/'LICENSE.txt',out/'TF-FLOWERS-CREDITS.txt')
    put(out/'sampler.json',dict(levels=levels,steps=T,bins=32,temperature=temperature,guidance=guidance,score=sha(path.read_bytes()),transition=sha(result),classes=sha(learned['classes'])))
    if scale:put(out/'sampler.json',{**read(out/'sampler.json'),'scale':scale})
    print('Fitted masked decisions',result.size,'distinct latent codes',len(np.unique(result)),flush=True)
    return dict(classes=learned['classes'].tolist(),R=MAX_R,w=96,h=64,K=K,decoder=sha(book),structural=True,expertBank=2048,folded=True)
if __name__=='__main__':
    init()
    base=PH/sys.argv[1]
    put(base/'common.json',export(base))
