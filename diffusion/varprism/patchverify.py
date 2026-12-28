"""Verify the patch evidence without changing source media or main proofs."""
from patchscore import *
def main():
    cfg,data,rows,q,meta=verified()
    allow=(HERE/'include-patches.txt').read_text().splitlines()
    assert allow==sorted(set(allow))and all(Path(p).name==p for p in allow)
    code={p:digest(HERE/p)for p in allow+['prism.py','petmatch.py']}
    assert digest(BASE/'solis/Latent.ttf')==SOLISFONT
    proof=read(PATCH/'exact.json')
    assert proof['hits']==0 and len(proof['controls'])==12
    anchors=items(PATCH/'anchors.jsonl')
    assert len(anchors)==144 and all(r['hit']and r['fit']==r['donor']for r in anchors)
    for k in CRED:assert digest(PATCH/k)==digest(SOURCE/k)
    for name in ['boards','faces']:
        for k,v in read(PATCH/(name+'.json')).items():
            assert digest(PATCH/(k+'.rgb'))==v['rgb']and (PATCH/(k+'.png')).stat().st_size>4096
    for prefix,name,record in [('','native','records'),('zoom-','zoom','queries'),('detail-','detail','native')]:
        stage=read(PATCH/(name+'.json'))
        p=PATCH/(prefix+'native.jsonl')
        assert digest(p)==stage[record]
        results=items(p)
        assert len(results)==len(meta)==64
        assert sum(r['rich']['score']>=stage['threshold']for r in results)==0
        assert sum(r['rich']['score']>=stage['review']for r in results)==int(name=='detail')
        for r,t in zip(results,meta):
            assert all(r[k]==v for k,v in t.items())
            assert r['rich']['texturedQuadrants']>=3
        ctrl=PATCH/(prefix+'controls.jsonl')
        if prefix:assert digest(ctrl)==stage['controls']
        negatives=[r for r in items(ctrl)if r['kind']=='excluded']
        assert len(negatives)==145 and len({r['exclude']for r in negatives})==145
        for r in negatives:
            if r['rich']:assert rows[r['rich']['fit']]['group']!=r['exclude']
    files={p.name:digest(p)for p in PATCH.iterdir()if p.is_file()and p.name!='manifest.json'}
    report=dict(source=code,files=files,sourceFont=SOLISFONT,native=RAW,trainingRaw=digest(STUDY/'raw.npy'),trainingIds=digest(STUDY/'inputs.json'))
    path=PATCH/'manifest.json'
    if path.exists():assert read(path)==report
    else:put(path,report)
    print(len(files),'artifacts',len(code),'source files including 2 dependencies',digest(path))
if __name__=='__main__':main()
