"""Measure detail, occupancy and variation on held-out shifts of the same icons.
Not a human preference metric or a claim of open-world generalization.
"""
from reference import *
import sys
def metrics(folder=root, class_ids=None, starts=2):
    objs=np.load(folder/'object-data.npy',mmap_mode='r')
    scenes=np.load(folder/'scene-data.npy',mmap_mode='r')
    if class_ids is None:
        class_ids=np.unique(np.rint(np.linspace(1,len(objs)-1,96)).astype(int))
    report=[]
    for j,o in enumerate(class_ids):
        s=0
        # Held-out label consensus for an icon against studio paper.
        y=objs[o,-24:].astype(int)
        y=np.where(y>0,y+7,scenes[0,-24:])
        mask=(y>=8)
        expected=(mask.sum(0)>=12)
        def edge(mask):
            padded=np.pad(mask,1)
            return mask&~(padded[1:-1,:-2]&padded[1:-1,2:]&padded[2:,1:-1]&padded[:-2,1:-1])
        act=edge(expected)
        draws=[]
        for seed in range(starts):
            x=list(sample(o,s,5218+seed))[-1].reshape(H,W)
            a=x>=8;b=edge(a)
            bg=(y[0]<8)
            outer=~mask.any(0)
            draws.append(x)
            report.append([(a&expected).sum()/(a|expected).sum(),
                2*(b&act).sum()/max(int(b.sum()+act.sum()),1),
                np.mean((x==y)[:,expected]),np.mean(x[outer]!=y[0][outer]),
                np.mean((a&outer)),np.mean(x!=draws[0])*starts/max(1,starts-1)])
    print('subjects',len(class_ids),'seeds each',starts)
    print(dict(zip(['occupancyIoU','boundaryF1','interiorAccuracy','strayPaper','falseObject','seedChange'],np.mean(report,0).round(6).tolist())),flush=True)
if __name__=='__main__':
    if len(sys.argv)>1:
        for arg in sys.argv[1:]:
            table[:]=np.fromfile(arg,np.uint8).reshape(table.shape)
            print(arg,flush=True)
            metrics()
    else:metrics()
