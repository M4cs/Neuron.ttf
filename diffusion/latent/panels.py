"""Paired font-only screenshots on the same prompt, global draw and seed."""
from check import HOME,capture
from infer import Sampler
import sys
MODELS=[('low','b4k2048'),('mid','b2k512'),('pixel','b1k32')]
PAIRS=[(0,5218),(3,6435),(5,3705),(9,1278),(10,9872)]
def panels():
    models=[Sampler(HOME/bank,HOME/'audit/coherent'/name,False,False) for name,bank in MODELS]
    lo=Sampler(HOME/'b4k2048',HOME/'audit/coherent'/'low',True,False)
    out=[]
    for i,seed in PAIRS:
        for j,m in enumerate([lo,*models]):
            text=m.meta['prompts'][i]
            line=m.text(text,seed)
            label=[text+' / prior 24×16','diffusion 24×16','diffusion 48×32','pixel diffusion 96×64'][j]
            out.append((label,m.font,line,8))
    capture(HOME/'audit/coherent/pairs',out,4,4,True)
    for k,m in enumerate(models[:2]):
        out=[]
        for seed in range(10):
            prompt=m.meta['prompts'][3]
            out.append((prompt+' / '+str(seed),m.font,m.text(prompt,seed),8))
        capture(HOME/('audit/coherent/ten-'+MODELS[k][0]),out,5,3,True)
if __name__=='__main__':panels()
