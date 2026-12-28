"""Verify both local entry points and exercise a freshly extracted archive offline."""
from privatekit import (PH,D,P,HOME,HERE,CHECKS,RECEIPT,STEM,ZIP,INDEX,TIERS,KEY,SOLIS,CHANGE,digest,get,save,np,
                        navigation,verify_tiers,verify_zip,sources,memberhashes,targets)
import json,sys,os,time,tempfile,contextlib
from pathlib import Path
from urllib.parse import urlsplit,unquote
sys.path.insert(0,str(HERE))
import surface
from verify import launch,click,capture,framebox
def wait(fn,seconds=22):
    end=time.monotonic()+seconds;last=None
    while time.monotonic()<end:
        try:
            last=fn()
            if last:return
        except Exception as e:last=e
        time.sleep(.1)
    raise TimeoutError(last)
def read(d,expr):return json.loads(d.js('JSON.stringify('+expr+')'))
def current(d,path):
    url=urlsplit(d.js('location.href'))
    return url.scheme=='file' and Path(unquote(url.path).lstrip('/')).resolve()==path.resolve() and d.js("document.readyState==='complete'")
def ready(d):
    if hasattr(d,'cdp'):d.page.evaluate('document.fonts.ready.then(()=>true)')
    else:d.page.ready()
def visit(d,path):
    if hasattr(d,'cdp'):d.page.goto(path.as_uri(),wait_until='load')
    else:d.page.load(path.as_uri())
    wait(lambda:current(d,path))
    ready(d)
def open_link(d,selector,path):
    d.js('document.querySelector('+json.dumps(selector)+').scrollIntoView({block:"center"})')
    click(d,selector,.18)
    wait(lambda:current(d,path))
    ready(d)
def offline(d):
    assert not d.js('navigator.onLine')
    assert not read(d,"performance.getEntriesByType('resource').filter(r=>/^https?:/.test(r.name)).map(r=>r.name)")
def home_qa(d,engine,source,links,shots):
    visit(d,source/INDEX.name)
    offline(d)
    assert read(d,"Object.fromEntries([...document.links].map(a=>[a.id,a.getAttribute('href')]))")==links
    assert d.js("matchMedia('(scripting: none)').matches && document.scripts.length===0")
    assert d.js("[...document.images].every(i=>i.complete&&i.naturalWidth===192&&i.naturalHeight===128)")
    views=[]
    for w,h in [(320,900),(390,1120),(740,1030),(1024,980),(1440,1230)]:
        d.view(w,h);time.sleep(.11)
        state=read(d,"""({viewport:innerWidth,body:document.documentElement.scrollWidth,links:document.links.length,
          bad:[...document.links].filter(a=>{let r=a.getBoundingClientRect()
           return r.width<1||r.x<-.1||r.right>innerWidth+.1}).map(a=>a.id)})""")
        assert state['viewport']==w and state['body']<=w and not state['bad'],state
        views.append(state)
        if shots and w in (390,1440,740):
            d.capture().save(CHECKS/(engine+'-'+str(w)+'.png'))
    return views
def oneframe(d,img):
    from live import status
    s=status(d)
    assert s['scripts']==0 and s['disabled'] and s['fonts']==['loaded'] and s['family']=='Neuron',s
    b=framebox(s,1440)
    expected=img.repeat(4,0).repeat(4,1)
    wait(lambda:np.array_equal(capture(d,b),expected),4)
def block_external(d):
    d.cdp.send('Network.enable')
    d.cdp.send('Network.setBlockedURLs',{'urls':['http://*','https://*']})
    d.cdp.send('Network.emulateNetworkConditions',{'offline':True,'latency':0,'downloadThroughput':0,'uploadThroughput':0})
def smoke_browser(engine,receipt,folder,m,lines,images):
    from live import status
    report={}
    with launch(engine,CHECKS,INDEX.as_uri()) as (d,version):
        if engine=='chrome':block_external(d)
        report['version']=version
        paths=targets(receipt['newer'])
        for base,key in ((PH,'direct'),(HOME,'junction')):
            report[key]=home_qa(d,engine,base,receipt['links'],base==PH)
            print(engine,key,'5 layout sizes',flush=True)
            open_link(d,'#tiers',paths['tiers'])
            offline(d)
            wait(lambda:d.js("document.querySelectorAll('[name=tier]').length===3 && [...document.fonts].some(f=>f.status==='loaded')"))
            assert d.js("matchMedia('(scripting: none)').matches")
            visit(d,base/INDEX.name)
            open_link(d,'#plain',paths['plain'])
            offline(d)
            oneframe(d,images[0,-1])
            report[key+'TierAndPlain']=True
        print(engine,'opened both script-free links from both locations',flush=True)
        inspected=('gallery','seeds4','seeds7','changes') if SOLIS else ('gallery','seeds2')
        for name in inspected:
            visit(d,HOME/INDEX.name)
            open_link(d,'#'+name,paths[name])
            assert d.js('document.images[0].naturalWidth>250')
            offline(d)
        report['openedSheets']=inspected
        if engine=='chrome':
            visit(d,HOME/INDEX.name)
            with d.page.expect_download(timeout=15000) as task:click(d,'#download')
            item=task.value
            assert item.suggested_filename==ZIP.name and digest(item.path())==receipt['zip']['sha256']
            report['download']=True
        d.view(1440,1330)
        visit(d,folder/'plain/index.html')
        offline(d)
        assert read(d,'Array.from(document.querySelectorAll("pre"),p=>p.textContent)')==lines
        total=0
        for j,c in enumerate(m['cases']):
            name=c['id']
            click(d,'#pick-'+name,.08)
            node=d.node('#'+name+' pre')
            for k in ((0,8,16) if not j else (16,)):
                click(d,'#step-'+str(k))
                s=status(d)
                assert s['name']==name and int(s['step'])==k and s['visible']==1
                oneframe(d,images[j,k]);total+=1
            click(d,'#raw')
            assert status(d)['mode'] and d.node('#'+name+' pre')==node
            click(d,'#raw')
            assert not status(d)['mode'] and d.node('#'+name+' pre')==node
        report.update(finalSubjects=19,scriptFreeFrames=total,pixels=total*768*512,mismatch=0)
        print(engine,'archive script-free',total,'frames matched',flush=True)
    return report
@contextlib.contextmanager
def interactive(engine):
    if engine=='firefox':
        with surface.firefox(CHECKS,True) as (d,_):yield d
    else:
        from playwright.sync_api import sync_playwright
        from live import Chrome
        with sync_playwright() as pw:
            b=pw.chromium.launch(headless=True,channel=os.environ.get('QA_BROWSER','chrome'),
                args=['--disable-background-networking','--disable-extensions','--proxy-server=http://127.0.0.1:9'],
                ignore_default_args=['--no-sandbox'],timeout=26000)
            try:
                ctx=b.new_context(offline=True,java_script_enabled=True,device_scale_factor=1)
                p=ctx.new_page(); p.set_default_timeout(30000)
                d=Chrome(p); block_external(d)
                yield d
            finally:b.close()
def editor(folder,lines,m,engine='firefox'):
    from vista import Iris
    c=m['cases'][0]
    other=Iris('lumen/'+KEY,False).text(c['prompt'],c['seed']+1)
    with interactive(engine) as d:
        d.view(1440,1120)
        for home in (True,False):
            if home:
                visit(d,HOME/INDEX.name)
                open_link(d,'#editor',D/'demo.html')
            else:visit(d,folder/'demo.html')
            wait(lambda:d.js("document.getElementById('status').textContent")=='Running offline')
            offline(d)
            assert d.js("document.querySelector('#art').textContent")==lines[0]
            assert d.js("document.querySelector('#stage').value")=='16'
            assert d.js("document.querySelector('#ttf').href.startsWith('data:font/ttf;base64,')")
            for raw in (True,False):
                click(d,'#toggle')
                assert d.js("document.getElementById('art').classList.contains('text')")==raw
            click(d,'#next')
            wait(lambda:d.js("document.querySelector('#art').textContent")==other)
            click(d,'#prev')
            wait(lambda:d.js("document.querySelector('#art').textContent")==lines[0])
            offline(d)
            print(engine,'editor',('home' if home else 'archive'),'offline, toggle and two inputs matched',flush=True)
        open_link(d,'footer a[href="plain/index.html"]',folder/'plain/index.html')
        offline(d)
        assert d.js("document.querySelector('article pre').textContent")==lines[0]
        old={}
        for key,base in ([] if SOLIS else [('twilight',PH/'lumen/twilight'),('lens',PH/'lens')]):
            visit(d,HOME/INDEX.name)
            open_link(d,'#'+key,base/'demo.html')
            wait(lambda:d.js("document.getElementById('status').textContent")=='Running offline')
            offline(d)
            prompt,seed=get(base/'demo.json')['spec']['examples'][0]
            assert d.js("document.querySelector('#prompt').value")==prompt
            assert d.js("document.querySelector('#seed').value")==str(seed)
            assert d.js("document.querySelector('#art').textContent").startswith(prompt+'|')
            old[key]=[prompt,seed]
            print('Earlier editor',key,'ready offline',flush=True)
        return dict(offline=True,home=True,extracted=True,linkedProof=True,matchedInputs=2,toggle=True,earlier=old)
def run():
    profiles=CHECKS/'profiles'
    profiles.mkdir(parents=True,exist_ok=True)
    for name in ('VARPLAIN_PROFILES','TEMP','TMP','TMPDIR'):os.environ[name]=str(profiles)
    tempfile.tempdir=str(profiles)
    receipt=get(RECEIPT)
    assert digest(INDEX)==receipt['index']==digest(HOME/INDEX.name)
    if SOLIS:assert digest(CHANGE)==receipt['comparison']
    assert navigation(INDEX.read_bytes(),receipt['newer'])==receipt['links']
    assert verify_tiers()==receipt['tiers']
    for name,r in receipt['sheets'].items():
        assert digest(D/(name+'.png'))==r['png'] and digest(D/(name+'.json'))==r['manifest']
    items,m,lines,images=sources()
    assert memberhashes(items)==receipt['members']
    report=dict(index=receipt['index'],zip=receipt['zip'],links=len(receipt['links']))
    with tempfile.TemporaryDirectory(prefix='detached copy ',dir=CHECKS) as t:
        folder=Path(t)/STEM
        assert verify_zip(ZIP,receipt['members'],folder)==receipt['zip']
        print('Extracted, compared checksums and local links',flush=True)
        for engine in ('chrome','firefox'):
            report[engine]=smoke_browser(engine,receipt,folder,m,lines,images)
            save(CHECKS/(engine+'.json'),report[engine])
        report['editor']=editor(folder,lines,m)
        if SOLIS:report['editorChrome']=editor(folder,lines,m,'chrome')
    assert digest(INDEX)==receipt['index'] and digest(ZIP)==receipt['zip']['sha256']
    save(CHECKS/'verified.json',report)
    print('Private kit verified',receipt['zip'],flush=True)
if __name__=='__main__':run()
