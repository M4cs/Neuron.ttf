"""End-to-end checks of live editing using the real offline TTF specimen."""
from wide_demo import *
from playwright.sync_api import sync_playwright

def test(out):
    manifest=read(out/'manifest.json')
    assert digest(out/'Wide.html')==manifest['editor']['sha256']
    p0,p1,p2=[e['prompt']for e in manifest['examples']][:3]
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=os.getenv('CHROME_EXE','C:/Program Files/Google/Chrome/Application/chrome.exe'),
         headless=True,args=['--disable-background-networking','--disable-extensions','--disable-sync',
         '--host-resolver-rules=MAP * ~NOTFOUND','--proxy-server=127.0.0.1:9'])
        report=[]
        for width in (390,1440):
            pg=b.new_page(viewport=dict(width=width,height=920),offline=True,device_scale_factor=1)
            errors=[]
            pg.on('pageerror',lambda e:errors.append(str(e)))
            pg.goto((out/'Wide.html').as_uri())
            pg.evaluate('document.fonts.ready')
            pg.evaluate("""() => {window.writes=0;new MutationObserver(rows=>window.writes+=rows.length)
                .observe(document.getElementById('ink'),{characterData:true,subtree:true,childList:true})}""")
            prompt=pg.locator('#prompt');seed=pg.locator('#seed')
            live=pg.locator('#livePreview')
            def line():return pg.locator('#ink').text_content()
            def writes():return pg.evaluate('window.writes')
            def ready(s):
                pg.wait_for_function("s=>document.querySelector('#ink').textContent.startsWith(s+'|')",arg=s,timeout=4500)
            assert live.is_checked()
            before=line().split('|')[1];t0=time.perf_counter()
            prompt.fill(p0);prompt.fill(p2);prompt.fill(p1+' ')
            ready(p1)
            ms=round(1000*(time.perf_counter()-t0))
            assert line().split('|')[1]==before and writes()==1
            assert prompt.input_value()==p1+' ' and prompt.evaluate('e=>document.activeElement===e && e.selectionStart===e.value.length')
            seed.fill('0042')
            pg.wait_for_function("s => document.getElementById('currentSeed').textContent===s",arg='Seed 42',timeout=4000)
            assert seed.input_value()=='0042'
            v=line()
            assert writes()==2
            prompt.fill('');pg.wait_for_timeout(340)
            assert line()==v and writes()==2
            prompt.fill('qzxv blorp');pg.wait_for_timeout(340)
            assert line()==v and writes()==2
            # IME interim strings and a manual switch during debounce must not render.
            prompt.dispatch_event('compositionstart');prompt.fill(p2);pg.wait_for_timeout(320)
            assert line()==v
            prompt.dispatch_event('compositionend');ready(p2)
            assert writes()==3
            prompt.evaluate("""(el,val)=>{el.value=val;el.dispatchEvent(new InputEvent('input',{bubbles:true}));document.getElementById('livePreview').click()}""",p1)
            pg.wait_for_timeout(340)
            assert not live.is_checked() and writes()==3,(width,writes(),line()[:24])
            prompt.press('Enter');ready(p1);assert writes()==4
            prompt.fill(p0);live.check();ready(p0)
            assert writes()==5
            prompt.fill(p2);prompt.press('Enter');ready(p2);pg.wait_for_timeout(390)
            assert writes()==6 and not errors
            assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth')
            report.append(dict(width=width,edits=6,firstMs=ms))
            pg.close()
        b.close()
    save(out/('livecheck-'+str(time.time_ns())+'.json'),dict(manifest=digest(out/'manifest.json'),checks=report))
    print(out,report)

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('build')
    key=a.parse_args().build
    assert re.fullmatch(r'research-[a-z0-9-]+',key)
    test(OUTPUT/key)
