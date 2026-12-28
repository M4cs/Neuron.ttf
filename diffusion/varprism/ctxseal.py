"""Privately seal the context follow-up without touching the primary proof."""
from ctxcollect import *
def verify():
    files={}
    names=(HERE/'include-context.txt').read_text().splitlines()
    assert names==sorted(set(names))and all(Path(x).name==x for x in names)
    src={x:digest(HERE/x)for x in names}
    ref=read(OUT/'prism-proof.json')
    assert all(digest(HERE/k)==v for k,v in ref['source'].items())
    cards={}
    for width in (192,384):
        d=CTX/str(width)
        proof=CTX/'vista'/str(width)
        for sub in [d,proof]:
            for k in CREDITS:assert digest(sub/k)==digest(BASE/'dictionary'/k)
            for p in sub.iterdir():
                if p.is_file():files[p.relative_to(CTX).as_posix()]=digest(p)
        result=read(d/'result.json')
        audit=read(d/'audit.json')
        build=read(proof/'build.json')
        native=read(proof/'report.json')
        assert result['stats']==digest(d/'moments.npz')
        assert result['table']==digest(d/'decoder.u16')==digest(proof/'decoder.u16')
        assert result['tree']==digest(d/'tree.json')==digest(proof/'tree.json')
        assert audit['records']==digest(d/'audit.jsonl')
        assert abs(audit['groups']['all']['mse']['split']-result['context']['mse'])<1e-7
        assert native['inputs']==digest(proof/'inputs.txt')and native['rgb']==digest(proof/'comparison.rgb')
        assert native['font']==digest(proof/'Latent.ttf')==build['font']
        assert native['stages']==102 and native['tokens']==N*102
        assert build['stats']['layers']==result['layers']<=65535
        assert build['parent']==digest(BASE/'vista/Latent.ttf')
        assert (proof/'comparison.png').exists()
        original=(BASE/'vista')if width==192 else OUT/'vista/large'
        base=read(original/'Latent.json')
        cards[str(width)]=dict(delta={k:v-base[k]for k,v in build['stats'].items()},
           baseline=digest(original/'Latent.ttf'),psnrGain=result['psnrChange'],inputs=native['inputs'])
    assert cards['192']['inputs']==cards['384']['inputs']
    data=dict(evidence=files,source=src,reference=digest(OUT/'prism-proof.json'),tiers=cards)
    p=CTX/'context-proof.json'
    if p.exists():assert read(p)==data
    else:put(p,data)
    print(len(files),'files',len(src),'sources',digest(p),cards)
if __name__=='__main__':verify()
