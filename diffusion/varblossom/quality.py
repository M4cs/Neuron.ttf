"""Stricter natural-surface, centeredness and narrow petal acceptance checks."""
from identify import *
def gate(r):
    c=r['category'];puff=c=='dandelion' and r['key']=='puff'
    if r['radius']<22 or r['radius']>65:return
    if r['texture']> (43 if puff else 35) or r['innerSharp']> (21 if puff else 16):return
    if r['peak']<(.43 if c in ('sunflowers','daisy') else .51):return
    if r['green']>.055 or r['peaks']>1:return
    if r['clip']>.22 or r['tail']>.015 or r['core']<.93:return
    if r['solid']<(.65 if c in ['daisy','sunflowers'] else .81 if c=='tulips' else .76):return
    if c=='sunflowers' and (r['pollen']<.54 or r['gap']<.12 or r['disk']>.56):return
    if c=='roses' and (r['peak']<.57 or r['gap']>.165 or r['innerSharp']>10):return
    if c=='tulips' and (r['innerSharp']>9 or r['petal']<.58 or r['peak']<.56 or r['mid']<.90):return
    if r['boundary']<.30 or r['radial']>.225:return
    if c=='sunflowers' and (r['purity']<.42 or r['mid']<.92 or r['petal']<.585):return
    if c=='daisy' and (r['gap']<.2 or r['disk']<.34):return
    if c=='dandelion' and (r['mid']<.945 or r['petal']<.37):return
    if c=='roses' and (r['vivid']<.52 or r['petal']<.78):return
    if c=='tulips' and (r['petal']<.70 or r['peak']<.63):return
    score=r['score']*min(1, (r['radius']/39)**1.4)*min(1,r['peak']/.69)*min(1,r['boundary']/.35)
    score*=math.exp(-max(r['texture']-17,0)**2*.002)
    if c=='dandelion':score*=.88+.12*r['solid']
    return score
def export(target='final'):
    p=dst/'clean'; rows=list(map(json.loads,(p/'ranked.jsonl').read_bytes().splitlines()))
    alpha=np.load(p/'alpha.npy',mmap_mode='r')
    tags={r['index']:r for r in read(p/'screen.json')}
    take=[];full=[];credits=[]
    for c in CATS:
        valid=[]
        for r in rows:
            if r['category']!=c:continue
            tag=tags[r['index']]
            if tag['problem']:continue
            r.update(tag)
            score=gate(r)
            if score and score>=(.405 if c=='dandelion' else .23) and abs(r['cx']-95.5)<53:valid.append(dict(r,score=score))
        pool=sorted(valid,key=lambda r:-r['score'])
        print(c,len(pool),collections.Counter(r['key']for r in pool),[(k,round(pool[k]['score'],3)) for k in [0,10,20,30,40,50,60,80] if k<len(pool)])
        for i,r in enumerate(pool):
            a=alpha[r['maskIndex']]
            full.append(a)
            r.update(rank=i+1,maskIndex=len(take),alphaSHA=digest(a))
            credits.append(r['credit'])
            take.append(r)
    folder=dst/target;folder.mkdir(exist_ok=True)
    np.save(folder/'alpha.npy',np.stack(full))
    (folder/'ranked.jsonl').write_bytes(''.join(json.dumps(r)+'\n'for r in take).encode())
    (folder/'credits.txt').write_bytes(('\n'.join(credits)+'\n').encode())
if __name__=='__main__':export()
