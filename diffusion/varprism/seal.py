"""Record immutable evidence by explicit experiment folder and verify file hashes."""
from prism import *
def manifest():
    own=(HERE/'include.txt').read_text().splitlines()
    assert own==sorted(set(own))and all(Path(x).name==x for x in own)
    entries={k:digest(HERE/k)for k in own}
    files={}
    def add(p):
        assert p.is_file()and p.is_relative_to(ROOT)
        files[p.relative_to(ROOT).as_posix()]=digest(p)
    for p in TRAIN.rglob('*'):
        if p.is_file():add(p)
    for model in ('twilight','vista'):
        for folder in ['small','large','native']+(['native-picks']if model=='vista'else[]):
            d=OUT/model/folder
            for k in CREDITS:assert digest(d/k)==digest(BASE/'dictionary'/k)
            for p in d.iterdir():
                if p.is_file():add(p)
            if folder.startswith('native'):
                r=read(d/'report.json')
                assert digest(d/'inputs.txt')==r['inputs']and digest(d/'compare.rgb')==r['rgb']
                assert r['sharedStages']==(323 if folder=='native'else 129)
                assert all(d.joinpath(k+'.png').is_file()for k in ['comparison','detail'])
                assert all(r['fonts'][j]['font']==digest(p/'Latent.ttf')for j,p in enumerate([OUT/model/'small',BASE/model,OUT/model/'large']))
            else:
                build=read(d/'build.json')
                assert build['exact']and build['tables']==build['parentTables']
                assert build['projection']==digest(d/'decoder.u16')==digest(TRAIN/folder/'decoder.u16')
        for k in ['Latent.ttf','Latent.json','codec.json','decoder.u16','sampler.json','prior.json','clusters.u16','direction.u16','world.u16','transition.u16']:add(BASE/model/k)
    for k in ['corpus.json','tokens.npy','vista/picks.json','dictionary/decoder.u16','dictionary/codec.json']:add(BASE/k)
    for k in [TF/'rows.json',READY/'rows.json',MASTER/'train-rows.json']:add(k)
    return dict(files=files,source=entries)
if __name__=='__main__':
    m=manifest()
    path=OUT/'prism-proof.json'
    if path.exists():assert read(path)==m
    else:put(path,m)
    print(len(m['files']),'local artifacts and',len(m['source']),'sources verified',digest(path))
