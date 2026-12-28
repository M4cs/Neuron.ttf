"""Stratify the complementary TRAIN segmenters. No image IDs participate in scoring."""
from blend import *
from freeze import artifacts
import sys

def rank(r,source,trace):
    c=r['category']
    if r['problem'] or r['reject']:return
    if r.get('edgePrint',trace.get(r['alphaSHA'],1))>.185:return
    if c=='roses' and (r['clip']>.23 or r['disk']>.36 or r['radial']>.22):return
    if c=='sunflowers' and (abs(r['cy']-63.5)>28 or r.get('nearby',0.)>.22):return
    if c=='roses' and (r['edgePrint'] if 'edgePrint'in r else trace[r['alphaSHA']])>.145 and r['redBorder']>.32:return
    if c=='sunflowers' and (r['streak']>3.04 or r['radius']<24 or r['radial']>.216):return
    if c=='daisy' and (r['radial']>.224 or r['peak']<.48):return
    if c=='dandelion' and (r['radius']<25 or r['redBorder']>.40 or (r['key']=='puff' and r['clip']>.195)):return
    if r['text']>=5:return
    if r['radius']<20.5 or r['clip']>.265 or abs(r['cx']-95.5)>58 or abs(r['cy']-63.5)>42:return
    if r['peak']<.39 or r['radial']>.25:return
    if r['green']>.048 or r['tail']>.011:return
    if c=='sunflowers' and (r['pollen']<.60 or r['peak']<.43):return
    if c=='daisy' and r['disk']<.31:return
    if c=='dandelion' and (r['solid']<.7 or r['radial']>.19):return
    if c=='tulips' and (r['solid']<.81 or r['radial']>.215):return
    if source=='polar':
        if r['discQuality']<.825:return
        if c=='sunflowers' and (r['peak']<.51 or r['nearby']>.25 or r['contact']>.045):return
        if c=='daisy' and (r['nearby']>.195 or r['contact']>.04):return
        if c=='roses' and (r['radial']>.17 or r['peak']<.65 or r['contact']>.068):return
        if c=='tulips' and (r['peak']<.70 or r['solid']<.833 or r['nearby']>.178):return
    if source=='peak':
        if c=='tulips' and (r['nearby']>.166 or r['contact']>.065):return
        if c=='sunflowers' and (r['nearby']>.20 or r['peak']<.60):return
        if c=='dandelion' and (r['nearby']>.16 or r['redBorder']>.29 or r['radial']>.157):return
    score=r['score']
    if source=='dominant':
        score=score**.69
    else:
        if r['contact']>.108:return
        if r['nearby']>.46:return
        if c=='tulips' and (r['rich']<.73 or r['peak']<.56):return
        if c=='roses' and r['rich']<.7:return
        score*=min(1,r['solid']/.84)
        if c=='dandelion' and r['key']=='puff':score*=.96
        if c in ('roses','tulips'):score*=.76+.24*r['rich']
    score*=math.exp(-max(0,r['radial']-(.18 if c=='tulips' else .145))*1.7)
    if score<{'sunflowers':.38,'daisy':.315,'dandelion':.56,'roses':.25,'tulips':.345}[c]:return
    return score
def save(target):
    trace=read(dst/'full'/'trace.json')
    items={}
    for source,p in [('dominant',dst),('peak',dst/'full'),('polar',dst/'ring')]:
        rows,alpha=load(p)
        for r in rows:
            s=rank(r,source,trace)
            if not s:continue
            i=r['index']
            old=items.get(i)
            if old and old[0]['score']>=s:continue
            q=dict(r,source=source,edgePrint=r.get('edgePrint',trace.get(r['alphaSHA'])),stageScore=r['score'],score=s)
            items[i]=(q,alpha[r['maskIndex']])
    data=[];ordered=[]
    for c in CATS:
        pool=sorted([r for r in items.values() if r[0]['category']==c],key=lambda r:-r[0]['score'])
        for j,(r,a)in enumerate(pool):
            if digest(a)!=r['alphaSHA']:raise ValueError('mask')
            r.update(rank=j+1,maskIndex=len(ordered),tier='core' if r['score']>=.45 else 'extra')
            ordered.append(r);data.append(a)
        print(c,len(pool),collections.Counter(r['source']for r,_ in pool),collections.Counter(r['tier']for r,_ in pool))
    target.mkdir(exist_ok=True)
    if (target/'LOCK.json').exists():raise ValueError('Refusing to modify frozen cohort')
    np.save(target/'alpha.npy',np.stack(data))
    (target/'ranked.jsonl').write_bytes(''.join(json.dumps(r)+'\n'for r in ordered).encode())
    (target/'credits.txt').write_bytes(''.join(r['credit']+'\n'for r in ordered).encode())
    (target/'LICENSE.txt').write_bytes((dst/'LICENSE.txt').read_bytes())
    summary=verify(target)
    summary['tier']=collections.Counter(r['tier'] for r in ordered)
    write(target/'summary.json',summary)
    print(summary)
if __name__=='__main__':
    p=dst/'v2'
    if '--freeze' in sys.argv:
        assert verify(p)['sha256']==read(p/'summary.json')['sha256']
        write(p/'LOCK.json',verify(p))
    else:save(p)
