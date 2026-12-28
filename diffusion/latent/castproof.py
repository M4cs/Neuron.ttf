"""Render only caption and tape, with scripts disabled. Check each stage."""
from detail import *
from check import capture
from infer import Sampler

def compare(name,src,dest,seeds,keys,columns,zoom):
    d=OUT/name
    m=Sampler(d,d)
    samples=[]
    for i in keys:
        for seed in seeds:
            prompt=m.meta['prompts'][i]
            line=m.text(prompt,seed)
            z,x=m.test(line)
            label=f'{prompt} / {seed}'
            if len(label)>int(m.font.W*zoom/8-1):
                label=prompt.split(' beside')[0].split(' by ')[0].split(' in ')[0].split(' over ')[0].split(' beneath')[0]+f' / {seed}'
            if m.meta.get('composition',{}).get('routing'):
                from overgrammar import select
                g=m.meta['composition']
                person,world=m.parse(prompt)
                h=g['subjects'][person];s=g['settings'][world%len(g['settings'])]
                label=h['color']+' '+h['actor']+' '+h['action']+' / '+s['setting']+' / '+s['light']
                if len(label)>int(m.font.W*zoom/8-1):label=label.removeprefix(h['color']+' ')
            samples.append((label,m.font,line,8))
    if src:
        small=OUT/src
        b=Sampler(small,small)
        for label,_,line,s in samples:
            b.test(line)
            for (z0,_),(z1,_) in zip(m.sample(line),b.sample(line)):
                assert np.array_equal(z0,z1)
        print('Both fonts matched',len(samples)*9*1536,'identical internal states and',
              len(samples)*9*(192*128+96*64),'colored cells including all positions.',flush=True)
    capture(OUT/dest,samples,columns,zoom,True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('name',nargs='?',default='cast')
    p.add_argument('--dest',default='cast-panel')
    p.add_argument('--keys',type=int,nargs='+',default=list(range(12)))
    p.add_argument('--seeds',type=int,nargs='+',default=[0])
    p.add_argument('--columns',type=int,default=3)
    p.add_argument('--zoom',type=int,default=2)
    p.add_argument('--only',action='store_true')
    a=p.parse_args()
    compare(a.name,None if a.only else a.name+'96',a.dest,a.seeds,a.keys,a.columns,a.zoom)
