"""Build the two isolated Sky-v static-neighbor fonts. No examples, labels or tapes go to Node."""
from core import *
import subprocess
KINDS=('lookMode','look')
def output(name):return OUT/name
def collect():
    preflight();style_preflight()
    bank=OUT/'frozen'
    for part in ['fine','coarse']:(bank/part).mkdir(parents=True,exist_ok=True)
    for filename in ['coarse/layout.u16','coarse/transition.u16','fine/expand.u16','decoder.u8']:
        (bank/filename).write_bytes((STYLE/filename).read_bytes())
    m=read(STYLE/'codec.json')
    save(bank/'codec.json',{k:m[k] for k in ('palette','width','height','block','codes')})
    save(bank/'coarse/layout.json',dict(names=read(STYLE/'coarse/layout.json')['names']))
    for part in ['coarse','fine']:
        cfg=read(STYLE/part/'prior.json')
        keys=['w','h','K','R']+(['classes'] if part=='coarse' else [])
        save(bank/part/'prior.json',{k:cfg[k] for k in keys})
    save(bank/'coarse/sampler.json',dict(steps=8,bins=32,levels=16))
    report=read(ROOT/'look-prelook.json')
    verify(ROOT/'fine-look.npz',report['groups'])
    d=get(ROOT/'fine-look.npz')
    save(bank/'fine/context.json',{k:d[k].tolist() for k in ('groups','atlas')})
    original(1)[:,0,8].astype('<u2').tofile(bank/'fine/median.u16')
    for name in KINDS:
        path=OUT/f'fine-{name}.npz'
        verify(path,report['tables'][name])
        table=get(path)['q']
        assert table.max()<12288
        if name=='lookMode':
            assert np.all(table==table[:,:,:1])
            table=table[:,:,:1]
        table.astype('<u2').tofile(bank/f'fine/{name}.u16')
    return bank
def run():
    bank=collect()
    for name in KINDS:
        dest=output(name)
        dest.mkdir(exist_ok=True,parents=True)
        subprocess.run(['node','--max-old-space-size=4400','build.mjs',str(bank),str(dest),name,'--trace'],cwd=ROOT,check=True)
        assert (dest/'Sky.ttf').stat().st_size<32000000
        print(name,sha(dest/'Sky.ttf'),flush=True)
if __name__=='__main__':run()
