"""Capacity probes only. Artificial alpha masks and repeated field identities.

No original Harbor classes in this registry. Scene maps come from copies
of old material. Never use this fixture to claim training quality.
"""
from wide_compact import LAB,START,w,stabilize,compile_compact
import argparse, re, shutil
import numpy as np

def fixture(d,n,s,M,reserve,flat,dense):
    w.check(1<=M<=64 and 1<=n<=256 and 1<=s<=32 and n*s<=2800,'Outside study range')
    src=w.LAB/'all-canonical-fit'
    p=w.read(src/'prior.json')
    plan=w.read(src/'wide-plan.json')
    parent=p['ring']
    w.check(w.sha(src/'clusters.u16')==plan['spatial'],'Changed source')
    d.mkdir(parents=True,exist_ok=False)
    (d/'STRESS-ONLY.txt').write_text('Repeated placeholders for compositing checks only.\n')
    for f in [*w.COMPONENTS,'codec.json']:
        if f!='world.u16':shutil.copyfile(src/f,d/f)
    x=np.memmap(src/'clusters.u16',dtype='<u2',mode='r').reshape(-1,4,64,96)
    # Include both edge columns, all directions, isolated gaps and contiguous regions.
    y,z=np.indices((64,96))
    clear=((z-48)**2+(y-32)**2>26**2)|((y*3+z)%23==0)
    world=x[:M,0].copy()
    w.check(np.max(world)<p['R'] and len({w.sha(g) for g in world})==M,'Invalid world inputs')
    world.tofile(d/'world.u16')
    tags=(['fox','apple','bicycle','frog']+['probe'+chr(97+i//26)+chr(97+i%26) for i in range(n)])[:n]
    b=dict(parent)
    b.update(w.terms.lexicon(tags,b['atmospheres']))
    b.update(pack=4,M=M,latents=n*s*2,even=[],bridge=[],wings=[],byScene=[],
             background=[[(q%2*32+j)%M for j in range(32)] for q in range(1+len(b['atmospheres']))])
    if flat:b['compactFlat']=True
    p.update(prompts=[w.article(k) for k in tags],root=[],ring=b,globalCounts=[1]*(4*n*s))
    with (d/'clusters.u16').open('xb') as f:
        for i in range(n):
            base=[i*s+t%s for t in range(32)]
            p['root'].append(base)
            views=[[i*s+q%s]*32 for q in range(len(b['atmospheres']))]
            if dense:
                w.check(s>=2,'Need at least two slots for dense probes')
                views=[[i*s+int(k<=q) for k in range(32)] for q in range(len(b['atmospheres']))]
            b['byScene'].append([base]+views)
            for j in range(s):
                pos=i*s+j
                old=START+pos%(len(x)-START)
                piece=x[old].copy()
                piece[:,clear]=p['R']
                piece.tofile(f)
                def reposition(rows):return (np.array(rows)+2*(pos-old)).tolist()
                b['even'].append(reposition(parent['even'][old]))
                for k in ('wings','bridge'):
                    b[k].extend(reposition(parent[k][2*old:2*old+2]))
    agreement=stabilize(b,31,start=reserve)
    w.check(len(agreement['modified'])==n*s-reserve,'Unexpected mode distribution')
    w.write(d/'prior.json',p)
    w.write(d/'wide-plan.json',dict(classes=tags,total=n*s,pack=4,M=M,parentStyles=0,
        provenance=dict(kind='fixture only'),sourcePlan=w.sha(src/'wide-plan.json'),
        prior=w.sha(d/'prior.json'),spatial=w.sha(d/'clusters.u16'),world=w.sha(d/'world.u16'),
        additions=[dict(name=k,start=s*i,slots=s) for i,k in enumerate(tags)],reserve=reserve))
    compile_compact(d)

def test(d,depth):
    m=w.Iris(d)
    n=len(m.prior['prompts'])
    M=m.b['M']
    worlds=range(M) if depth=='all' else sorted({0,min(M-1,1),M//2,M-1})
    rows=[]
    for i in sorted({0,n-1}):
        for j in worlds:
            prompt=m.prior['prompts'][i]
            if j>=32:prompt=m.b['atmospheres'][0]+' '+prompt
            seed=(j%2)*64+(j%32)
            line=m.text(prompt,seed)
            prefix,noise=line.split('|')
            k=m.meta['prefix']-1
            # The last global noise character selects a known quantile. No
            # subject, spatial information, or color data are put on tape.
            line=prefix+'|'+noise[:k]+m.alphabet[j%32]+noise[k+1:]
            stages=[0,8,16] if j==0 or j==M-1 else [16]
            tokens,ink=m.test(line,stages)
            w.check(m.choices['label']==i and m.choices['background']==j,'Incorrect scene sampling')
            rows.append(dict(label=i,scene=j,seed=seed,stages=stages,pixels=w.sha(ink),
                             tokens=w.sha(tokens),choices=m.choices,tape=w.sha(line.encode('ascii'))))
    result=dict(font=w.sha(d/'Latent.ttf'),scenes=M,probes=len(rows),frames=sum(len(r['stages'])for r in rows),
                medianMs=round(float(np.median(m.font.times)),3),cases=rows)
    w.write(d/('verified-world-'+depth+'.json'),result)
    print('Matched',result['frames'],'native trace and final frames,',result['medianMs'],'ms',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('name')
    p.add_argument('--subjects',type=int,default=4)
    p.add_argument('--slots',type=int,default=2)
    p.add_argument('--reserve',type=int,default=0,help='Keep four active rows in this many slots.')
    p.add_argument('--worlds',type=int,default=64)
    p.add_argument('--flat',action='store_true')
    p.add_argument('--dense',action='store_true')
    p.add_argument('--depth',choices=['all','sample'],default='sample')
    p.add_argument('--verify-only',action='store_true')
    a=p.parse_args()
    w.check(re.fullmatch('[a-z0-9-]+',a.name),'Invalid study key')
    d=LAB/a.name
    with w.threadpool_limits(limits=1):
        if not a.verify_only:fixture(d,a.subjects,a.slots,a.worlds,a.reserve,a.flat,a.dense)
        test(d,a.depth)
