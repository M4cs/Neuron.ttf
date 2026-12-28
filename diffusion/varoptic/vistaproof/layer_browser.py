"""External CSS-only resolution, step and exact text tests in offline desktop browsers."""
from concurrent.futures import ThreadPoolExecutor
import os,time,tempfile,json,sys
from layer_core import WIDTHS,np,sha256,save,get
from layer_page import validate
from vista import HERE
# Import this directory's offline launcher ahead of the older varplain verifier.
sys.path.insert(0,str(HERE))
from verify import launch,capture,click,framebox
SIZES=((1440,1330),(408,1660))
def states(mode):return range(17) if mode=='full' else (0,8,16)
def selected(m,mode):return m['cases'][:1] if mode=='quick' else m['cases']
def metrics(d):
    return json.loads(d.js("""JSON.stringify((()=>{
      const a=[...document.querySelectorAll('article')].filter(x=>x.getClientRects().length),
            pre=a[0].querySelector('pre'), css=getComputedStyle(pre),
            links=[...document.querySelectorAll('.file a')].filter(x=>x.getClientRects().length),
            font=[...document.fonts].find(f=>f.family===css.fontFamily),
            b=a[0].querySelector('.screen').getBoundingClientRect();
      return {name:a[0].id,visible:a.length,screen:b.toJSON(),family:css.fontFamily,loaded:font&&font.status,
        step:+document.querySelector('[name=step]:checked').value,tier:+document.querySelector('[name=tier]:checked').value,
        axis:css.fontVariationSettings,raw:document.querySelector('#raw').checked,select:css.userSelect,
        link:links[0]?.getAttribute('href'),links:links.length,disabled:matchMedia('(scripting: none)').matches,
        scripts:document.scripts.length,dpr:devicePixelRatio,online:navigator.onLine,protocol:location.protocol,
        prompt:a[0].querySelector('.cap strong').textContent,seed:a[0].querySelector('.cap small').textContent,
        viewport:innerWidth,page:document.documentElement.scrollWidth,
        overflow:[...document.querySelectorAll('main label,main .viewer,header a')].filter(el=>{
          const r=el.getBoundingClientRect();return r.right>innerWidth+.01||r.left<-.01
        }).length}
    })())"""))
def ready(d,meta):
    until=time.monotonic()+18
    while time.monotonic()<until:
        cur=metrics(d)
        if cur['family']==meta['family'] and cur['loaded']=='loaded':
            time.sleep(.04);return cur
        time.sleep(.06)
    raise TimeoutError((meta['file'],cur))
def displayed(frame,width):
    w=768 if width==1440 else 384
    f=w//frame.shape[1]
    assert f and frame.shape[1]*f==w
    return frame.repeat(f,axis=0).repeat(f,axis=1) if f>1 else frame

def probe(engine,out,m,lines,frames,proof,mode):
    tic=time.perf_counter();folder=out/'checks'/mode/engine;folder.mkdir(exist_ok=True,parents=True)
    shots=[];raw=[];swaps=[];widths=[];retry=[]
    print(engine,'checking',m['title'],mode,flush=True)
    def compare(scene,tier,t,width,state):
        box=framebox(state,width)
        want=displayed(frames[tier,scene,t],width)
        rgb=capture(d,box)
        if not np.array_equal(rgb,want):
            retry.append(dict(id=scene,tier=tier,t=t,width=width,difference=int(np.count_nonzero((rgb!=want).any(2)))))
            time.sleep(.3);rgb=capture(d,box)
        if not np.array_equal(rgb,want):
            d.capture().save(folder/'mismatch.png');raise AssertionError((engine,retry[-1],state))
        return dict(id=scene,tier=tier,t=t,width=width,pixels=int(want.size//3),rgb=sha256(rgb.tobytes()).hexdigest())
    with launch(engine,out/'checks',(out/'index.html').as_uri()) as (d,version):
        start=ready(d,m['tiers']['192'])
        assert start['disabled'] and not start['scripts'] and start['dpr']==1 and start['protocol']=='file:',start
        assert not start['online'] and start['tier']==192 and start['step']==16
        assert json.loads(d.js('JSON.stringify(Array.from(document.querySelectorAll("pre"),e=>e.textContent))'))==lines
        nodes={c['id']:d.node('#'+c['id']+' pre') for c in m['cases']}
        def ensure(c,line,w,t):
            name=c['id'];selector='#'+name+' pre';tier=m['tiers'][str(w)]
            cur=ready(d,tier)
            assert cur['step']==t and cur['tier']==w and cur['name']==name and cur['axis'].split()[-1]==str(t),cur
            assert cur['visible']==cur['links']==1 and cur['link']=='./'+tier['file']
            assert cur['prompt']==c['prompt'] and cur['seed']=='Seed '+str(c['seed'])
            assert d.node(selector)==nodes[name]
            assert d.js('document.querySelector('+json.dumps(selector)+').textContent')==line
            return cur
        for width,height in SIZES:
            d.view(width,height);time.sleep(.13)
            for j,c in enumerate(selected(m,mode)):
                name=c['id'];line=lines[j];selector='#'+name+' pre'
                click(d,'#pick-'+name)
                for w in (192,96,384):
                    click(d,'#tier-'+str(w))
                    ensure(c,line,w,16)
                    for t in states(mode):
                        click(d,'#step-'+str(t))
                        state=metrics(d)
                        assert state['disabled'] and state['scripts']==0 and state['visible']==1 and state['name']==name,state
                        assert state['tier']==w and state['loaded']=='loaded' and state['family']==m['tiers'][str(w)]['family']
                        assert state['step']==t and state['axis'].split()[-1]==str(t) and not state['raw']
                        assert not state['overflow'] and state['page']<=width
                        shots.append(compare(name,w,t,width,state))
                        if j==0 and t==16:d.capture().save(folder/f'view-{width}-{w}.png')
                        if width==1440 and j==0 and t==8 and w==384:d.capture().save(folder/'half.png')
                    click(d,'#'+name+' .cap')
                    click(d,'#raw')
                    text=metrics(d)
                    assert text['raw'] and text['select']=='all' and text['family']!=m['tiers'][str(w)]['family']
                    assert d.node(selector)==nodes[name]
                    if j==0 and w==192 and width==1440:d.capture().save(folder/'text.png')
                    click(d,selector)
                    selected_line=d.js('window.getSelection().toString()')
                    assert selected_line==line,(name,width,w,len(line),len(selected_line))
                    click(d,'#raw')
                    restored=ensure(c,line,w,16)
                    assert compare(name,w,16,width,restored)==shots[-1]
                    raw.append(dict(id=name,width=width,tier=w,chars=len(line),line=sha256(selected_line.encode()).hexdigest()))
                click(d,'#step-8')
                for w in (96,192):
                    click(d,'#tier-'+str(w))
                    swaps.append(compare(name,w,8,width,ensure(c,line,w,8)))
                click(d,'#step-16')
                print(engine,width,name,'frames',len(shots),'restores',len(raw),'sec',round(time.perf_counter()-tic,1),flush=True)
        click(d,'#pick-'+m['cases'][0]['id'])
        for width in (320,360,390,408,460,520,645,646,768,900,960,961,1024,1279,1280,1440):
            d.view(width,1000);time.sleep(.08)
            state=metrics(d)
            assert state['page']<=width and not state['overflow'] and state['screen']['right']<=width+.01,state
            widths.append(width)
            if width==390:d.capture().save(folder/'narrow.png')
    report=dict(engine=engine,version=version,mode=mode,package=proof,fileURL=True,offline=True,disabled=True,scripts=0,
        sameTextNodes=True,widths=widths,frames=len(shots),pixels=sum(c['pixels'] for c in shots),
        checks=shots,selections=raw,paused=swaps,latePaints=retry,mismatch=0,seconds=round(time.perf_counter()-tic,2))
    save(folder/'report.json',report)
    return report

def browsers(out,m,lines,frames,proof,engine,mode):
    profiles=out/'checks'/'profiles';profiles.mkdir(exist_ok=True)
    for env in ('VARPLAIN_PROFILES','TEMP','TMP','TMPDIR'):os.environ[env]=str(profiles)
    tempfile.tempdir=str(profiles)
    engines=['chrome','firefox'] if engine=='both' else [engine]
    with ThreadPoolExecutor(max_workers=len(engines)) as pool:
        futures=[pool.submit(probe,e,out,m,lines,frames,proof,mode) for e in engines]
        reports=[f.result() for f in futures]
    assert validate(out,m,lines)==proof
    if len(reports)==2:
        for k in ('checks','selections','paused'):assert reports[0][k]==reports[1][k],k
        receipt=dict(key=m['key'],mode=mode,versions={r['engine']:r['version'] for r in reports},
             nativeFrames=m['nativeFrames'],browserFrames=sum(r['frames'] for r in reports),
             displayedPixels=sum(r['pixels'] for r in reports),sameBrowserHashes=True,
             selections=sum(len(r['selections']) for r in reports),pausedSwitches=sum(len(r['paused']) for r in reports),
             latePaints=sum(len(r['latePaints']) for r in reports),mismatchedPixels=0,package=proof)
        save(out/'checks'/mode/'summary.json',receipt)
        print('Browser proof OK',receipt['browserFrames'],'frames,',receipt['displayedPixels'],'pixels',flush=True)

