"""Read-only train provenance checks and local, optional detector agreement diagnostics."""
from blend import *
from stalks import check
from freeze import verify
from scipy.ndimage import binary_dilation,binary_erosion
import argparse

def compare_mask(a,b):
    a=a>127;b=b>127
    ea=a&~binary_erosion(a,cross)
    eb=b&~binary_erosion(b,cross)
    p=np.sum(ea&binary_dilation(eb,cross))/max(1,ea.sum())
    r=np.sum(eb&binary_dilation(ea,cross))/max(1,eb.sum())
    return dict(iou=float(np.sum(a&b)/max(1,np.sum(a|b))),f1=float(2*p*r/max(p+r,1e-9)))

def audit(write_results=False):
    for name in ['.','v2','stems']:
        p=dst/name
        test=check(p) if name=='stems' else verify(p)
        expected=read(p/'summary.json')
        assert test['sha256']==expected['sha256']
        if name!='.':assert test['sha256']==read(p/'LOCK.json')['sha256']
        assert (p/'LICENSE.txt').read_bytes()==(src/'LICENSE.txt').read_bytes()
        print('Verified',name,test.get('rows',test.get('count')),test['owners'],'owners')
    models={'peak':'full','polar':'ring','dominant':'clean'}
    masks={}
    for name,path in models.items():
        records,matrices=load(dst/path)
        masks[name]={r['index']:matrices[r['maskIndex']] for r in records}
    rows,A=load(dst/'v2')
    previous={r['index'] for r in load(dst)[0]}
    records=[]
    for r in rows:
        srcname=r['source'];ix=r['index']
        a=A[r['maskIndex']]
        assert np.array_equal(masks[srcname][ix],a)
        comparisons={k:compare_mask(a,v[ix])for k,v in masks.items() if k!=srcname and ix in v}
        records.append(dict(index=ix,maskIndex=r['maskIndex'],category=r['category'],tier=r['tier'],source=srcname,comparisons=comparisons,previous=ix in previous,
                          bestIoU=max((q['iou'] for q in comparisons.values()),default=None),
                          bestBoundaryF1=max((q['f1'] for q in comparisons.values()),default=None)))
    def summarize(rows):
        avail=[v for v in rows if v['comparisons']]
        if not avail:return dict(count=len(rows),crossChecked=0)
        return dict(count=len(rows),crossChecked=len(avail),agreement85=sum(r['bestIoU']>=.85 for r in avail),
                    medianBestIoU=float(np.median([r['bestIoU']for r in avail])),
                    medianBestBoundaryF1=float(np.median([r['bestBoundaryF1']for r in avail])))
    report=dict(all=summarize(records),core=summarize([r for r in records if r['tier']=='core']),
                extra=summarize([r for r in records if r['tier']=='extra']),
                byCategory={k:summarize([r for r in records if r['category']==k])for k in CATS},
                overlap=sum(r['previous']for r in records),
                note='Independent proposal methods share color cues. Overlap checks stability only. Different methods can center different blooms in the same photo.')
    if write_results:
        write(dst/'agreement.json',report)
        (dst/'agreement.jsonl').write_bytes(''.join(json.dumps(r)+'\n'for r in records).encode())
    print(report)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--report',action='store_true',help='Save diagnostics alongside, outside of the locked training subsets.')
    audit(p.parse_args().report)
