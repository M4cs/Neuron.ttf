"""One-factor matched changes. Compare each to the same exact reference within class."""
from origin import *
def pilot(p):
    out={};meta=[];imgs=[]
    for cl,label in enumerate(p.labels):
        trial=dict(base=p.compose(cl,0),mode=p.compose(cl,1),region=p.compose(cl,0,region=1),
                   background=p.compose(cl,0,back=1),local=p.compose(cl,0,tape=1),order=p.compose(cl,0,order=1),roll=p.compose(cl,0,roll=1))
        results={}
        for tag,t in trial.items():
            x=p.eval(t,check=True,trace=tag=='base' and cl==0)
            results[tag]=x
            if tag!='base':out.setdefault(tag,[]).append(rgbpairs(results['base'],x))
            meta.append(dict(**p.last,tag=tag,cl=cl))
            imgs.append(x)
    report=dict(summaries={k:loss_summary(v) for k,v in out.items()},nativeFrames=p.hp,classes=p.classes,records=meta)
    save(p.target/'pilot.json',report)
    np.save(p.target/'pilot.npy',np.stack(imgs))
    print(p.hp,{k:{n:round(d['mean'],3) for n,d in v.items()} for k,v in report['summaries'].items()})
if __name__=='__main__':pilot(Probe(options(__doc__).parse_args()))
