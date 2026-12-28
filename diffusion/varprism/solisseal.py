"""Seal exactly Solis readout evidence without changing the Prism/Vista manifests."""
from solis import *
def main():
    checks()
    paths=(HERE/'include-solis.txt').read_text().splitlines()
    assert paths==sorted(set(paths)) and all(Path(p).name==p for p in paths)
    source={p:digest(HERE/p)for p in paths}
    native=LAB/'native-picks'
    r=read(native/'report.json')
    assert r['cards']==digest(SRC/'cards.json')and r['inputs']==digest(native/'inputs.txt')and r['rgb']==digest(native/'compare.rgb')
    assert all((native/p).exists()for p in ['comparison.png','detail.png'])
    lines=(native/'inputs.txt').read_text().splitlines()
    cards=read(SRC/'cards.json')
    assert len(cards)==len(lines)==len(r['rows'])==19
    for j,(card,line,row)in enumerate(zip(cards,lines,r['rows'])):
        assert card['prompt']==row['prompt']and card['seed']==row['seed']and sha(line.encode())==row['tape']
        assert [q['step']for q in row['trajectory']]==(list(range(17))if j<6 else[1,8,16])
    count=6*17+13*3
    assert r['sharedStages']==count and r['nativeCalls']==3*count
    assert r['totalPixelChecks']==N*21*count
    files={}
    def add(p):files[p.relative_to(ROOT).as_posix()]=digest(p)
    for i,d in enumerate([LAB/'small',SRC,LAB/'large']):
        ttf=d/'Latent.ttf'
        assert digest(ttf)==r['fonts'][i]['font']and signature(ttf)==r['tables']
        if d!=SRC:
            meta=read(d/'build.json')
            assert meta['parent']==SOLIS and meta['font']==r['fonts'][i]['font']and meta['exact']
            assert digest(d/'decoder.u16')==DECODE[d.name]
            add(TRAIN/d.name/'locked.json')
    for d in [LAB/'small',LAB/'large',native]:
        for name in CREDITS:assert digest(d/name)==digest(SRC/name)
        for p in d.iterdir():
            if p.is_file():add(p)
    for name in ['Latent.ttf','Latent.json','codec.json','decoder.u16','prior.json','sampler.json','transition.u16','direction.u16','clusters.u16','world.u16','cards.json',*CREDITS]:add(SRC/name)
    data=dict(files=files,source=source,parent=SOLIS)
    path=LAB/'solis-proof.json'
    if path.exists():assert read(path)==data
    else:put(path,data)
    print(len(files),'files and',len(source),'source files verified',digest(path))
if __name__=='__main__':main()
