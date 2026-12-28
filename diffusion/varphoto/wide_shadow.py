"""Compact scene conditioning with two contact-shadow strengths.

The compiler reads world.u16 in C order as [3,M,64,96] little-endian u16,
all values in [0,R). The foreground fields still have four rows per style.
Values R, R+1 and R+2 request normal, soft and deep scene priors respectively.
Use ring.pack=4 and a tied graph. Code runs offline for compilation and QA only.
"""
import json, subprocess, time
from pathlib import Path
import numpy as np
from numerical import Iris, meaning
import wide_native as w

class ShadowIris(Iris):
    """Independent reference using explicit array indexing for lighting."""
    def __init__(self,key,trace=True):
        super().__init__(key,trace)
        b=self.b
        w.check(1<=b['M']<=64 and b['S']==6 and b['V']==2,'Unexpected scene graph')
        self.planes=self.world.reshape(3,b['M'],self.h,self.w)
        w.check(self.planes.max()<self.prior['R'] and self.r.max()<=self.prior['R']+2,'Invalid lighting index')
        for k,(wings,edges) in enumerate(zip(b['wings'],b['bridge'],strict=True)):
            w.check(all(v==k for row in [*wings,edges[k%2]] for v in row),'Shadow model requires fully tied states')

    def inspect(self,phrase,draw):
        # Re-evaluate the original six stochastic branches. No decoded
        # samples, scene masks, or dimensions come from the typed prompt.
        b=self.b
        label,cue=meaning(b,phrase)
        style=b['byScene'][label][cue][draw[0]]
        states=[0]*6
        states[2]=b['even'][style][1][draw[3]]
        for j,i in enumerate((0,4)):
            states[i]=b['wings'][states[2]][j][draw[i+1]]
        for i in (1,3,5):
            states[i]=b['bridge'][states[i-1]][states[(i+1)%6]%2][draw[i+1]]
        scene=b['background'][cue][draw[7]]
        pairs=[k*2+states[(i+1)%6]%2 for i,k in enumerate(states)]
        fg=np.choose(self.directions,self.r[pairs])
        layer=fg.astype(np.int32)-self.prior['R']
        rr,cc=np.nonzero(layer>=0)
        mixed=fg.copy()
        mixed[rr,cc]=self.planes[layer[rr,cc],scene,rr,cc]
        return mixed,dict(label=label,style=style,states=states,background=scene)

def compile_shadow(out):
    """Drop-in replacement for compile_compact on three-plane fits."""
    out=Path(out).resolve()
    before=time.monotonic()
    prior=w.read(out/'prior.json')
    M=prior['ring']['M']
    w.check(prior['ring']['pack']==4 and 1<=M<=64,'Expected compact scenery')
    w.check((out/'world.u16').stat().st_size==3*M*64*96*2,'Expected exactly three world planes')
    with (out/'compile.log').open('xb') as f:
        cmd=['node','--max-old-space-size=4096',str(w.HERE/'wide_shadow.mjs'),str(out)]
        status=subprocess.run(cmd,cwd=w.HERE,stdout=f,stderr=subprocess.STDOUT,check=False)
    log=(out/'compile.log').read_text('utf8')
    if status.returncode:raise RuntimeError(log[-2400:])
    meta=w.read(out/'Latent.json')
    stats=json.loads(next(line[8:] for line in log.splitlines() if line.startswith('Compact ')))
    w.check(stats['flat'] and stats['styles']==stats['tied'],'Shadow graph contains independent wings')
    info={k:meta[k] for k in ('width','height','codes','bytes','GSUB','glyphs','lookups','passes','T')}
    info.update(seconds=round(time.monotonic()-before,2),font=w.sha(out/'Latent.ttf'),
                trace=w.sha(out/'LatentTrace.ttf'),compact=stats,
                shadow=dict(planes=3,worlds=M,threshold=prior['R'],checksum=w.sha(out/'world.u16')))
    w.write(out/'wide-built.json',info)
    print(info,flush=True)
