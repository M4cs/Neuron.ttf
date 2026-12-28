"""Verify a compact handoff, or restore its losslessly packed frame arrays."""
from data import *
import sys
VERSIONS=('cast-first','cast','wide')
def entries():
    for name in VERSIONS:
        doc=read(ROOT/name/'shaped.json')
        for s,info in doc['scales'].items():
            yield f'{name}/shaped-{s}.u8',info['sha256'],tuple(info['shape'])
    details=read(ROOT/'replay-summary.json')
    for key,info in details['scales'].items():
        s=int(key)
        for label in ('replay','replayed','roles'):
            yield f'{label}-{s}.u8',info[label],(384,64*s,96*s)
def files():
    pick=[p.strip() for p in (ROOT/'include.txt').read_text(encoding='utf8').splitlines() if p.strip()]
    assert len(set(pick))==len(pick) and 'manifest.json' in pick
    for p in pick:
        assert (ROOT/p).resolve().is_relative_to(ROOT)
        if p!='manifest.json':yield p
def pack():
    d={}
    for i,(path,sha,shape) in enumerate(entries()):
        assert digest(ROOT/path)==sha
        d[f'f{i}']=np.memmap(ROOT/path,mode='r',dtype='u1',shape=shape)
    np.savez_compressed(ROOT/'frames.npz',**d)
def unpack(write=False):
    with np.load(ROOT/'frames.npz',allow_pickle=False) as z:
        assert len(z.files)==len(list(entries()))
        for i,(p,sha,shape) in enumerate(entries()):
            a=z[f'f{i}']
            assert a.shape==shape and a.dtype==np.uint8
            assert hashlib.sha256(a.tobytes()).hexdigest()==sha
            path=ROOT/p
            if write and not path.exists():
                with path.open('xb') as f:f.write(a.tobytes())
            if path.exists():assert digest(path)==sha
def validate():
    for label in VERSIONS:
        path=ROOT/label
        m=read(path/'manifest.json')
        for name,value in m['files'].items():
            if (path/name).exists():assert digest(path/name)==value,name
            else:assert name.endswith(('.u8','.npz','.html'))
        doc=read(path/'shaped.json')
        assert doc['model']==label and doc['pairs']==384 and doc['paired_numerical_trajectories']
        assert doc['metadata']==digest(path/'shaped.jsonl')
        for s in doc['scales'].values():assert s['reference_mismatches']==0 and s['distinct']==384
        for name in ['comparison','issues']:
            proof=read(path/f'{name}.manifest.json')
            assert proof['source']==digest(path/'shaped.json')
            assert proof['screenshot']==digest(path/f'{name}.png')
            assert proof['exact'] and not proof['javascript'] and proof['cells']==184320
    for s in (1,2):
        proof=read(ROOT/f'diagnosis-{s}.manifest.json')
        assert proof['screenshot']==digest(ROOT/f'diagnosis-{s}.png')
        assert proof['controls']==digest(ROOT/'replay-summary.json')
        assert proof['exact'] and not proof['javascript'] and proof['centers']==s*s*98304
        for seed in read(ROOT/'protocol.json')['probe_seeds']:
            for stem,side in [('probe','run'),('fault','fault')]:
                name=f'{s}-{seed}'
                assert digest(ROOT/f'{stem}-{name}.pt')==read(ROOT/f'{side}-{name}.json')['checkpoint']
    print('Verified three paired font snapshots, eight Chrome captures and twelve offline reader checkpoints.')
if __name__=='__main__':
    if '--pack' in sys.argv:pack()
    if '--seal' in sys.argv:
        doc={p:digest(ROOT/p) for p in files()}
        store(ROOT/'manifest.json',dict(files=doc,format=1))
    if '--pack' not in sys.argv or '--seal' in sys.argv:
        info=read(ROOT/'manifest.json')
        assert set(info['files'])==set(files())
        for file,sha in info['files'].items():assert digest(ROOT/file)==sha,file
        print('Verified',len(info['files']),'file digests.')
    unpack('--expand' in sys.argv)
    validate()
