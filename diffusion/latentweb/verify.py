"""Local-only layout, UI and cell parity checks for the latent laboratory."""
from audit import arguments, config, here
from tape import line
from pathlib import Path
from hashlib import sha256
from urllib.parse import urlencode
from PIL import Image
import os, sys, io, time
import numpy as np
sys.path.insert(0,str(here.parents[1]/'qa'))
from browser import browser,local,goto,resize,assertFit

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

def inspect(shot, field, zoom, target, name, require_exact=True):
    metrics=measure(shot,field,zoom,target)
    if metrics['different'] or metrics['gaps']:
        print(name,metrics,'bounds',field,flush=True)
    assert metrics['gaps']==0, 'Seam on a solid region'
    if require_exact:assert metrics['different']==0, 'Color mismatch'
    else:assert metrics['centerErrors']==0, 'Center mismatch above raster tolerance'
    return metrics['flat']

def screen(p,font,text,n,name):
    p.evaluate("document.fonts.ready.then(()=>true)")
    p.wait_for_timeout(60)
    assert p.locator('#art').text_content()==text, name
    actual=p.locator('#art').evaluate("n=>getComputedStyle(n).getPropertyValue('--pass').trim()")
    assert actual==str(n),(actual,n)
    shot=Image.open(io.BytesIO(p.screenshot()))
    rect=p.locator('.stage').bounding_box()
    target=np.array(font.meta['palette'],np.int16)[font.shape(text,n)]
    return inspect(shot,rect,p.evaluate('window.devicePixelRatio'),target,name)

def image_checks(p,font,m,proof=False):
    # Only suppress the decorative corner crop to measure every cell.
    if font.B==2:p.locator('.viewer').evaluate("el=>el.style.borderRadius='0'")
    text=line(m['first'],m['seed'],m['structural'])
    count=flat=0
    for n in range(9):
        if proof:p.locator('#s'+str(n)).check()
        else:p.locator('[data-step="'+str(n)+'"]').click()
        flat+=screen(p,font,text,n,'proof' if proof else 'editor')
        count+=font.W*font.H
    if proof:
        p.locator('#raw').check()
        assert 'Plex' in p.locator('#art').evaluate('n=>getComputedStyle(n).fontFamily')
        sample=m['forms'][-1][0]
        other=line(sample,999999999,m['structural'])
        p.locator('#art').fill(other)
        p.locator('#raw').uncheck()
        flat+=screen(p,font,other,8,'edited proof')
        count+=font.W*font.H
    else:
        for phrase in font.meta['prompts']:
            p.locator('#prompt').fill(phrase)
            p.locator('#generate').click()
            flat+=screen(p,font,line(phrase,m['seed'],m['structural']),8,phrase)
            count+=font.W*font.H
    print('proof' if proof else 'editor',count,'cell centers and',flat,'flat pixels exact within threshold',flush=True)

def wait_for(p, js):
    end=time.monotonic()+14
    while time.monotonic()<end:
        if p.evaluate('() => Boolean('+js+')'):return
        p.wait_for_timeout(80)
    raise AssertionError(js)

def interaction(p,base,font,m):
    assert p.locator('pre').count()==1
    assert p.locator('img,canvas,video,iframe').count()==0
    field=p.locator('#prompt')
    old=p.locator('#art').text_content()
    field.fill('an unsupported cloud of green platypuses')
    p.locator('#generate').click()
    assert field.get_attribute('aria-invalid')=='true'
    assert old==p.locator('#art').text_content()
    phrase=m['forms'][2][0]
    field.fill('  '+phrase.upper().replace(' ','   ')+' ')
    p.locator('#generate').click()
    assert p.locator('#clean').is_visible()
    assert old==p.locator('#art').text_content()
    p.locator('#clean').click()
    assert field.input_value()==phrase
    p.locator('#seed').fill('-1')
    p.locator('#generate').click()
    assert p.locator('#seed').get_attribute('aria-invalid')=='true'
    p.locator('#seed').fill('5218')
    field.press('Enter')
    text=line(phrase,5218,m['structural'])
    assert field.input_value()==phrase
    screen(p,font,text,8,'typed exact variant')
    p.locator('#copy').click()
    wait_for(p,"window.written?.includes('|')")
    assert p.evaluate("window.written")==text
    p.locator('#reveal').click()
    assert 'Plex' in p.locator('#art').evaluate('n=>getComputedStyle(n).fontFamily')
    assert text==p.locator('#art').text_content()
    p.locator('#art').evaluate("n=>n.scrollTop=n.scrollHeight")
    p.locator('#reveal').click()
    screen(p,font,text,8,'source toggled')
    p.locator('#prev').click()
    screen(p,font,text,7,'previous')
    p.locator('#next').click()
    p.locator('#play').click()
    wait_for(p,'document.querySelector("#play.playing") && +document.querySelector("[data-step][aria-pressed=true]").dataset.step>0')
    p.locator('#play').click()
    s=p.locator('[data-step][aria-pressed=true]').get_attribute('data-step')
    assert s not in ['0','8']
    p.wait_for_timeout(610)
    assert p.locator('[data-step][aria-pressed=true]').get_attribute('data-step')==s
    p.locator('#play').click()
    wait_for(p,'document.querySelector("#play b").textContent==="Replay"')
    screen(p,font,text,8,'replayed')
    p.locator('#play').press('ArrowLeft')
    p.locator('#share').click()
    wait_for(p,'window.written?.includes("#input=")')
    original=p.evaluate('window.written')
    assert original==base+'#'+urlencode({'input':phrase,'seed':5218,'step':7})
    p.locator('#shuffle').click()
    seed=int(p.locator('#seed').input_value())
    assert 0<=seed<=999999999 and seed!=5218
    assert p.locator('#art').text_content()==line(phrase,seed,m['structural'])
    p.locator('#browse').click()
    p.locator('#search').fill('unmatched')
    assert p.locator('.entry:visible').count()==0
    p.locator('#search').fill('fox')
    assert p.locator('.entry:visible').count()>0
    choice=p.locator('[data-phrase]:visible').last
    sample=choice.get_attribute('data-phrase')
    choice.click()
    assert field.input_value()==sample and p.locator('#art').text_content()==line(sample,seed,m['structural'])
    for choice in p.locator('.example').all():
        choice.click()
        assert choice.get_attribute('aria-pressed')=='true'
        sample=choice.get_attribute('data-prompt')
        assert field.input_value()==sample
        screen(p,font,line(sample,seed,m['structural']),8,'example')
    p.goto(original)
    p.locator('[data-step="7"][aria-pressed=true]').wait_for()
    screen(p,font,text,7,'shared URL')
    if p.locator('#expand').is_visible():
        p.locator('#expand').click()
        wait_for(p,'document.fullscreenElement!==null')
        p.locator('#expand').click()
        wait_for(p,'!document.fullscreenElement')
    with p.expect_download() as pending:
        p.locator('a[download]').click()
    assert sha256(pending.value.path().read_bytes()).hexdigest()==m['source']
    print('Spelling and seed errors, opt-in correction, copy, text switch, play/pause, keyboard, shuffle, search, presets, shared URL, fullscreen and download verified.',flush=True)

def composition(p,font,m):
    data=font.meta['composition']
    field=p.locator('#prompt')
    seed=int(p.locator('#seed').input_value())
    for phrase in ['a toad fishing','the purple winged fox by the canal at dusk','a winged robot','fox strumming a guitar above the lighthouse at sunrise']:
        field.fill(phrase)
        p.locator('#generate').click()
        assert field.get_attribute('aria-invalid')!='true',phrase
        assert p.locator('#art').text_content()==line(phrase,seed,m['structural'])
        screen(p,font,line(phrase,seed,m['structural']),8,'unmodified '+phrase)
        if phrase=='a toad fishing':assert p.locator('#pick-color').input_value()==''
        if phrase.startswith('the purple'):
            assert p.locator('#pick-color').input_value()=='purple'
            assert p.locator('#pick-light').input_value()=='sunset'
            p.locator('#pick-light').select_option('dawn')
            assert field.input_value().startswith('the purple winged fox ')
            assert p.locator('#art').text_content()==line(field.input_value(),seed,m['structural'])
    for k,v in [('actor','toad'),('action','reading'),('color','silver'),('setting','pine lake'),('light','moonlight')]:
        p.locator('#pick-'+k).select_option(v)
        assert p.locator('#art').text_content()==line(field.input_value(),seed,m['structural'])
        screen(p,font,line(field.input_value(),seed,m['structural']),8,'picker '+k)
    assert field.input_value()=='a silver toad reading beside a pine forest lake in the moonlight'
    for label,kind,part in [('subject','phrase','a lonely red robot fishing'),('setting','suffix','at the harbor at dawn')]:
        p.locator('#browse').click()
        p.locator('[data-tab="'+label+'"]').click()
        rows=p.locator('.entry:visible').count()
        assert rows==len(data['subjects' if label=='subject' else 'settings']),(label,rows)
        p.locator('#search').fill(part)
        p.locator('[data-'+kind+'="'+part+'"]:visible').first.click()
        assert part in field.input_value()
    text='a lonely red robot fishing at the harbor at dawn'
    assert field.input_value()==text
    screen(p,font,line(text,seed,m['structural']),8,'guide')
    print('Composition selectors, article variants, alias fidelity, empty color, default setting and dictionary edits verified.',flush=True)

def test(args):
    os.environ['QA_BROWSER']=args.browser
    root,font,m=config(args)
    out=here/'check'/root.name
    out.mkdir(exist_ok=True,parents=True)
    with local(root/'site') as base:
        with browser() as (ctx,errors):
            p=ctx.new_page()
            # Exercise the copy action without touching the machine clipboard.
            p.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{async writeText(t){window.written=t}}})")
            p.set_default_timeout(30000)
            p.set_viewport_size(dict(width=1440,height=900))
            goto(p,base)
            assert p.locator('#loader').is_hidden()
            image_checks(p,font,m)
            interaction(p,base,font,m)
            if m.get('composition'):composition(p,font,m)
            p.goto(base)
            p.reload()
            p.locator('#loader').wait_for(state='hidden')
            for w,h in [(1440,900),(1366,768),(1280,720),(1024,768),(850,1080),(768,1024),(430,932),(390,844),(360,800),(320,568)]:
                resize(p,w,h)
                assert assertFit(p)
                view=p.locator('.viewer').bounding_box()
                assert view['y']+view['height']<=h+1,(w,h,view)
                if w in [390,1440,1366]:p.screenshot(path=out/f'{args.browser}-{w}.png')
            print('Ten viewports fit the stage and controls.',flush=True)
            resize(p,390,844)
            p.locator('.example').nth(1).click()
            assert p.locator('.stage').bounding_box()['y']>=0
            assert p.locator('[data-step="8"]').get_attribute('aria-pressed')=='true'
            resize(p,1440,900)
            goto(p,(root/'Neuron-Latent-lab.html').as_uri())
            p.locator('#loader').wait_for(state='hidden')
            assert p.locator('#share').is_hidden()
            assert p.locator('a[href="Neuron-Latent-proof.html"]').count()>=1
            if font.B==2:p.locator('.viewer').evaluate("el=>el.style.borderRadius='0'")
            sample=p.locator('.example').nth(1)
            sample.click()
            p.locator('#seed').fill('5218')
            p.locator('#generate').click()
            p.locator('[data-step="5"]').click()
            screen(p,font,line(sample.get_attribute('data-prompt'),5218,m['structural']),5,'offline editor')
            print('Standalone editor prompt, seed and PLAY controls verified.',flush=True)
            assert not errors, errors
        with browser({'java_script_enabled':False}) as (ctx,errors):
            p=ctx.new_page()
            p.set_default_timeout(30000)
            p.set_viewport_size(dict(width=1440,height=900))
            goto(p,base+'proof.html')
            assert p.locator('script').count()==0
            p.screenshot(path=out/f'{args.browser}-proof.png')
            image_checks(p,font,m,proof=True)
            goto(p,(root/'Neuron-Latent-proof.html').as_uri())
            assert p.locator('script').count()==0
            if font.B==2:p.locator('.viewer').evaluate("el=>el.style.borderRadius='0'")
            screen(p,font,line(m['first'],m['seed'],m['structural']),8,'file proof')
            print('Standalone, script-disabled proof exact.',flush=True)
            assert not errors,errors
        for w,h,dpr in [(390,844,1),(390,844,2),(390,844,3),(1280,820,1.25),(1440,920,2)]:
          with browser({'device_scale_factor':dpr}) as (ctx,errors):
            p=ctx.new_page()
            p.set_viewport_size(dict(width=w,height=h))
            goto(p,base)
            if font.B==2:p.locator('.viewer').evaluate("el=>el.style.borderRadius='0'")
            screen(p,font,line(m['first'],m['seed'],m['structural']),8,'high density at '+str(dpr))
            assert not errors,errors
            print(w,dpr,'high-density raster exact.',flush=True)
if __name__=='__main__':test(arguments())
