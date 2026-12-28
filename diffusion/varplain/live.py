"""External-only WebDriver/Playwright diagnostics. The document contains no JavaScript."""
from build import SAMPLES,sha256
import os,time,io,json,contextlib
import numpy as np
from PIL import Image
import engines

class Chrome:
    def __init__(self,p):
        self.page=p
        self.cdp=p.context.new_cdp_session(p)
    def js(self,s):return self.page.evaluate(s)
    def view(self,w,h):self.page.set_viewport_size(dict(width=w,height=h))
    def capture(self):return Image.open(io.BytesIO(self.page.screenshot())).convert('RGB')
    def at(self,x,y):self.page.mouse.click(x,y)
    def node(self,selector):
        dom=self.cdp.send('DOM.getDocument',{'depth':1})
        idx=self.cdp.send('DOM.querySelector',{'nodeId':dom['root']['nodeId'],'selector':selector})['nodeId']
        kids=self.cdp.send('DOM.describeNode',{'nodeId':idx,'depth':1})['node']['children']
        assert len(kids)==1 and kids[0]['nodeType']==3
        return kids[0]['backendNodeId']

class Firefox:
    def __init__(self,f):self.page=f
    def js(self,s):return self.page.js(s)
    def view(self,w,h):self.page.view(w,h)
    def capture(self):return self.page.capture()
    def at(self,x,y):
        moves=[dict(type='pointerMove',x=x,y=y,duration=0),dict(type='pointerDown',button=0),dict(type='pointerUp',button=0)]
        self.page.call('input.performActions',context=self.page.ctx,actions=[dict(type='pointer',id='cursor',parameters={'pointerType':'mouse'},actions=moves)])
    def node(self,selector):
        r=self.page.call('script.evaluate',expression='document.querySelector('+json.dumps(selector)+').firstChild',
                         target={'context':self.page.ctx},awaitPromise=False)['result']
        assert r['type']=='node' and r['value']['nodeType']==3
        return r['sharedId']

@contextlib.contextmanager
def launch(engine,page):
    url=page.as_uri()
    if engine=='chrome':
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            b=pw.chromium.launch(headless=True,channel=os.environ.get('QA_BROWSER','chrome'),args=['--disable-extensions'],ignore_default_args=['--no-sandbox'],timeout=18000)
            try:
                ctx=b.new_context(java_script_enabled=False,viewport=dict(width=1440,height=1040),device_scale_factor=1)
                p=ctx.new_page();p.set_default_timeout(15000)
                errors=[]
                p.on('pageerror',lambda e:errors.append(str(e)))
                p.on('console',lambda m:errors.append(m.text[:220]) if m.type=='error' else None)
                p.goto(url,wait_until='load')
                p.evaluate('document.fonts.ready.then(()=>true)')
                yield Chrome(p),b.version
                assert not errors,errors
            finally:b.close()
    else:
        with engines.session() as f:
            f.view(1440,1040);f.load(url);f.ready()
            yield Firefox(f),f.info['capabilities']['browserVersion']

def status(driver):
    return json.loads(driver.js("""JSON.stringify((()=>{
      const box=document.querySelector('.viewer')
      const a=[...box.querySelectorAll('article')].filter(t=>t.getClientRects().length)
      const pre=a[0].querySelector('pre'),style=getComputedStyle(pre)
      const region=t=>t.getBoundingClientRect().toJSON()
      return {name:a[0].id,visible:a.length,screen:region(a[0].querySelector('.screen')),
       step:document.querySelector('[name=step]:checked').value,axis:style.fontVariationSettings,
       family:style.fontFamily,select:style.userSelect,mode:document.querySelector('#raw').checked,
       width:innerWidth,pageWidth:document.documentElement.scrollWidth,
       controls:[...document.querySelectorAll('.tools label')].every(t=>region(t).right<=region(box).right+.5 && region(t).left>=region(box).left-.5),
       scripts:document.scripts.length,disabled:matchMedia('(scripting: none)').matches,fonts:Array.from(document.fonts,t=>t.status)}
    })())"""))

def click(driver,selector):
    box=json.loads(driver.js('JSON.stringify(document.querySelector('+json.dumps(selector)+').getBoundingClientRect())'))
    assert box['height']>0 and box['width']>0
    driver.at(round(box['x']+box['width']/2),round(box['y']+box['height']/2))
    time.sleep(.055)

def probe(engine,folder,save,stamp,frames,lines,quick,samples=SAMPLES):
    checks=[];textChecks=[];widths=[];t=stamp['steps']
    mode='quick' if quick else 'complete'
    print(engine,mode,flush=True)
    with launch(engine,folder/'index.html') as (d,version):
        initial=status(d);print(version,initial,flush=True)
        assert initial['disabled'] and initial['scripts']==0 and initial['fonts']==['loaded']
        assert initial['family']=='Neuron' and int(initial['step'])==t
        assert initial['name']==samples[0][0] and initial['visible']==1
        assert json.loads(d.js('JSON.stringify(Array.from(document.querySelectorAll("pre"),e=>e.textContent))'))==lines
        d.capture().save(save/(engine+'-desktop.png'))
        for width,height in [(1440,1040),(408,1312)]:
            d.view(width,height);time.sleep(.15)
            batch=samples[:1] if quick else samples
            for j,(name,caption,seed) in enumerate(batch):
                click(d,'#pick-'+name)
                pre='#'+name+' pre'
                assert d.js('document.querySelector('+json.dumps('#'+name+' .cap strong')+').textContent')==caption
                assert d.js('document.querySelector('+json.dumps('#'+name+' .cap small')+').textContent')=='Seed '+str(seed)
                key=d.node(pre)
                steps=[0,max(1,t//2),t] if quick else range(t+1)
                for k in steps:
                    click(d,'#step-'+str(k))
                    state=status(d)
                    assert state['disabled'] and not state['mode'] and state['name']==name and state['visible']==1
                    assert state['family']=='Neuron' and int(state['step'])==k and state['axis'].split()[-1]==str(k),state
                    shot=d.capture()
                    b=state['screen']
                    bounds=[b[key] for key in ['x','y','width','height']]
                    assert all(abs(x-round(x))<.01 for x in bounds),bounds
                    x,y,w,h=map(round,bounds)
                    assert w==(768 if width==1440 else 384) and 2*w==3*h,b
                    crop=np.asarray(shot)[y:y+h,x:x+w]
                    truth=frames[name,k]
                    fact=w//truth.shape[1]
                    assert fact>0 and h==fact*truth.shape[0]
                    want=truth.repeat(fact,axis=0).repeat(fact,axis=1)
                    delta=np.abs(crop.astype('i2')-want).max(axis=2)
                    count=int((delta>0).sum());peak=int(delta.max())
                    checks.append(dict(width=width,scene=name,step=k,pixels=w*h,mismatch=count,peak=peak,
                                       centers=int((delta[fact//2::fact,fact//2::fact]!=0).sum()),sha=sha256(crop.tobytes()).hexdigest()))
                    if count:
                        print('Mismatch',checks[-1],flush=True)
                        if len([q for q in checks if q['mismatch']])<3:shot.save(save/(engine+'-failure'+str(width)+'-'+str(k)+'.png'))
                    if name=='pelican' and k==t//2 and width==1440:shot.save(save/(engine+'-half.png'))
                # A click on the caption clears any retained selection from the previous size.
                click(d,'#'+name+' .cap')
                click(d,'#raw')
                plain=status(d)
                assert plain['mode'] and plain['family']!='Neuron' and plain['select']=='all',plain
                assert key==d.node(pre)
                if j==0 and width==1440:d.capture().save(save/(engine+'-text.png'))
                click(d,pre)
                selected=d.js('window.getSelection().toString()')
                assert selected==lines[j],(engine,name,width,len(selected),len(lines[j]),repr(selected[:26]),repr(selected[-16:]))
                click(d,'#raw')
                assert d.node(pre)==key and status(d)['family']=='Neuron'
                assert d.js('document.querySelector('+json.dumps(pre)+').textContent')==lines[j]
                restored=np.asarray(d.capture())[y:y+h,x:x+w]
                assert np.array_equal(restored,crop),(engine,name,width,'failed to restore after selection')
                textChecks.append(dict(scene=name,width=width,identicalNode=True,restored=True,selectedCharacters=len(selected)))
            print(engine,width,'checked',len(checks),'frames and',len(textChecks),'full selections',flush=True)
        click(d,'#pick-'+samples[0][0])
        for w in (320,360,390,412,480,645,646,768,900,901,1024,1215,1216,1280,1440):
            d.view(w,960);time.sleep(.08)
            state=status(d)
            assert state['controls'] and state['pageWidth']<=w and state['screen']['right']<=w,state
            if w==390:d.capture().save(save/(engine+'-mobile.png'))
            widths.append(w)
    return dict(browser=engine,version=version,mode=mode,pageSHA256=stamp['page'],fontSHA256=stamp['ttf'],fileURL=True,
                scriptingDisabled=initial['disabled'],scriptTags=0,viewportWidths=widths,framesChecked=len(checks),
                samplePixels=sum(c['pixels'] for c in checks),pixelMismatch=sum(c['mismatch'] for c in checks),
                centerMismatch=sum(c['centers'] for c in checks),selections=textChecks,frames=checks)
