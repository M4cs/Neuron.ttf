"""Read-only native seed audit. From the photo environment, run
python -B -X utf8 wide_spread.py --scenes scenes16 --surface surface4
No files are created. All image statistics refer to unmodified final TTF output.
"""
from collections import Counter
from itertools import combinations
from pathlib import Path
import argparse, json, os, re
import numpy as np
from threadpoolctl import threadpool_limits
from numerical import Iris, meaning, read, sha

LAB=Path(os.environ.get('NEURON_STORE','E:/Glyphs/Neuron-Research'))/'broad/native-test'
# Each quartet visits backgrounds 0,1,2,3 for the same foreground bit.
FOUR=[[64,8,9,65],[1,73,72,0]]
REPEAT=[0,32,256,288,640,672,896,928]
# The first eight cover 2 foreground centers x 4 backdrops. The next
# eight complete the 8-slot bank. All 32 complete the 16-slot bank.
FIRST_EIGHT=[0,9,74,67,92,85,22,31]
UNIVERSAL=[s^offset for offset in (0,8,16,24) for s in FIRST_EIGHT]
LUMA=np.array([.299,.587,.114],'f')


def open_build(name):
    assert re.fullmatch('[A-Za-z0-9_-]+',name)
    root=LAB/name
    p=read(root/'wide-plan.json')
    built=read(root/'wide-built.json')
    assert sha((root/'Latent.ttf').read_bytes())==built['font']
    assert sha((root/'prior.json').read_bytes())==p['prior']
    assert sha((root/'clusters.u16').read_bytes())==p['spatial']
    m=Iris(root,trace=False)
    b=m.b
    assert b['V']==2 and b['S']==6 and m.meta['prefix']==8
    # Effective selector at offset 0, center at offset 3 and optional
    # environment at offset 7. Prove all other ring states follow the center.
    assert all(v[1]==[2*i+t//16 for t in range(32)] for i,v in enumerate(b['even']))
    assert all(row==[[i]*32,[i]*32] for i,row in enumerate(b['wings']))
    assert all(row[i%2]==[i]*32 for i,row in enumerate(b['bridge']))
    holes=(m.r>=m.prior['R']).any((1,2)).reshape(-1,4)[:,[0,3]]
    def controls(seed):
        tape=m.text(m.prior['prompts'][0],seed).split('|')[1][:8]
        digits=[m.alphabet.index(t) for t in tape]
        return digits[0],digits[3]//16,digits[7]
    draws=[controls(k)for k in UNIVERSAL]
    coverage=Counter()
    hist=Counter();linked=[];stock=Counter();fallbacks=0
    for i,entry in enumerate(p['additions']):
        routes=b['byScene'][i];name0=p['classes'][i]
        assert entry['name']==name0
        assert routes[0]==[entry['start']+j%entry['slots'] for j in range(32)]
        for j,cue in enumerate(['']+b['atmospheres']):
            active=cue in entry['cues']
            styles=set(routes[j]);surfaces=set(b['background'][j])
            wet=holes[list(styles)].astype(int)
            use=wet.any()
            assert use==(cue in p.get('worldCues',{}).get(name0,[]))
            n=int((1+wet*(len(surfaces)-1)).sum())
            if not cue:stock[n]+=1
            codes=[(routes[j][u],v,b['background'][j][w] if use else None)for u,v,w in draws]
            needed=next((k for k in [8,16,32] if len(set(codes[:k]))==n),None)
            coverage[needed or 'uncovered']+=1
            if use:assert needed==8
            if not cue and n in (16,32):assert needed==n
            if active:hist[n]+=1
            if use:
                assert wet.all() and len(styles)==1 and len(surfaces)==4
                assert b['background'][j]==[min(surfaces)+t%4 for t in range(32)]
                linked.append((name0,cue))
        fallbacks+=len(entry.get('fallbacks',{}))
    info=dict(name=name,font=built['font'],plainCounts=dict(stock),listedCues=dict(hist),
        listedFallbacks=fallbacks,linkedRows=len(linked),linkedNouns=sorted({t for t,_ in linked}),
        tableRowsCoveredAtOrBefore=dict(coverage))
    return m,info


def metrics(images,pairs=None,masks=None):
    """Average of per-pair RMSE. Centering removes the mean luminance offset."""
    arr=np.asarray(images,dtype='f')
    g=arr@LUMA
    raw=g.reshape(len(g),8,16,12,16).mean((2,4))
    tone=raw-raw.mean((1,2),keepdims=True)
    edges=np.concatenate([np.diff(tone,axis=i).reshape(len(g),-1) for i in (1,2)],axis=1)
    def rms(x):return float(np.sqrt(np.mean(x*x)))
    values=[]
    for a,b in (pairs if pairs is not None else combinations(range(len(g)),2)):
        diff=arr[a]-arr[b]
        stats=dict(rgb=rms(diff),luma=rms(g[a]-g[b]),coarse=rms(tone[a]-tone[b]),
                   edge=rms(edges[a]-edges[b]),pctChanged=100*np.any(diff!=0,-1).mean(),
                   pctLumaGt16=100*(abs(g[a]-g[b])>16).mean())
        if masks is not None:
            assert np.array_equal(masks[a],masks[b])
            region=masks[a]
            stats.update(body=rms(diff[region]),outside=rms(diff[~region]),
                         pctBodyChanged=100*np.any(diff[region]!=0,-1).mean())
        values.append(stats)
    summary={k:round(float(np.mean([r[k] for r in values])),4)for k in values[0]}
    summary.update(pairs=len(values),minCoarse=round(min(r['coarse']for r in values),4),
                   maxCoarse=round(max(r['coarse']for r in values),4),uniqueRasters=len({sha(x.tobytes())for x in arr}))
    return summary


def measure(m,prompt,surface):
    i,j=meaning(m.b,prompt)
    lookup=m.b['byScene'][i][j]
    worlds=m.b['background'][j]
    if surface:assert len(set(lookup))==1 and len(set(worlds))==4
    actual={};base=m.text(prompt,0)
    split=base.index('|')+1
    cut=split+8
    def seed_line(n):return m.text(prompt,n)
    def render(line):
        if line in actual:return actual[line]
        _,expected=list(m.sample(line))[-1]
        im=m.font.shape(line,m.steps)
        assert np.array_equal(im,expected)
        c=m.choices
        assert c['label']==i and len(set(c['states']))==1
        style,bit=c['style'],c['states'][2]%2
        fg=m.r[4*style+bit*3]<m.prior['R']
        assert bool((~fg).any())==surface
        record=(m.palette[im],(style-min(lookup),bit,c['background']-min(worlds) if surface else None),
                fg.repeat(2,0).repeat(2,1))
        actual[line]=record
        return record
    def coordinates(seed):
        line=seed_line(seed)
        pick,_,_,center,_,_,_,world=[m.alphabet.index(c) for c in line[split:cut]]
        assert pick==seed%32
        return lookup[pick]-min(lookup),center//16,worlds[world]-min(worlds) if surface else None
    counts={n:len({coordinates(k) for k in range(n)}) for n in (8,16,32,64,128)}
    seq=sum(FOUR,[]) if surface else list(range(32))
    plain=[];controlled=[];masks=[];keys=[]
    for k in seq:
        line=seed_line(k)
        pic,state,fg=render(line)
        assert state==coordinates(k)
        keys.append(state)
        plain.append(pic)
        # For this ablation retain the entire 12,288-symbol local tape
        # and intervene only on global selectors that affect the query.
        control=list(base)
        for pos in ([3,7] if surface else [0,3]):control[split+pos]=line[split+pos]
        fixed,key,mask=render(''.join(control))
        assert key==state and np.array_equal(mask,fg)
        controlled.append(fixed);masks.append(mask)
    assert len(set(keys))==counts[128]
    if surface:assert [q[1:] for q in keys]==[(c,z)for c in range(2) for z in range(4)]
    local=[];localMasks=[]
    for k in REPEAT:
        pic,state,fg=render(seed_line(k))
        assert state==coordinates(0)
        local.append(pic);localMasks.append(fg)
    info=dict(prompt=prompt,cue=m.b['atmospheres'][j-1] if j else None,firstN=counts,
              coverage=seq,nativeRenders=len(actual),natural=metrics(plain),
              fixedLocal=metrics(controlled),fixedGlobals=metrics(local,masks=localMasks if surface else None))
    if surface:
        bg=list(combinations(range(4),2))+list(combinations(range(4,8),2))
        info['backgroundOnly']=metrics(controlled,bg,masks)
        info['centerOnly']=metrics(controlled,[(k,k+4)for k in range(4)])
    return info


def audit(args):
    print(json.dumps(dict(repeatSeeds=REPEAT,universalOrder=UNIVERSAL,reference='Each rendered frame matched the native TTF. Fixed-local comparisons change only selectors. Coarse is centered 12x8 luma. Table coverage is analytical.')))
    for surface,key,cases in [(False,args.scenes,['a castle','a castle in snow']),
                              (True,args.surface,['a fox sitting in the city','a pelican flying over the beach'])]:
        m,info=open_build(key)
        print(json.dumps(info),flush=True)
        for phrase in cases:print(json.dumps(measure(m,phrase,surface)),flush=True)
        del m


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--scenes',default='scenes16')
    p.add_argument('--surface',default='surface4')
    with threadpool_limits(limits=1):audit(p.parse_args())
