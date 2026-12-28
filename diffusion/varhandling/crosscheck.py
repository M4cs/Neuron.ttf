"""Offline robustness check against a separately authored 48x48 object bank."""
from audit import h,stats,ROOT,sha,digest
from scipy.ndimage import distance_transform_edt
import numpy as np,json,argparse
import varsnacks
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--pilot',action='store_true')
    args=ap.parse_args()
    rr,p=varsnacks.load('train',pilot=args.pilot)
    obj=p!=16
    assert obj.shape[1:]==(48,48)
    dist=np.array([distance_transform_edt(~v) for v in obj])
    row,body=h.load('all');grouped={}
    for r,(_,front) in zip(row,body):
        if r['action']!='eating':continue
        px,py=np.subtract(r['prop'],24)
        grip=front[py:py+48,px:px+48]!=16
        y,x=np.ogrid[:48,:48]
        hit=[]
        for u,v in r['contacts']:
            near=(x-u+px)**2+(y-v+py)**2<=10**2
            hit.append((obj&(grip&near)).sum((1,2)))
        u,v=r['anchors']['mouth'];lip=dist[:,v-py,u-px]
        cover=(obj&grip).sum((1,2))/obj.sum((1,2))
        for i,food in enumerate(rr):
            item=dict(lipGap=float(lip[i]),bothHands=int(min(hit[0][i],hit[1][i])>0),minContact=int(min(hit[0][i],hit[1][i])),
                      occludedFraction=float(cover[i]))
            for key in ('all',r['split'],food['noun'],r['design']+' actor'):grouped.setdefault(key,[]).append(item)
    out={k:{q:stats([item[q] for item in row]) for q in row[0]} for k,row in grouped.items()}
    file=ROOT/('berries.json' if args.pilot else 'snacks.json')
    file.write_bytes((json.dumps(dict(objects=sha(p.tobytes()),rows=digest(rr),pilot=args.pilot,results=out),sort_keys=True,indent=2)+'\n').encode())
    print('objects',len(p),out['all'],out['test'])
if __name__=='__main__':main()

