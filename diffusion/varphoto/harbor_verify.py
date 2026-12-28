"""Read-only private evidence verifier. Set NEURON_STORE to the research SSD.
Run with CPU Python and the existing outputs. No downloads or browser launches.
"""
from compare_fonts import *
from independent_pairs import dist
from fresh_panel import IDS
from zipfile import ZipFile
import base64
FONTS={'solis':'8981b70dd18f4b0768fe812a31fbbb789e87859a443dc68f60aa8f35c6629478',
       'harbor':'674a652ccf9e766bdfe66b0328d7ed2bf2133d007e337fc07d35c92da6fb78b6'}
def digest(p):return sha(p.read_bytes())
def verify_font(key,stamp):
    src=PH/'lumen'/key
    assert digest(src/'Latent.ttf')==stamp
    native=read(src/'plain/checks/native.json')
    assert all(digest(src/k)==v for k,v in native['inputs'].items())
    assert native['frames']==323 and native['tapeChars']==12296
    checks=read(src/'plain/checks/full/summary.json')
    assert checks['browserFrames']==1292 and checks['chromeFirefoxIdentical']
    assert checks['scripts']==checks['mismatchedPixels']==0 and checks['ttf']==stamp
    assert checks['page']==digest(src/'plain/index.html')
    q=read(src/'language-check.json')
    assert q['ttf']==stamp and q['n']==len(q['results'])==236
    assert digest(src/'demo.html')==read(src/'editor-checks.json')['sha']
    proof=read(src/'plain/checks/local-kit/verified.json')['zip']
    z=PH/'downloads'/('Neuron-'+key.title()+'-local.zip')
    assert digest(z)==proof['sha256'] and z.stat().st_size==proof['bytes']
    with ZipFile(z) as pack:
        assert pack.testzip() is None and len(set(pack.namelist()))==len(pack.namelist())==proof['entries']
        for f in pack.namelist():
            assert not Path(f).is_absolute() and '..' not in Path(f).parts
            assert Path(f).suffix in ('.txt','.ttf','.html')
            if f.endswith('.ttf'):assert sha(pack.read(f))==stamp
    base,entries,x=snapshot(key)
    fresh=read(folder/'random.json')['results'][key]
    assert stamp==base['font']==fresh['font'] and len(fresh['cases'])==128
    q=np.load(folder/(key+'-random.npy'))
    assert sha(q)==fresh['digest'] and dist(q[:,:,0],q[:,:,1])==fresh['highBits']
    single=read(folder/'ablation'/(key+'.json'))
    y=np.load(folder/'ablation'/(key+'.npy'))
    assert single['font']==stamp and sha(y)==single['digest']
    assert dist(x[:,:,0],y)==single['coarse']
    print(key,'random and single-symbol changes',fresh['highBits']['both'],single['coarse']['both'],'of 64')
    return base,fresh,single
def verify():
    for key,stamp in FONTS.items():
        verify_font(key,stamp)
    for trial,match in [('solis-vista',448),('harbor-solis',544)]:
        p=PH/'comparisons'/trial
        info=read(p/'result.json');x=np.load(p/'native.npy',mmap_mode='r')
        assert sha(x)==info['digest'] and x.shape==(2,19,32,128,192,3)
        assert all(digest(PH/'lumen'/k/'Latent.ttf')==v for k,v in info['fonts'].items())
        assert int((x[0]==x[1]).all((2,3,4)).sum())==match
        for j,rows in enumerate(info['hashes']):
            for i,r in enumerate(rows):
                assert r['rgb']==[sha(y[j,i]) for y in x]
        nearest=read(p/'proximity.json')
        assert info['digest']==nearest['digest']==read(p/'screening.json')['digest']
        assert nearest['counts']==dict(photos=8851,flower=3125,commonsRecords=5726,uniqueFullCrops=9377,
                                       additionalAligned=194,originalFit=7389,secondFit=8737)
        for metric in ('train96','train192','responses96'):
            assert nearest[metric]['exact']==0 and len(nearest[metric]['slots'])==608
        print(trial,match,'identical full frame pairs')
    pr=STORE/'portrait'
    old=read(pr/'pupil2/run.json');new=read(pr/'pupil3/run.json')
    assert old['inputs']==new['inputs'] and old['stream']==new['stream'] and new['parent']==old['parent']
    first,second=(read(pr/t/'scores.json') for t in ('paired-fresh','paired-replay'))
    assert first==second and list(IDS)==first['ids'] and len(set(IDS))==64
    for code in ('paired1','paired2','paired3'):assert set(IDS).isdisjoint(read(pr/code/'scores.json')['ids'])
    for m in first['models']:
        key=m['model']
        lab=key.split('/')[-1]+'-teacher' if key.startswith('refine/') else key.replace('/','-').removesuffix('.pt')
        for comp in ('paired-fresh','paired-replay'):
            f=pr/comp/lab
            assert m['pixel']==sha(np.load(f/'frames.npy')) and read(f/'input.json')['ids']==list(IDS)
    n=[sum(v['nTop'] for v in r['data'].values()) for r in first['models']]
    assert n==[3,25,45,62]
    print('Unscreened teacher panel, replayed from the same Gaussian noise',n)
    portal=read(folder/'portal.json')
    assert digest(PH/'harbor.html')==portal['html'] and portal['font']==FONTS['harbor']
    solo=PH/'downloads/Harbor-One-Character.html'
    assert digest(solo)==portal['standalone']
    body=solo.read_text('utf-8')
    assert '<script' not in body and '<img' not in body and body.count('<pre ')==8
    payload=body.split('url("data:font/ttf;base64,')[1].split('"',1)[0]
    assert sha(base64.b64decode(payload,validate=True))==FONTS['harbor']
    assert digest(PH/'compare.html')==read(folder/'pair-proof.json')['sha']
    assert sha((folder/'random-pairs.png').read_bytes())==portal['random'] and portal['count']==38
    for br in ('chrome','firefox'):
        a=read(folder/'harbor-home'/(br+'.json'))
        assert len(a['trials'])==32 and a['inputs']==portal and a['scriptFree'] and a['meanWorst']<2
        view=read(folder/'browser'/(br+'-all.json'))
        assert view['input']==read(folder/'pair-proof.json') and view['shapes']==368 and not view['missing']
    tiers=STORE/'layers/harbor/tiers'
    t=read(tiers/'checks/full/summary.json')
    assert t['mismatchedPixels']==t['latePaints']==0 and t['browserFrames']==1632
    assert t['package']['page']==digest(tiers/'index.html')
    assert digest(tiers/'Harbor-192.ttf')==FONTS['harbor']
    patches=read(STORE/'layers/patches/harbor/summary.json')
    assert patches['exact']==0 and patches['model']==FONTS['harbor']
    for k,v in patches['probes'].items():
        assert v['sets']['all']['anyFlags']==0 and v['sets']['all']['anyReview']==int(k!='central')
    print('Verified offline pages, portable HTML, archives, calibrated diagnostics and tier receipts')
if __name__=='__main__':verify()
