"""Generate a self-contained proof of real text rendered without page scripts."""
import sys,hashlib
from dataset import *
sys.path.insert(0,str(ROOT.parent/'latent'))
from check import capture
from infer import Sampler

def main():
    base=ROOT.parent/'latent/design'
    samples=rows(ROOT/'shaped.jsonl')
    fonts={name:Sampler(base/name/'b2k2048',base/name/'pose',trace=False) for name in ('fit','transfer')}
    panels=[]
    for idx in (2,3,4):
        for seed in (0,1,5,11):
            for offset,(name,s) in enumerate(fonts.items()):
                i=(offset*12+idx)*32+seed
                rec=samples[i]
                text=s.text(rec['prompt'],seed)
                assert rec['font']==name and hashlib.sha256(text.encode()).hexdigest()==rec['text_sha256']
                assert hashlib.sha256(s.font.shape(text,8).tobytes()).hexdigest()==rec['visible_sha256']
                label='Baseline' if name=='fit' else 'Transfer'
                label+=' / '+str(seed)+' / '+rec['attributes']['color']
                panels.append((label,s.font,text,8))
    capture(ROOT/'comparison',panels,4,3,True)
if __name__=='__main__': main()
