"""Windows Firefox offline editor regression. Interact with demo.html, never edit the model or source page."""
from native import *
from check import Font
from PIL import Image
import contextlib,base64,io,socket,subprocess,tempfile
from websockets.sync.client import connect

@contextlib.contextmanager
def session(out):
    local=out/'profiles'
    local.mkdir(parents=True,exist_ok=True)
    for env in ('VARPLAIN_PROFILES','TEMP','TMP','TMPDIR'):os.environ[env]=str(local)
    tempfile.tempdir=str(local)
    import engines
    from live import Firefox
    with tempfile.TemporaryDirectory(prefix='demo-',dir=local,ignore_cleanup_errors=True) as scratch:
        profile=Path(scratch)
        downloads=profile/'downloads';downloads.mkdir()
        # Only the WebDriver BiDi control connection is active on loopback.
        prefs={'javascript.enabled':True,'browser.offline':True,'network.manage-offline-status':False,
            'network.proxy.type':1,'network.proxy.http':'127.0.0.1','network.proxy.http_port':9,
            'network.proxy.ssl':'127.0.0.1','network.proxy.ssl_port':9,'network.proxy.no_proxies_on':'localhost,127.0.0.1',
            'network.trr.mode':5,'network.captive-portal-service.enabled':False,'network.connectivity-service.enabled':False,
            'network.dns.disablePrefetch':True,'network.prefetch-next':False,'network.predictor.enabled':False,
            'network.http.speculative-parallel-limit':0,'network.http.http3.enable':False,
            'browser.shell.checkDefaultBrowser':False,'browser.startup.page':0,'browser.aboutwelcome.enabled':False,
            'browser.startup.homepage_override.mstone':'ignore','browser.newtabpage.enabled':False,
            'app.update.auto':False,'datareporting.healthreport.uploadEnabled':False,'toolkit.telemetry.enabled':False,
            'browser.tabs.warnOnClose':False,'layout.css.devPixelsPerPx':'1.0','browser.cache.disk.enable':False,
            'browser.download.folderList':2,'browser.download.dir':str(downloads),'browser.download.useDownloadDir':True,
            'browser.download.always_ask_before_handling_new_types':False,'browser.download.start_downloads_in_tmp_dir':False,
            'browser.helperApps.neverAsk.saveToDisk':'font/ttf,application/x-font-ttf,application/octet-stream,application/font-sfnt'}
        (profile/'user.js').write_bytes(''.join('user_pref('+json.dumps(k)+','+json.dumps(v)+');\n' for k,v in prefs.items()).encode())
        with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
        with (out/'startup.log').open('wb') as log:
            process=subprocess.Popen([engines.firefox,'-headless','-no-remote','-offline','-profile',str(profile),
                '--remote-debugging-port',str(port),'about:blank'],stdout=log,stderr=subprocess.STDOUT,
                creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            try:
                for _ in range(100):
                    try:
                        conn=connect('ws://127.0.0.1:%d/session'%port,open_timeout=2,proxy=None,max_size=64000000)
                        break
                    except (OSError,TimeoutError):
                        assert process.poll() is None,process.returncode
                        time.sleep(.2)
                else:raise RuntimeError('Firefox startup failed')
                with conn:
                    page=engines.Page(conn)
                    try:yield Firefox(page),downloads
                    finally:
                        try:page.call('browser.close')
                        except Exception:pass
            finally:
                try:process.wait(7)
                except subprocess.TimeoutExpired:process.terminate();process.wait(10)
                # Firefox helpers may still have open SQLite mappings briefly on Windows.
                time.sleep(2)

def text_for(spec,prompt,seed):
    x=seed^0xa5366b4d
    symbols=[]
    for i in range(4+spec['sites']*2+spec['prefix']):
        x^=(x<<13)&0xffffffff;x^=x>>17;x^=(x<<5)&0xffffffff
        if i>=4:symbols.append(spec['alphabet'][seed&31 if i==4 else x>>27])
    return prompt+'|'+''.join(symbols)+'.'
def wait_for(probe,seconds=10):
    until=time.monotonic()+seconds
    while time.monotonic()<until:
        if probe():return
        time.sleep(.07)
    raise TimeoutError('UI did not reach the expected state')

class Editor:
    def __init__(self,key):
        self.dir=bank(key)
        self.out=self.dir/'interactive-firefox'
        self.file=self.dir/'demo.html'
        self.out.mkdir(parents=True,exist_ok=True)
        manifest=json.loads((self.dir/'demo.json').read_bytes())
        self.spec=s=manifest['spec']
        assert manifest['page']==digest(self.file)
        assert s['ttfSHA256']==digest(self.dir/'Latent.ttf')
        assert s['photoCreditsSHA256']==digest(self.dir/'TF-FLOWERS-CREDITS.txt')
        self.font=Font(self.dir/'Latent.ttf')
        self.pal=np.asarray(self.font.meta['palette'],np.uint8)
        self.size=(self.font.W,self.font.H)
        self.n=s['steps']
        self.examples=s['examples']
        self.rgb={}
        self.report=dict(model=key,pageSHA256=manifest['page'],ttfSHA256=s['ttfSHA256'],tests=[],images=[],bleed=[],layouts=[])
        for (prompt,seed),receipt in zip(self.examples,manifest['checks'],strict=True):
            line=text_for(s,prompt,seed)
            assert receipt['text']==sha256(line.encode()).hexdigest()
            frame=self.font.shape(line,self.n)
            assert receipt['pixels']==sha256(frame).hexdigest()
            self.rgb[prompt,seed,self.n]=self.pal[frame]
        print('Static input, TTF and native example hashes OK',len(self.examples),flush=True)
    def values(self,js):
        return json.loads(self.d.js('JSON.stringify('+js+')'))
    def status(self):
        return self.values("""(()=>{
            const $=id=>document.getElementById(id), pre=$('art'), style=getComputedStyle(pre);
            const s=$('screen').getBoundingClientRect();
            return {prompt:$('prompt').value,seed:Number($('seed').value),step:Number($('stage').value),
              stage:$('step').textContent,axis:style.fontVariationSettings,raw:pre.classList.contains('text'),
              face:style.fontFamily,characters:pre.textContent.length,toggle:$('toggle').getAttribute('aria-pressed'),
              replay:$('replay').textContent,selected:[...document.querySelectorAll('.example[aria-pressed=true]')].map(t=>Number(t.dataset.index)),
              loaded:$('status').textContent,hint:$('hint').textContent,error:$('hint').classList.contains('error'),
              box:[s.x,s.y,s.width,s.height],script:matchMedia('(scripting:enabled)').matches,
              online:navigator.onLine,protocol:location.protocol,dpr:devicePixelRatio,viewport:[innerWidth,innerHeight],
              pageWidth:document.documentElement.scrollWidth,clientWidth:document.documentElement.clientWidth};
        })()""")
    def click(self,selector,scroll=True,delay=.13):
        bounds=self.values("""(()=>{const t=document.querySelector(%s);
            const r=t.getBoundingClientRect();if(%s&&(r.top<0||r.bottom>innerHeight))t.scrollIntoView({block:'center',behavior:'instant'});
            const b=t.getBoundingClientRect();return [b.x+b.width/2,b.y+b.height/2]})()"""%(json.dumps(selector),str(scroll).lower()))
        self.d.at(*[round(x) for x in bounds]);time.sleep(delay)
    def keys(self,chars,replace=False):
        actions=[]
        def add(key,down):
            actions.append(dict(type='keyDown' if down else 'keyUp',value=key))
        if replace:
            for key,down in [('\ue009',True),('a',True),('a',False),('\ue009',False)]:add(key,down)
        for ch in chars:add(ch,True);add(ch,False)
        self.d.page.call('input.performActions',context=self.d.page.ctx,actions=[dict(type='key',id='keyboard',actions=actions)])
        time.sleep(.08)
    def check(self,title,prompt,seed,step=None,raw=False):
        if step is None:step=self.n
        state=self.status()
        assert state['script'] and state['protocol']=='file:' and state['dpr']==1,state
        assert (state['prompt'],state['seed'],state['step'])==(prompt,seed,step),(title,state)
        assert state['raw']==raw and state['toggle']==str(raw).lower(),state
        assert state['stage'].split('/')[0].strip().isdigit() and int(state['stage'].split('/')[0])==step
        if not raw:assert state['face']=='Neuron' and int(state['axis'].split()[-1])==step,state
        else:assert state['face']!='Neuron'
        assert self.d.node('#art')==self.node
        expected=text_for(self.spec,prompt,seed)
        actual=self.d.js("document.getElementById('art').textContent")
        assert actual==expected,(title,len(actual),len(expected))
        assert state['selected']==[j for j,(p,s) in enumerate(self.examples) if (p,s)==(prompt,seed)],state
        self.report['tests'].append(dict(title=title,prompt=prompt,seed=seed,step=step,raw=raw,chars=len(actual),inputSHA256=sha256(actual.encode()).hexdigest()))
        return state
    def fill(self,prompt,seed):
        self.click('#prompt');self.keys(prompt,True)
        self.click('#seed');self.keys(str(seed),True)
        state=self.status()
        assert (state['prompt'],state['seed'])==(prompt,seed),state
        self.click('#go')
    def shot(self,name):
        shot=self.d.capture()
        shot.save(self.out/(name+'.png'))
        return np.asarray(shot)
    def scroll_art(self):
        self.d.js("document.getElementById('screen').scrollIntoView({block:'center',behavior:'instant'})")
        time.sleep(.12)
    def image_check(self,name):
        state=self.status()
        p,s,t=state['prompt'],state['seed'],state['step']
        assert not state['raw'] and not state['error']
        if (p,s,t) not in self.rgb:
            self.rgb[p,s,t]=self.pal[self.font.shape(text_for(self.spec,p,s),t)]
        ref=self.rgb[p,s,t]
        x,y,w,h=state['box']
        im=self.shot(name)
        assert min(x,y)>=0 and x+w<=im.shape[1]+1 and y+h<=im.shape[0]+1,(name,x,y,w,h)
        # Cells can be fractional. Sample their physical centers independently of their edge coverage.
        xx=(x+(np.arange(self.size[0])+.5)*w/self.size[0]).astype(int)
        yy=(y+(np.arange(self.size[1])+.5)*h/self.size[1]).astype(int)
        centers=im[yy[:,None],xx[None,:]]
        diff=np.abs(ref.astype('i2')-centers)
        # Full-frame error to a bilinear resampling of the browser's 768 × 512 source surface.
        l,u,r,b=map(round,(x,y,x+w,y+h))
        crop=im[u:b,l:r]
        output=Image.fromarray(ref).resize((768,512),Image.Resampling.NEAREST).resize((r-l,b-u),Image.Resampling.BILINEAR)
        record=dict(name=name,prompt=p,seed=s,step=t,box=state['box'],sourceCells=int(ref.shape[0]*ref.shape[1]),
            mismatchCenters=int((diff.max(2)>0).sum()),centerMAE=float(diff.mean()),resizedMAE=float(np.abs(np.asarray(output).astype('i2')-crop).mean()),
            nativeRGB=sha256(ref).hexdigest(),captureRGB=sha256(crop.tobytes()).hexdigest())
        self.report['images'].append(record)
        print(name,'centers MAE %.3f, resized MAE %.3f'%(record['centerMAE'],record['resizedMAE']),flush=True)
    def bleed(self,label):
        x,y,w,h=self.status()['box']
        orig=self.d.js("document.getElementById('screen').getAttribute('style')")
        def color(rgb):
            self.d.js("document.getElementById('screen').style.setProperty('background-color',"+json.dumps(rgb)+",'important')")
            time.sleep(.1)
            shot=np.asarray(self.d.capture())
            return shot[round(y)+3:round(y+h)-3,round(x)+3:round(x+w)-3]
        try:
            a=color('#000');b=color('#fff')
        finally:
            self.d.js("document.getElementById('screen').removeAttribute('style')" if orig is None else
                "document.getElementById('screen').setAttribute('style',"+json.dumps(orig)+")")
        delta=np.abs(a.astype('i2')-b)
        stats=dict(name=label,box=[x,y,w,h],pixels=a.shape[0]*a.shape[1],changed=int((delta.max(2)>2).sum()),
            meanChange=float(delta.mean()),peakChange=int(delta.max()))
        print('Background sensitivity',label,stats['changed'],'of',stats['pixels'],flush=True)
        self.report['bleed'].append(stats)

    def open(self,d):
        self.d=d
        d.view(1440,1050)
        d.page.load(self.file.as_uri());d.page.ready()
        wait_for(lambda:self.d.js("document.getElementById('status').textContent")=='Running offline')
        self.node=d.node('#art')
        state=self.check('default',*self.examples[0])
        self.report.update(version=d.page.info['capabilities']['browserVersion'],offline=not state['online'],scriptEnabled=state['script'])
        print('Browser',self.report['version'],'navigator.onLine',state['online'],'default',state['prompt'],state['seed'],flush=True)
        self.image_check('desktop')
        self.bleed('desktop')
    def download(self,downloads):
        info=self.values("""(()=>{const a=document.querySelector('#ttf');
          const s=document.styleSheets[0].cssRules[0].style.getPropertyValue('src');
          return {name:a.download,valid:a.href.startsWith('data:font/ttf;base64,'),same:s.includes(a.href),length:a.href.length}})()""")
        assert info['valid'] and info['same'] and info['name'].lower().endswith('.ttf'),info
        self.d.js("window.scrollTo(0,0)");time.sleep(.1)
        self.click('#ttf')
        path=downloads/info['name']
        wait_for(lambda:path.is_file() and path.stat().st_size==(self.dir/'Latent.ttf').stat().st_size,seconds=12)
        info['sha256']=digest(path)
        assert info['sha256']==self.report['ttfSHA256']
        info.update(downloadBytes=path.stat().st_size)
        print('Download verified',info['name'],info['downloadBytes'],flush=True)
        self.report['download']=info

    def playback(self):
        p,s=self.examples[0]
        self.click('#toggle')
        self.check('show text',p,s,raw=True);self.shot('text')
        self.click('#toggle');self.check('show image',p,s)
        self.click('#stage');self.keys('\ue011')
        self.check('slider home',p,s,0)
        self.image_check('stage-0')
        self.keys('\ue014'*8);self.check('slider middle',p,s,8)
        self.image_check('stage-8')
        self.keys('\ue010');self.check('slider end',p,s,self.n)
        self.d.js("""(()=>{window.__probe=[];new MutationObserver(()=>{
          window.__probe.push([Number(document.getElementById('stage').value),performance.now()])})
          .observe(document.getElementById('step'),{subtree:true,characterData:true,childList:true})})()""")
        self.click('#replay',delay=.4)
        self.click('#replay',delay=.1)
        pause=self.status()
        assert 'Replay' in pause['replay'] and 0<pause['step']<self.n,pause
        time.sleep(.35)
        assert self.status()['step']==pause['step']
        self.check('pause replay',p,s,pause['step'])
        self.click('#replay',delay=.1)
        wait_for(lambda:'Replay' in self.d.js("document.getElementById('replay').textContent"),seconds=18)
        self.check('replay restored',p,s)
        marks=self.values('window.__probe')
        unique=[v[0] for i,v in enumerate(marks) if i==0 or marks[i-1][0]!=v[0]]
        assert unique==list(range(self.n+1)),marks
        self.report['replay']=dict(steps=unique,pausedAt=pause['step'],observedIncludingPauseMs=round(marks[-1][1]-marks[0][1]))
        print('Slider, text and replay OK',self.report['replay'],flush=True)
    def editor(self):
        p,s=self.examples[0]
        self.click('#prev')
        self.check('previous seed',p,(s-1)&0xffffffff)
        self.click('#next');self.check('next seed',p,s)
        self.fill('a sunflower closeup',123)
        self.check('new typed prompt','a sunflower closeup',123)
        self.image_check('typed')
        self.fill('a field of tulips',0)
        self.check('field prompt','a field of tulips',0)
        self.click('#prev');self.check('wrap previous','a field of tulips',4294967295)
        self.click('#next');self.check('wrap next','a field of tulips',0)
        previous=self.d.js("document.getElementById('art').textContent")
        self.fill('a bicycle',185)
        st=self.status()
        assert st['error'] and self.d.js("document.getElementById('art').textContent")==previous
        self.report['unknownPreserved']=True
        self.report['unknownHint']=st['hint']
        print('Prompt, seed, wrap and unknown case passed',flush=True)
        for j,(prompt,seed) in enumerate(self.examples):
            self.click('.example[data-index="'+str(j)+'"]')
            self.check('example '+str(j),prompt,seed)
            self.scroll_art()
            self.image_check('example-%02d'%j)
        self.click('.example[data-index="0"]')
        self.check('return to default',p,s)
    def layout(self,width,height=1150):
        self.d.view(width,height)
        self.d.js("window.scrollTo(0,0)")
        time.sleep(.24)
        state=self.check('viewport '+str(width),*self.examples[0])
        rows=self.values("""[...document.querySelectorAll('header,nav,#ttf,#seed,#prompt,#go,#stage,#step,#toggle,#replay,#copy,.example,.caption,.paper,footer')]
          .filter(n=>n.getClientRects().length).map(n=>{const b=n.getBoundingClientRect(); return {
            name:n.id||n.className||n.tagName,x:b.x,w:b.width,right:b.right,content:n.scrollWidth,client:n.clientWidth};})""")
        clipped=[row['name'] for row in rows if row['x']<-.5 or row['right']>state['clientWidth']+.5]
        crowded=[row['name'] for row in rows if row['name'] in ['ttf','go','toggle','step','replay'] and row['content']-row['client']>2]
        self.report['layouts'].append(dict(width=width,client=state['clientWidth'],page=state['pageWidth'],box=state['box'],clipped=clipped,crowded=crowded))
        if width in [320,390,768,1024]:
            if state['box'][1]+state['box'][3]>height:self.scroll_art()
            self.image_check('viewport-'+str(width))
            self.bleed('viewport-'+str(width))
        if width==390:
            self.click('#toggle')
            self.check('mobile show text',*self.examples[0],raw=True)
            self.shot('narrow-text')
            self.click('#toggle')
            self.click('.example[data-index="2"]')
            self.check('mobile select',*self.examples[2]);self.scroll_art()
            self.image_check('narrow-example')
            self.click('.example[data-index="0"]')
            self.check('mobile return',*self.examples[0])
        if clipped or crowded or state['pageWidth']>state['clientWidth']:
            print('Layout discrepancy',self.report['layouts'][-1],flush=True)
    def run(self):
        start=time.perf_counter()
        try:
            with session(self.out) as (d,downloads):
                self.open(d)
                assert self.report['offline']
                self.playback()
                self.editor()
                for width in [320,360,375,390,412,428,505,506,645,768,900,901,1024,1216,1440]:
                    self.layout(width)
                self.download(downloads)
                resources=self.values("performance.getEntriesByType('resource').filter(x=>/^https?:/.test(x.name)).map(x=>x.name)")
                assert not resources and not d.js('navigator.onLine')
                self.report['httpResources']=resources
                self.report['measuredInteriorPixels']=sum(r['pixels'] for r in self.report['bleed'])
                self.report['changedInteriorPixels']=sum(r['changed'] for r in self.report['bleed'])
                self.report['geometryAlerts']=[x for x in self.report['layouts'] if x['clipped'] or x['crowded'] or x['page']>x['client']]
                self.report['completed']=True
                print('Checked',len(self.report['tests']),'interaction states,',len(self.report['images']),'native RGB comparisons,',
                      len(self.report['layouts']),'widths. Changed interiors',self.report['changedInteriorPixels'],'of',self.report['measuredInteriorPixels'],flush=True)
        finally:
            self.report['elapsedSeconds']=round(time.perf_counter()-start,3)
            save(self.out/('report.json' if self.report.get('completed') else 'incomplete.json'),self.report)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('model',nargs='?',default='studio')
    args=p.parse_args()
    Editor(args.model).run()

