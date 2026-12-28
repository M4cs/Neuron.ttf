"""Validate every surface spelling, every combination, and sampled trajectories.

A selector-only build stops after exactly the same initial GSUB lookups.
Its selected IDs are observable without the remaining noise digits.
Final glyph IDs, outlines, ink and positions are checked on the complete
font and full native tape. These are implementation tests, not human
recognition rates or separate judgments of aesthetic quality.
"""
from pathlib import Path
import argparse, itertools,time,json,hashlib
import uharfbuzz as hb
import numpy as np
from infer import Sampler,HOME,get
from grammar import Parse,ACTIONS
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def unambiguous(grammar):
    # A collision has two equal heads or one head is an exact prefix
    # of the other. Test the possible remainders once rather than keeping
    # millions of entire generated captions in memory.
    heads=[a+f[2:] for s in grammar['subjects'] for f in s['forms']
           for a in grammar.get('articles',['a ','the ',''])]
    tails=['']+[f for s in grammar['settings'] for f in s['forms']]
    h,t=set(heads),set(tails)
    assert len(h)==len(heads) and len(t)==len(tails)
    for name in heads:
        for idx,c in enumerate(name):
            if c==' ' and name[:idx] in h:
                rest=name[idx+1:]
                for tail in tails:
                    other=rest+' '+tail if tail else rest
                    assert other not in t,(name,tail)
    return len(h)*len(t)
def forms(d,m):
    grammar=m.meta['composition']
    spec=get(d/'Selector.json')
    font=hb.Font(hb.Face((d/'Selector.ttf').read_bytes()))
    count=0;sig=hashlib.sha256()
    promised=unambiguous(grammar)
    missing=set(m.meta['prompts'])|set(m.meta['aliases'])
    for i,s in enumerate(grammar['subjects']):
        act=grammar.get('actions',ACTIONS).index(s['action'])
        for phrase in s['forms']:
            for article in grammar.get('articles',['a ','the ','']):
                for j,place in enumerate([*grammar['settings'],None]):
                    for suffix in ([''] if place is None else place['forms']):
                        text=article+phrase[2:]+(' '+suffix if suffix else '')
                        missing.discard(text)
                        world=grammar['defaults'][phrase] if not suffix else j
                        r=(count*13+17)%32
                        b=hb.Buffer();b.add_str(text+'|'+m.alphabet[r]);b.guess_segment_properties()
                        hb.shape(font,b)
                        ids=[q.codepoint-spec['first'] for q in b.glyph_infos]
                        combined=act*len(grammar['settings'])+world
                        if grammar.get('routing'):
                            from overgrammar import select
                            x,y=select(grammar,i,combined,r)
                            expected=[x,spec['a']+y]
                        else:
                            expected=[i*16+r%16,spec['a']+4*combined+int(r%16>=10)+2*(r//16)]
                        assert ids==expected,(text,r,ids,expected)
                        sig.update((text+' '+str(ids)+'\n').encode())
                        assert m.parse(text)==(i,combined)
                        count+=1
    assert not missing and count==promised
    print(count,'spellings exact, native selector',sig.hexdigest(),flush=True)
    return dict(spellings=count,formsHash=sig.hexdigest(),font=sha(d/'Selector.ttf'))
def check(d,bank,a):
    m=Sampler(bank,d,False,source=getattr(a,'source',None))
    meta=m.meta['composition']
    stats=dict(ttf=sha(m.font.path),trace=sha(d/'LatentTrace.ttf'),shaper=hb.version_string())
    if not a.skip_selector:stats['selector']=forms(d,m)
    runs=cells=states=0
    def test(line,all):
        nonlocal runs,cells,states
        m.test(line,steps=None if all else [8])
        n=9 if all else 1
        runs+=1;states+=m.n*n;cells+=m.font.W*m.font.H*n
    if not a.skip_frames:
        for i,s in enumerate(meta['subjects']):
            for j,e in enumerate(meta['settings']):
                seed=(17*i+11*j)%32
                test(m.text(s['phrase']+' '+e['phrase'],seed),a.stages)
        print(runs,'canonical combined phrases exact',flush=True)
        for prompt in m.meta['prompts']:
            for n in range(32):test(m.text(prompt,n),True)
        print(runs,'cases including all 32 featured roots',states,'states',cells,'visible cells exact',flush=True)
        stats.update(runs=runs,fullCombinations=a.stages,featuredTrajectories=len(m.meta['prompts'])*32,states=states,cells=cells,medianShapeMs=float(np.median(m.font.times)),p95ShapeMs=float(np.percentile(m.font.times,95)))
    if not a.skip_selector and not a.skip_frames:
        if a.preserve:
            sealed=get(d/'validation.json')
            for k in ('ttf','trace','selector','runs','states','cells'):assert sealed[k]==stats[k],k
            return
        (d/'validation.json').write_bytes((json.dumps(stats,indent=2)+'\n').encode())
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    p.add_argument('--source',type=Path,help='use the frozen sampler in this directory, test a new projection in folder')
    p.add_argument('--preserve',action='store_true')
    p.add_argument('--stages',action='store_true')
    p.add_argument('--skip-selector',action='store_true')
    p.add_argument('--skip-frames',action='store_true')
    a=p.parse_args();d=HOME/a.folder
    if a.source:a.source=HOME/a.source
    check(d,d if a.source or (d/'codec.json').exists() else d.parent/get(d/'prior.json')['bank'],a)
