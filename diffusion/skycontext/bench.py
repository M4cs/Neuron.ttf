"""Interleave stock HarfBuzz runs. Times exclude font loading, tape construction, rasterization and validation."""
from core import *
from skycheck import Cascade
from compile import KINDS,output
from webfont import indices
import time,uharfbuzz as hb
def run():
    preflight();style_preflight()
    source=Cascade(STYLE,trace=False)
    models=indices()
    fonts={k:hb.Font(hb.Face(p.read_bytes())) for k,p in models.items()}
    for key,path in models.items():
        if key!='SkyV':verify(path,read(ROOT/(key+'-native.json'))['files']['Sky.ttf'])
        fonts[key].set_variations({'PLAY':16})
    def shape(font,line):
        buf=hb.Buffer()
        buf.add_str(line)
        buf.guess_segment_properties()
        t=time.perf_counter_ns()
        hb.shape(font,buf)
        ms=(time.perf_counter_ns()-t)*1.e-6
        assert len(buf.glyph_infos)==4609
        return ms
    keys=list(fonts)
    rng=np.random.default_rng(721008)
    rows=[source.text(int(i),int(i%8)) for i in rng.permutation(96)]
    for line in rows[:6]:
        for k in keys:shape(fonts[k],line)
    times={k:[] for k in keys}
    for offset in range(3):
        for j,line in enumerate(rows):
            for k in range(3):
                key=keys[(k+j+offset)%3]
                times[key].append(shape(fonts[key],line))
    summary={k:dict(median=float(np.median(v)),mean=float(np.mean(v)),p95=float(np.percentile(v,95)),
               rows=len(v),fasterThanBaseline=int(np.sum(np.array(v)<np.array(times['SkyV'])))) for k,v in times.items()}
    print(summary,flush=True)
    save(ROOT/'bench.json',dict(shaper=hb.version_string(),times=summary,unit='milliseconds',rounds=3,prompts=96))
if __name__=='__main__':run()
