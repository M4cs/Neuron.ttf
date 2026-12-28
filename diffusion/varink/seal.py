"""Verify that input hashes, both controls and replay evidence match the recorded report."""
from fixed import *
HERE=Path(__file__).resolve().parent
def run():
    cfg=read(OUT/'fixed.json')
    _,held,_=sources()
    assert read(OUT/'held.json')==held and tables()[3]==cfg['dictionary']
    assert cfg['inputs'][0]['projection']==digest(A/'decoder.u8')
    assert cfg['inputs'][1]['projection']==digest(B/'decoder.u16')
    assert cfg['sourceFiles']['A']==digest(A/'codec.json')and cfg['sourceFiles']['B']==digest(B/'codec.json')
    for name in CREDITS:assert digest(OUT/name)==cfg['credits'][name]==digest(B/name)
    m=read(OUT/'results.json')
    assert m['fixed']==digest(OUT/'fixed.json')
    assert m['data']==digest(OUT/'measurements.jsonl')==read(OUT/'samples.json')['measurements']
    assert read(OUT/'samples.json')['rgb']==digest(OUT/'samples.rgb')
    assert read(OUT/'encoding.json')['ids']==sha(np.load(OUT/'ids.npy',mmap_mode='r'))
    assert read(OUT/'pixel.json')['index']==digest(OUT/'pixel.npz')
    assert m['sources']['all']['pairs']['Lumen-Photo2']['psnr']['wins']==1084
    assert read(OUT/'validation.json')['pixels']==1212*2*192*128
    if not (OUT/'REPORT.md').exists():(OUT/'REPORT.md').write_bytes((HERE/'README.md').read_bytes())
    assert digest(OUT/'REPORT.md')==digest(HERE/'README.md')
    files=CREDITS+'''fixed.json held.json encoding.json ids.npy pixel.npz pixel.json measurements.jsonl samples.json samples.rgb
          validation.json categories.csv results.json comparison.png detail.png wildlife.png transport.png landscape.png flowers.png
          SHEET-CREDITS.txt REPORT.md'''.split()
    names=(HERE/'include.txt').read_text('utf8').splitlines()
    seal=dict(code={k:digest(HERE/k)for k in names},results={k:digest(OUT/k)for k in files})
    path=OUT/'manifest.json'
    if path.exists():assert read(path)==seal
    else:put(path,seal)
    print('Verified',len(names),'sources and',len(files),'outputs',digest(path))
if __name__=='__main__':run()
