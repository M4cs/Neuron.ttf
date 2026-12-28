"""Local-only Sky parity in real Chrome and Firefox. No page style overrides."""
from pathlib import Path
import io
import json
import sys
from urllib.parse import urlencode
from PIL import Image
import numpy as np
from audit import read,here,hb
from check import Font
from hashlib import sha256
import time
sys.path.insert(0,str(here.parents[1]/'qa'))
from browser import browser,local,goto,resize,assertFit
import firecheck
def digest(data):return sha256(data).hexdigest()

def measure(shot, field, zoom, target):
    # Use actual on-screen samples and fractional CSS bounds. Check uniformly
    # colored neighborhoods separately to catch grid seams between centers.
    pixels=np.asarray(shot.convert('RGB'),dtype=np.int16)
    x0,y0,w,h=(field[k]*zoom for k in ['x','y','width','height'])
    height,width=target.shape[:2]
    xx=np.floor(x0+(np.arange(width)+.5)*w/width).astype(int)
    yy=np.floor(y0+(np.arange(height)+.5)*h/height).astype(int)
    assert xx[0]>=0 and yy[0]>=0 and yy[-1]<pixels.shape[0] and xx[-1]<pixels.shape[1],(field,xx[-1],yy[-1])
    centers=pixels[yy[:,None],xx]
    delta=np.abs(centers-target).max(axis=2)
    cols=((np.arange(pixels.shape[1])+.5-x0)*width/w).astype(int).clip(0,width-1)
    rows=((np.arange(pixels.shape[0])+.5-y0)*height/h).astype(int).clip(0,height-1)
    flat=np.ones((height,width),bool)
    for dy in [-1,0,1]:
        for dx in [-1,0,1]:
            flat&=(target==np.roll(target,(dy,dx),axis=(0,1))).all(axis=2)
    flat[[0,-1]]=False
    flat[:,[0,-1]]=False
    y,x=np.where(flat[rows[:,None],cols])
    assert len(y)>100
    errors=np.abs(pixels[y,x]-target[rows[y],cols[x]]).max(axis=1)
    return dict(centers=int(delta.size),different=int((delta>0).sum()),centerErrors=int((delta>4).sum()),
                centerPeak=int(delta.max()),flat=len(y),gaps=int((errors>4).sum()),flatPeak=int(errors.max()))

def wait_for(p, js):
    end=time.monotonic()+14
    while time.monotonic()<end:
        if p.evaluate('() => Boolean('+js+')'):return
        p.wait_for_timeout(80)
    raise AssertionError(js)

def line(phrase,layout=0,coarse=0,fine=0):
    chars='ABCDEFGHIJKLMNOPQRSTUVWXYZ234567'
    def expand(seed):
        x=(seed^0xa5366b4d)&0xffffffff
        for i in range(3845):
            x^=(x<<13)&0xffffffff
            x^=x>>17
            x^=(x<<5)&0xffffffff
            if i>=5:yield chars[x>>27]
    a,b=list(expand(coarse)),list(expand(fine))
    for row in range(16):
        for j in range(24):
            k=240*row+6*j
            b[k:k+2]=a[k:k+2]
    return phrase+'|'+chars[layout]+''.join(b)+'.'

class Lab:
    def __init__(self, name, engine):
        self.root,self.m,model=read(name)
        self.folder=self.root/'checks'
        self.folder.mkdir(exist_ok=True)
        self.fonts={192:Font(model/'Sky.ttf')}
        self.engine=engine
        self.rows=[]
        self.first=line(self.m['first'])
        self.other=line(self.m['prompts'][-1],7,123456789,999999999)
        stem='Neuron-'+self.m['name'].replace(' ','-')
        self.editor=(self.root/(stem+'.html')).as_uri()
        self.proof=(self.root/(stem+'-proof.html')).as_uri()

    def record(self, screenshot, stage, zoom, text, w, step, label, keep=False):
        font = self.fonts[w]
        rgb = np.array(font.meta['palette'],np.int16)[font.shape(text,step)]
        values = measure(screenshot, stage, zoom, rgb)
        row = dict(label=label, width=w, passIndex=step, viewport=screenshot.width/zoom,
                   dpr=zoom, lineDigest=digest(text.encode()), **values)
        self.rows.append(row)
        if keep or values['different'] or values['gaps']:
            target = self.folder / f'{self.engine}-{label}-{w}-{step}.png'
            screenshot.save(target)
        if values['different'] or values['gaps']:
            print('Mismatch',row,'CSS bounds',stage,flush=True)

    def report(self):
        items = self.rows
        stats = {k:sum(row[k] for row in items) for k in ('centers','different','centerErrors','flat','gaps')}
        summary = dict(browser=self.engine, version=self.version, frames=len(items),
                       source=self.m['transport']['source'], **stats, samples=items)
        report = self.folder / f'{self.engine}.json'
        report.write_text(json.dumps(summary,indent=2)+'\n', encoding='utf8',newline='\n')
        print(self.engine, self.version, len(items),'frames',stats,flush=True)
        assert not stats['gaps'] and not stats['centerErrors']
        assert not stats['different']

    def chrome(self):
        def page(ctx, url, w=1440, h=920):
            p=ctx.new_page()
            p.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{async writeText(t){window.written=t}}})")
            p.set_viewport_size(dict(width=w,height=h))
            p.set_default_timeout(30000)
            goto(p,url)
            assert p.locator('pre').count()==1 and p.locator('canvas,img,video,iframe').count()==0
            if url.endswith('proof.html'):
                assert p.locator('script').count()==0
                assert p.locator('#art').get_attribute('contenteditable')=='plaintext-only'
            else:
                p.locator('#loader').wait_for(state='hidden')
            return p

        def snap(text, w, n, label, keep=False):
            if p.locator('#loader').count():p.locator('#loader').wait_for(state='hidden')
            p.evaluate("document.fonts.ready.then(()=>true)")
            p.wait_for_timeout(70)
            art = p.locator('#art')
            assert art.text_content()==text,label
            family, step=art.evaluate("e=>[getComputedStyle(e).fontFamily,getComputedStyle(e).getPropertyValue('--pass').trim()]")
            assert family=='Sky' and int(step)==n,(family,step,n,w)
            img=Image.open(io.BytesIO(p.screenshot()))
            self.record(img, p.locator('.stage').bounding_box(), p.evaluate('devicePixelRatio'),text,w,n,label,keep)

        def matrix(label, proof=False):
            saved = p.locator('#art').element_handle()
            for n in range(17):
                p.locator('#s'+str(n) if proof else f'[data-step="{n}"]').click()
                snap(self.first,192,n,label,n in (4,8,16))
                assert saved.evaluate("e=>e===document.querySelector('pre')")
            if proof:
                p.locator('#raw').check()
                assert 'Plex' in p.locator('#art').evaluate("e=>getComputedStyle(e).fontFamily")
                p.locator('#art').fill(self.other)
                p.locator('#raw').uncheck()
                snap(self.other,192,16,label+'-edited',True)
            print(label,'all PLAY steps',flush=True)

        with local(self.root/'site') as base:
            with browser() as (ctx,errors):
                self.version=ctx.browser.version
                p=page(ctx,base)
                matrix('site')
                self.actions(p,base,snap)
                goto(p,self.editor)
                p.locator('#loader').wait_for(state='hidden')
                assert p.locator('#share').is_hidden()
                for w,h in [(1440,900),(1366,768),(1280,720),(1024,768),(850,1080),(768,1024),(430,932),(390,844),(360,800),(320,568)]:
                    resize(p,w,h)
                    assert assertFit(p)
                    view=p.locator('.viewer').bounding_box()
                    assert view['y']+view['height']<=h+1,(w,h,view)
                    if w in [1440,390,320]:
                        snap(self.first,192,16,f'offline-{w}',True)
                resize(p,1440,920)
                p.locator('#prompt').fill(self.m['prompts'][-1])
                p.locator('#coarse').fill('123456789')
                p.locator('#fine').fill('999999999')
                p.locator('#layout').select_option('7')
                p.locator('#generate').click()
                p.locator('[data-step="5"]').click()
                snap(self.other,192,5,'offline-edited')
                assert not errors,errors
            with browser({'java_script_enabled':False}) as (ctx,errors):
                p=page(ctx,self.proof)
                matrix('proof',True)
                goto(p,base+'proof.html')
                assert p.locator('script').count()==0
                snap(self.first,192,16,'site-proof')

                assert not errors,errors
            for w,h,dpr in [(390,844,2),(390,844,3),(1280,820,1.25),(1440,920,2)]:
                with browser({'device_scale_factor':dpr}) as (ctx,errors):
                    p=page(ctx,base,w,h)
                    snap(self.first,192,16,f'site-{w}-{dpr}')

                    assert not errors,errors

    def actions(self,p,base,snap):
        prompt=p.locator('#prompt')
        seed=p.locator('#coarse')
        def submit(words):
            prompt.fill(words);p.locator('#generate').click()
        submit('a silver toad reading')
        assert prompt.get_attribute('aria-invalid')=='true'
        assert p.locator('#art').text_content()==self.first
        phrase=self.m['prompts'][1]
        submit('   '+phrase.upper().replace(' ','  ')+' ')
        assert p.locator('#clean').is_visible() and p.locator('#art').text_content()==self.first
        p.locator('#clean').click()
        assert prompt.input_value()==phrase
        seed.fill('-1')
        p.locator('#generate').click()
        assert seed.get_attribute('aria-invalid')=='true'
        seed.fill('5218')
        prompt.press('Enter')
        sample=line(phrase,0,5218,0)
        snap(sample,192,16,'typed-alias')
        p.locator('#copy').click()
        wait_for(p,"window.written?.includes('|')")
        assert p.evaluate('window.written')==sample
        p.locator('#reveal').click()
        assert 'Plex' in p.locator('#art').evaluate("e=>getComputedStyle(e).fontFamily")
        assert p.locator('#art').text_content()==sample
        p.locator('#reveal').click()
        p.locator('#prev').click()
        snap(sample,192,15,'previous')
        p.locator('#next').click()
        p.locator('#play').click()
        wait_for(p,'document.querySelector("#play.playing") && +document.querySelector("[data-step][aria-pressed=true]").dataset.step>0')
        p.locator('#play').click()
        s=p.locator('[data-step][aria-pressed=true]').get_attribute('data-step')
        assert s not in ['0','16']
        p.wait_for_timeout(600)
        assert p.locator('[data-step][aria-pressed=true]').get_attribute('data-step')==s
        p.locator('#play').click()
        wait_for(p,'document.querySelector("#play b").textContent==="Replay"')
        snap(sample,192,16,'replayed')
        p.locator('#play').press('ArrowLeft')
        p.locator('#share').click()
        wait_for(p,'window.written?.includes("#input=")')
        url=p.evaluate('window.written')
        assert url==base+'#'+urlencode({'input':phrase,'layout':0,'coarse':5218,'fine':0,'step':15}),url
        with p.expect_download() as download:
            p.locator('a[download]:visible').click()
        assert digest(download.value.path().read_bytes())==self.m['transport']['source']
        p.locator('#compare').click()
        snap(sample,192,8,'compare')
        p.locator('#compare').click()
        snap(sample,192,16,'compare')
        values={'coarse':5218,'fine':0,'layout':0}
        for key in ('layout','coarse','fine'):
            p.locator(f'[data-lock="{key}"]').click()
            assert p.locator(f'[data-shuffle="{key}"]').is_disabled()
        assert p.locator('#shuffle').is_disabled()
        for key in ('layout','coarse','fine'):
            p.locator(f'[data-lock="{key}"]').click()
            p.locator('#shuffle').click()
            prior=values[key]
            values[key]=int(p.locator('#'+key).input_value())
            assert values[key]!=prior
            snap(line(phrase,**values),192,16,'only-'+key)
            p.locator(f'[data-lock="{key}"]').click()
        p.locator('#reset').click()
        assert p.locator('#art').text_content()==self.first
        for key in ('layout','coarse','fine'):
            p.locator(f'[data-shuffle="{key}"]').click()
            assert int(p.locator('#'+key).input_value())!=0
        p.locator('#reset').click()
        for i in range(4):
            b=p.locator('.example').nth(i)
            b.click()
            assert b.get_attribute('aria-pressed')=='true'
            snap(line(prompt.input_value()),192,16,'example-'+str(i),True)
        for i,slots in enumerate(self.m['axes']):
            for value in slots:
                p.locator('#pick-'+str(i)).select_option(value)
                text=prompt.input_value()
                assert text in self.m['prompts']
                assert p.locator('#art').text_content()==line(text)
        snap(line(prompt.input_value()),192,16,'pickers')
        p.locator('#browse').click()
        assert p.locator('.entry:visible').count()==len(self.m['prompts'])
        p.locator('#search').fill('nonexistent')
        assert p.locator('.entry:visible').count()==0
        p.locator('#search').fill(phrase)
        p.locator('#search').press('Enter')
        assert prompt.input_value()==phrase
        snap(line(phrase),192,16,'guide')
        p.goto(url)
        p.locator('[data-step="15"][aria-pressed=true]').wait_for()
        snap(sample,192,15,'restored-link')
        if p.locator('#expand').is_visible():
            p.locator('#expand').click()
            wait_for(p,'document.fullscreenElement!==null')
            p.locator('#expand').click()
            wait_for(p,'!document.fullscreenElement')
        print('Independent locks and seeds, layout, prompt syntax, guide, replay, download and clipboard tested.',flush=True)

    def firefox(self):
        firecheck.out=self.folder
        with local(self.root/'site') as base,firecheck.session() as f:
            self.version=f.info['capabilities']['browserVersion']
            def click(selector):
                f.js('document.querySelector('+json.dumps(selector)+').click()')
            def snap(text,w,n,label,keep=False):
                f.ready()
                assert f.js('document.querySelector("#art").textContent')==text
                css='getComputedStyle(document.querySelector("#art"))'
                assert f.js(css+'.fontFamily')=='Sky'
                assert int(f.js(css+'.getPropertyValue("--pass")'))==n
                img=f.capture()
                self.record(img,f.region('.stage'),img.width/f.js('window.innerWidth'),text,w,n,label,keep)
            f.view(1440,920,1)
            for label,url in [('proof',self.proof),('offline',self.editor),('site',base),('site-proof',base+'proof.html')]:
                f.load(url)
                f.ready()
                assert f.js('document.querySelectorAll("pre").length')==1
                assert f.js('document.querySelectorAll("img,canvas,video,iframe").length')==0
                proof='proof' in label
                if proof:assert f.js('document.scripts.length')==0
                for n in (range(17) if label in ['proof','site'] else [16]):
                    click('#s'+str(n) if proof else '[data-step="'+str(n)+'"]')
                    snap(self.first,192,n,label,n in (4,8,16))
                if label=='proof':
                    click('#raw')
                    f.js('document.querySelector("#art").textContent='+json.dumps(self.other))
                    click('#raw')
                    snap(self.other,192,16,'proof-edited',True)
                if label=='offline':
                    for i in range(4):
                        f.js('document.querySelectorAll(".example")['+str(i)+'].click()')
                        phrase=f.js('document.querySelector("#prompt").value')
                        snap(line(phrase),192,16,'example-'+str(i))
                print('Firefox',label,'captured',flush=True)
            for w,h,dpr in [(390,844,1),(320,568,1),(390,844,2),(1440,920,2)]:
                f.view(w,h,dpr)
                f.load(self.editor)
                f.ready()
                assert f.js('document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1')
                snap(self.first,192,16,f'offline-{w}-{dpr}',True)


if __name__=='__main__':
    lab = Lab(sys.argv[1],sys.argv[2])
    assert lab.engine in ['chrome','firefox']
    getattr(lab,lab.engine)()
    lab.report()
