"""Synthetic and metadata-only checks. Uses the frozen training-only CPU classifier."""
import refine as r
import refdata as d
from metrics import BASE,read,classes,np,sha
import torch,sys

def main():
    torch.manual_seed(672301);torch.set_num_threads(1)
    reader=r.reader_for(classes(),device='cpu')
    t=torch.tensor([0.,.17,.18,.29,.45,.6,.73,.87,.88,.95,1.])
    keep=torch.ones_like(t,dtype=torch.bool);keep[4]=False
    clean=torch.rand((len(t),3,64,96))*2-1
    a=(clean+.2*torch.randn_like(clean)).requires_grad_(True)
    geo,feat,gate=r.auxiliary('features',reader,a,clean,t,keep)
    grad=torch.autograd.grad((geo*.02+feat*.018).mean(),a)[0]
    on=gate!=0
    assert torch.equal(torch.nonzero(on).flatten(),torch.tensor([3,5,6,7]))
    assert not torch.any(grad[~on]!=0) and torch.all(grad[on].flatten(1).norm(dim=1)>0)
    assert not torch.any(geo[~on]) and not torch.any(feat[~on])
    perfect=r.auxiliary('features',reader,clean,clean,t,keep)
    assert perfect[0].max()==0 and perfect[1].max()<1.e-9
    same=r.auxiliary('control',reader,a,clean,t,keep)
    assert not torch.any(same[0]) and not torch.any(same[1])
    assert not any(q.grad is not None or q.requires_grad for q in reader.parameters())
    print('Auxiliary branch isolates retained, moderate-noise examples. Frozen classifier passed.')
    if len(sys.argv)>1:
        a,u,b,v,meta=d.audit_source(sys.argv[1])
        first,summary=d.plan_for(len(a),b,meta['classes'],d.TARGETS,12000,56,626142)
        second,summary2=d.plan_for(len(a),b,meta['classes'],d.TARGETS,12000,56,626142)
        assert np.array_equal(first,second) and summary==summary2
        target=set(d.TARGETS)
        labels=np.array([r['category'] for r in a+b])
        assert not set(labels[first[:,14:28]].ravel())&target
        assert set(labels[first[:,28:]].ravel())==target
        if sys.argv[1] in ('focused','focused-eval'):
            assert all(row['viewScore']>=d.MIN_VIEW for row in b if row['category'] in target)
        assert all(t['maxAfter']<=3./t['n']+1.e-12 for t in summary.values())
        print('Verified schedule',sha(first),'held sequence',meta['preservedTestRows'])
if __name__=='__main__':main()
