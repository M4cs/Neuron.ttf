"""Inspect the repeated-seed previews during optimization. No held or training images."""
from metrics import BASE,sha,read,dump,classes,differences,np
from proof import panels
def probe_if_ready(names):
    if not (BASE/'probe-fit.json').exists():return None
    import probe as p
    p.setup()
    assert read(p.PROOF)['probe']==sha(p.CKPT.read_bytes())
    weights=p.torch.load(p.CKPT,map_location='cpu',weights_only=True)
    assert tuple(weights['labels'])==names
    net=p.model(len(names));net.load_state_dict(weights['model']);net.eval()
    def apply(x,y):
        stats,out=p.evaluate(net,x,y,len(names))
        return {k:{s:stats[k][s] for s in ('old','new')} for k in ('rgb','gray','scrambled')}
    return apply
def main():
    names=classes()
    collect=probe_if_ready(names)
    stats=[]
    for path in sorted(BASE.glob('panel-*.npz')):
        _,a,step,n,labels=panels(path)
        assert tuple(labels)==names
        y=np.repeat(np.arange(len(names)),3)
        seeds=np.tile([41,903,18910],len(names))
        for i,g in enumerate((1.,1.7,2.5)):
            x=a[i].reshape(-1,64,96,3)
            keep=y>=5
            stats.append(dict(step=step,guidance=g,probe=collect(x,y) if collect else None,
                 newLabelDifferences=differences(x[keep],y[keep]-5,seeds[keep])))
    if not stats:raise RuntimeError('No panels on disk')
    dump(BASE/'exploratory.json',dict(explorationOnly=True,rows=stats,classes=names))
    for r in stats[-3:]:
        rgb=r['newLabelDifferences']['rgb']
        print(r['step'],r['guidance'],rgb['sameSeedOtherClass']['p50'],rgb['sameClassOtherSeed']['p50'],r['probe'])
if __name__=='__main__':main()
