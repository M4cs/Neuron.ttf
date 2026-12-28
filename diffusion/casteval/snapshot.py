"""Freeze one verified model pair. A later model gets a different folder."""
from data import *
import re,shutil,sys

def freeze():
    manifest=read(ROOT/'shaped.json')
    label=manifest['model']
    assert re.fullmatch('(?:cast|wide)[-0-9a-z]*',label)
    selected=['shaped.json','shaped.jsonl','paired.json','shaped-gestures.json']
    for s in (1,2):
        selected.extend([f'shaped-{s}.u8',f'shaped-{s}-results.json',f'scores-{s}.csv',f'world-results-{s}.json'])
        selected.extend([f'shaped-{s}-{seed}.npz' for seed in read(ROOT/'protocol.json')['probe_seeds']])
        assert digest(ROOT/f'shaped-{s}.u8')==manifest['scales'][str(s)]['sha256']
        model=LAT/'detail'/(label+('96' if s==1 else ''))
        assert digest(model/'Latent.ttf')==manifest['scales'][str(s)]['font']
    for page in ['comparison','issues']:
        record=read(ROOT/(page+'.manifest.json'))
        assert record['source']==digest(ROOT/'shaped.json') and record['exact'] and not record['javascript']
        assert record['screenshot']==digest(ROOT/(page+'.png'))
        selected.extend(page+ext for ext in ('.png','.html','.manifest.json'))
    dest=Path(__file__).resolve().parent/label
    if dest.exists():
        old=read(dest/'manifest.json')
        assert old['model']==label
        for name,value in old['files'].items():
            if (dest/name).exists():
                assert digest(dest/name)==value
            else:
                # HTML and raw arrays are omitted in the compact archive.
                # Regenerate only if the new file exactly matches its hash.
                assert name.endswith(('.u8','.html','.npz'))
                assert digest(ROOT/name)==value
                shutil.copyfile(ROOT/name,dest/name)
                assert digest(dest/name)==value
        frozen=read(dest/'shaped.json')
        for key in ['latent_sha256','metadata','plan','grammar','pairs']:assert frozen[key]==manifest[key]
        for s in ('1','2'):
            for key in ('sha256','font'):assert frozen['scales'][s][key]==manifest['scales'][s][key]
        print('Existing frozen checkpoint and reproduced frame digests verified',dest)
        return
    dest.mkdir()
    data={}
    for name in selected:
        data[name]=digest(ROOT/name)
        shutil.copyfile(ROOT/name,dest/name)
        assert data[name]==digest(dest/name)
    store(dest/'manifest.json',dict(model=label,files=data))
    print('Frozen',label,len(data),'files')
if __name__=='__main__':freeze()
