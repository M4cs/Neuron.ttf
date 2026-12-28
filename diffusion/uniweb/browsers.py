"""Local-only Unified parity in real Chrome and Firefox. No page style overrides."""
from pathlib import Path
import io
import json
import sys
from urllib.parse import urlencode
from PIL import Image
import numpy as np
from validate import config, digest, Font, line
from verify import measure, browser, local, goto, resize, assertFit, wait_for
import firecheck

class Lab:
    def __init__(self, name, engine):
        self.root, self.folder, self.m, folders = config(name)
        self.fonts = {w: Font(folder/'Latent.ttf') for w,folder in folders.items()}
        self.engine = engine
        self.rows = []
        self.first = line(self.m['first'], self.m['seed'], True)
        self.other = line(self.m['cases'][4]['prompt'], 999999999, True)
        self.editor = (self.root/'Neuron-Unified.html').as_uri()
        self.proof = (self.root/'Neuron-Unified-proof.html').as_uri()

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
                       sources={w:v['source'] for w,v in self.m['models'].items()}, **stats, samples=items)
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
                assert p.locator('.allScenes').get_attribute('href') in ['gallery.html','Neuron-Unified-gallery.html']
            return p

        def snap(text, w, n, label, keep=False):
            if p.locator('#loader').count():p.locator('#loader').wait_for(state='hidden')
            p.evaluate("document.fonts.ready.then(()=>true)")
            p.wait_for_timeout(70)
            art = p.locator('#art')
            assert art.text_content()==text,label
            family, step=art.evaluate("e=>[getComputedStyle(e).fontFamily,getComputedStyle(e).getPropertyValue('--pass').trim()]")
            assert family=='Unified'+str(w) and int(step)==n,(family,step,n,w)
            img=Image.open(io.BytesIO(p.screenshot()))
            self.record(img, p.locator('.stage').bounding_box(), p.evaluate('devicePixelRatio'),text,w,n,label,keep)

        def matrix(label, proof=False):
            saved = p.locator('#art').element_handle()
            for width in [192,96]:
                p.locator('#hi' if width==192 else '#lo').check()
                for n in range(9):
                    p.locator('#s'+str(n) if proof else f'[data-step="{n}"]').click()
                    snap(self.first,width,n,label,n in (4,8))
                    assert saved.evaluate("e=>e===document.querySelector('pre')")
            if proof:
                p.locator('#raw').check()
                assert 'Plex' in p.locator('#art').evaluate("e=>getComputedStyle(e).fontFamily")
                p.locator('#art').fill(self.other)
                p.locator('#raw').uncheck()
                snap(self.other,96,8,label+'-edited')
                p.locator('#hi').check()
                snap(self.other,192,8,label+'-edited',True)
            print(label,'both resolutions and all PLAY steps',flush=True)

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
                        snap(self.first,192,8,f'offline-{w}',True)
                resize(p,1440,920)
                p.locator('#lo').check()
                snap(self.first,96,8,'offline',True)
                p.locator('.example').nth(4).click()
                p.locator('#seed').fill('999999999')
                p.locator('#generate').click()
                p.locator('[data-step="5"]').click()
                snap(self.other,96,5,'offline-edited')
                p.locator('#hi').check()
                snap(self.other,192,5,'offline-edited')
                assert not errors,errors
            with browser({'java_script_enabled':False}) as (ctx,errors):
                p=page(ctx,self.proof)
                matrix('proof',True)
                goto(p,base+'proof.html')
                assert p.locator('script').count()==0
                snap(self.first,192,8,'site-proof')
                p.locator('#lo').check()
                snap(self.first,96,8,'site-proof')
                assert not errors,errors
            for w,h,dpr in [(390,844,2),(390,844,3),(1280,820,1.25),(1440,920,2)]:
                with browser({'device_scale_factor':dpr}) as (ctx,errors):
                    p=page(ctx,base,w,h)
                    snap(self.first,192,8,f'site-{w}-{dpr}')
                    p.locator('#lo').check()
                    snap(self.first,96,8,f'site-{w}-{dpr}')
                    assert not errors,errors

    def actions(self,p,base,snap):
        prompt=p.locator('#prompt')
        seed=p.locator('#seed')
        def submit(words):
            prompt.fill(words);p.locator('#generate').click()
        submit('a silver toad reading')
        assert prompt.get_attribute('aria-invalid')=='true'
        assert p.locator('#art').text_content()==self.first
        phrase='the blue frog steering a car in the mountains at dusk'
        submit('   '+phrase.upper().replace(' ','  ')+' ')
        assert p.locator('#clean').is_visible() and p.locator('#art').text_content()==self.first
        p.locator('#clean').click()
        assert prompt.input_value()==phrase
        seed.fill('-1')
        p.locator('#generate').click()
        assert seed.get_attribute('aria-invalid')=='true'
        seed.fill('5218')
        prompt.press('Enter')
        sample=line(phrase,5218,True)
        snap(sample,96,8,'typed-alias')
        p.locator('#copy').click()
        wait_for(p,"window.written?.includes('|')")
        assert p.evaluate('window.written')==sample
        p.locator('#reveal').click()
        assert 'Plex' in p.locator('#art').evaluate("e=>getComputedStyle(e).fontFamily")
        assert p.locator('#art').text_content()==sample
        p.locator('#reveal').click()
        p.locator('#prev').click()
        snap(sample,96,7,'previous')
        p.locator('#next').click()
        p.locator('#play').click()
        wait_for(p,'document.querySelector("#play.playing") && +document.querySelector("[data-step][aria-pressed=true]").dataset.step>0')
        p.locator('#play').click()
        s=p.locator('[data-step][aria-pressed=true]').get_attribute('data-step')
        assert s not in ['0','8']
        p.wait_for_timeout(600)
        assert p.locator('[data-step][aria-pressed=true]').get_attribute('data-step')==s
        p.locator('#play').click()
        wait_for(p,'document.querySelector("#play b").textContent==="Replay"')
        snap(sample,96,8,'replayed')
        p.locator('#play').press('ArrowLeft')
        p.locator('#share').click()
        wait_for(p,'window.written?.includes("#input=")')
        url=p.evaluate('window.written')
        assert url==base+'#'+urlencode({'input':phrase,'seed':5218,'step':7,'width':96}),url
        for width in (96,192):
            p.locator('#lo' if width==96 else '#hi').check()
            with p.expect_download() as download:
                p.locator('a[download]:visible').click()
            assert digest(download.value.path().read_bytes())==self.m['models'][str(width)]['source']
        p.locator('#shuffle').click()
        selected=int(seed.input_value())
        assert selected!=5218 and p.locator('#art').text_content()==line(phrase,selected,True)
        seed.fill('0');p.locator('#generate').click()
        for i,case in enumerate(self.m['cases']):
            if i<6:
                choice=p.locator('.example').nth(i)
                choice.click()
                assert choice.get_attribute('aria-pressed')=='true'
            else:submit(case['prompt'])
            assert prompt.input_value()==case['prompt']
            assert bool(p.locator('#readout.held').count())==case['transfer']
            snap(line(case['prompt'],0,True),192,8,'case-'+str(i),True)
        assert p.locator('.allScenes').is_visible()
        # Cycle the same camera across every pose and backdrop.
        prompt0=prompt.input_value()
        for backdrop in range(3):
            p.locator(f'[data-landscape="{backdrop}"]').click()
            for pose in range(10):
                p.locator(f'[data-pose="{pose}"]').click()
                n=10*backdrop+pose
                assert int(seed.input_value())==n
                assert p.locator('[data-pose][aria-pressed=true]').get_attribute('data-pose')==str(pose)
                assert p.locator('[data-landscape][aria-pressed=true]').get_attribute('data-landscape')==str(backdrop)
                assert p.locator('#art').text_content()==line(prompt0,n,True)
                if n in [0,1,4,9,10,20]:snap(line(prompt0,n,True),192,8,'seed-'+str(n),True)
        p.locator('#initial').click()
        assert seed.input_value()=='0'
        for actor,values in self.m['colors'].items():
            p.locator('#pick-actor').select_option(actor)
            for action,palette in values.items():
                p.locator('#pick-action').select_option(action)
                assert p.locator('#pick-color').input_value() in palette
                choices=p.locator('#pick-color option').evaluate_all('all=>all.map(e=>e.value||null)')
                assert choices==palette,(actor,action,choices,palette)
                assert p.locator('#pick-color').is_disabled()==(actor=='scene')
                assert p.locator('#art').text_content()==line(prompt.input_value(),0,True)
        for k,v in [('actor','rabbit'),('action','riding'),('color','purple'),('setting','mountains'),('light','moonlight'),('view','high side'),('setting','canal'),('light','dawn')]:
            p.locator('#pick-'+k).select_option(v)
            assert p.locator('#art').text_content()==line(prompt.input_value(),0,True)
        assert p.locator('#pick-view').input_value()=='profile' and p.locator('#pick-view').is_disabled()
        snap(line(prompt.input_value(),0,True),192,8,'pickers')
        p.locator('#pick-setting').select_option('mountains')
        assert p.locator('#pick-light').input_value()=='daylight'
        assert not p.locator('#pick-view').is_disabled()
        p.locator('#pick-action').select_option('reading')
        assert p.locator('#pick-color').input_value()!='purple'
        p.locator('#pick-actor').select_option('scene')
        assert prompt.input_value()=='reading through the mountains in daylight'
        snap(line(prompt.input_value(),0,True),192,8,'scenery')
        for tab,key,s,size in [('subject','phrase','a purple fox on a motorcycle',184),('setting','suffix','in the hills at dusk from above',52)]:
            p.locator('#browse').click()
            p.locator('[data-tab="'+tab+'"]').click()
            assert p.locator('.entry:visible').count()==size
            p.locator('#search').fill('nonexistent')
            assert p.locator('.entry:visible').count()==0
            p.locator('#search').fill(s)
            p.locator('[data-'+key+'="'+s+'"]:visible').first.click()
            assert s in prompt.input_value()
        snap(line(prompt.input_value(),0,True),192,8,'guide')
        p.goto(url)
        p.locator('[data-step="7"][aria-pressed=true]').wait_for()
        snap(sample,96,7,'restored-link')
        if p.locator('#expand').is_visible():
            p.locator('#expand').click()
            wait_for(p,'document.fullscreenElement!==null')
            p.locator('#expand').click()
            wait_for(p,'!document.fullscreenElement')
        print('All cases, all 30 pose/backdrop choices, color restrictions, guide, controls, link, TTF downloads, prompt validation, copy, playback and seed tested.',flush=True)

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
                assert f.js(css+'.fontFamily')=='Unified'+str(w)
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
                for w in [192,96]:
                    click('#hi' if w==192 else '#lo')
                    for n in (range(9) if label in ['proof','site'] else [8]):
                        click('#s'+str(n) if proof else '[data-step="'+str(n)+'"]')
                        snap(self.first,w,n,label,n in (4,8))
                if label=='proof':
                    click('#raw')
                    f.js('document.querySelector("#art").textContent='+json.dumps(self.other))
                    click('#raw')
                    snap(self.other,96,8,'proof-edited')
                    click('#hi')
                    snap(self.other,192,8,'proof-edited',True)
                if label=='offline':
                    click('#hi')
                    for i,case in enumerate(self.m['cases'][:6]):
                        f.js('document.querySelectorAll(".example")['+str(i)+'].click()')
                        snap(line(case['prompt'],self.m['seed'],True),192,8,'example-'+str(i))
                print('Firefox',label,'captured',flush=True)
            for w,h,dpr in [(390,844,1),(320,568,1),(390,844,2),(1440,920,2)]:
                f.view(w,h,dpr)
                f.load(self.editor)
                f.ready()
                assert f.js('document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1')
                snap(self.first,192,8,f'offline-{w}-{dpr}',True)
                click('#lo')
                snap(self.first,96,8,f'offline-{w}-{dpr}')

if __name__=='__main__':
    lab = Lab(sys.argv[1],sys.argv[2])
    assert lab.engine in ['chrome','firefox']
    getattr(lab,lab.engine)()
    lab.report()
