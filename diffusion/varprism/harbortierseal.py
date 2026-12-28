"""Audit the Harbor native trajectories against fixed picks, credits and prior proofs."""
from harborpairs import *
PAIR=ROOT/'camera/comparisons/harbor-solis/result.json'
def seal():
    picks=checks()
    lock=read(OLD/'solis-proof.json')
    assert all(digest(HERE/k)==h for k,h in lock['source'].items())
    assert all(digest(ROOT/k)==h for k,h in lock['files'].items())
    paths=(HERE/'include-harbor-tiers.txt').read_text().splitlines()
    assert paths==sorted(set(paths))and all(Path(k).name==k for k in paths)
    sources={k:digest(HERE/k)for k in paths}
    sourceFiles=['prism.py','solis.py','project.py','native.py','../latent/check.py','../latent/build.mjs',
                 '../latent/photography.mjs','../varphoto/numerical.py','../latent/infer.py']
    dependencies={k:digest(HERE/k)for k in sourceFiles}
    files={}
    def add(p):files[p.relative_to(ROOT).as_posix()]=digest(p)
    ix=pair_index(False)
    coarse={}
    for case in ix['cases']:
        def pooled(name):
            return np.fromfile(SWAP/name,'u1').reshape(16,8,24,8,3).mean((1,3))
        item=case['key']
        donor=next(c for c in ix['cases'] if c['prompt']==case['prompt'] and c['seed']==case['donor'])
        edit=pooled(case['edit']['rgb']['192']['file'])
        def difference(c):
            return float(np.mean((edit-pooled(c['base']['rgb']['192']['file']))**2)**.5)
        coarse[item]=dict(vsBase=difference(case),vsDonor=difference(donor))
    for d in [LAB/'small',LAB/'large',PROOF,SWAP]:
        for k in CREDITS:assert digest(d/k)==digest(SRC/k)
        for f in d.iterdir():
            if f.is_file():add(f)
    for k in ['Latent.ttf','Latent.json','codec.json','decoder.u16','prior.json','sampler.json','transition.u16',
              'direction.u16','world.u16','clusters.u16','independent.u16','wings.json','picks.json','demo.json',*CREDITS]:
        add(SRC/k)
    assert digest(SRC/'demo.json')=='41db3f4b2230cbc70c6a34bfa5b087732208685fbfaff7cc8b01883f80d61f1e'
    assert digest(PAIR)=='de6dc0eade5527c11440e7000db41d8249895022fdf0f4a527220e1ae2aaa7d2'
    add(PAIR)
    pair=read(PAIR);demo=read(SRC/'demo.json');m=read(SRC/'Latent.json');ring=read(SRC/'prior.json')['ring']
    assert pair['fonts']['harbor']==FONT and demo['spec']['examples']==picks and len(demo['checks'])==19
    p=read(PROOF/'report.json')
    assert p['picks']==digest(SRC/'picks.json')and p['inputs']==digest(PROOF/'inputs.txt') and p['rgb']==digest(PROOF/'compare.rgb')
    assert p['sharedStages']==21*17 and p['nativeCalls']==21*17*3
    assert p['sharedTokenChecks']==N*21*17 and p['totalPixelChecks']==N*21*17*21
    for i,d in enumerate([LAB/'small',SRC,LAB/'large']):
        assert digest(d/'Latent.ttf')==p['fonts'][i]['font'] and signature(d/'Latent.ttf')==p['tables']
        if d!=SRC:
            a=read(d/'build.json')
            assert a['font']==p['fonts'][i]['font'] and a['parent']==FONT and a['exact']
            assert a['compiler']==digest(COMPILER)and a['photography']==digest(PHOTO)
            assert a['projection']==digest(d/'decoder.u16')==DECODE[d.name]
    rows=p['rows'];lines=(PROOF/'inputs.txt').read_text().splitlines()
    assert len(rows)==len(lines)==21 and len(set(lines))==21
    rgb=np.fromfile(PROOF/'compare.rgb','u1').reshape(21,3,256,384,3)
    matched=[];wingChanges=[]
    for i,(r,tape,ref)in enumerate(zip(rows,lines,picks+EXTRA)):
        assert [r['prompt'],r['seed']]==ref and sha(tape.encode())==r['tape']
        assert tape.startswith(r['prompt']+'|') and tape.endswith('.')and len(tape)==r['chars']
        assert [s['step']for s in r['trajectory']]==list(range(17))
        assert r['trajectory'][0]['masked']==N and r['trajectory'][-1]['masked']==0
        if i<19:
            chk=demo['checks'][i]
            assert chk['text']==r['tape'] and chk['choices']==r['choices'] and chk['pixels']==r['trajectory'][-1]['pixels'][1]
        if i<19 and r['prompt']in pair['prompts']:
            ext=pair['hashes'][pair['prompts'].index(r['prompt'])][r['seed']]
            assert ext['text']==r['tape']and sha(rgb[i,1,::2,::2].copy())==ext['rgb'][1]
            matched.append(i)
        draw=[m['alphabet'].index(k)for k in tape.split('|')[1][:m['prefix']]]
        states=r['choices']['states'];style=r['choices']['style']
        assert states[2]==ring['even'][style][1][draw[3]]
        changed=[]
        for j,k in enumerate([0,4]):
            assert states[k]==ring['wings'][states[2]][j][draw[k+1]]
            if states[k]!=ring['even'][style][k//2][draw[k+1]]:changed.append(k)
        for k in (1,3,5):
            assert states[k]==ring['bridge'][states[k-1]][states[(k+1)%6]%ring['V']][draw[k+1]]
        if changed:wingChanges.append([i,changed])
    assert wingChanges==[[0,[4]],[19,[0]],[20,[0,4]]]
    assert len(matched)==13 and all(0<entry['changedTokens']<N for entry in p['pairs'])
    for i,j,entry in [(0,19,p['pairs'][0]),(2,20,p['pairs'][1])]:
        assert entry['changedPixels']==[int(np.any(rgb[i,k,::b,::b]!=rgb[j,k,::b,::b],2).sum())for k,b in enumerate([4,2,1])]
    record=dict(model=FONT,solis=SOLIS_PROOF,source=sources,dependencies=dependencies,files=files,
                editorCases=len(picks),rgbCases=matched,conditionedChanges=wingChanges,block8RgbRmse=coarse)
    dst=LAB/'harbor-proof.json'
    if dst.exists():assert read(dst)==record
    else:put(dst,record)
    print('passed',len(files),'files, 19 editor cases, 13 previous RGB renders, changed outer routes',wingChanges)
    print('proof',digest(dst))
if __name__=='__main__':seal()
