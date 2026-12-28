"""Reproduce each exact input and color frame in browsers with JavaScript disabled."""
from vista import checked,get,save,sha256,digest
from packageproof import check
import surface
import numpy as np
from PIL import Image
import os,time,json,contextlib,base64,io,tempfile,argparse
from concurrent.futures import ThreadPoolExecutor

@contextlib.contextmanager
def launch(engine,checks,url):
    from live import Chrome
    if engine=='firefox':
        with surface.firefox(checks) as (d,_):
            d.view(1440,1330);d.page.load(url);d.page.ready()
            yield d,d.page.info['capabilities']['browserVersion']
    else:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            args=['--disable-background-networking','--disable-extensions','--proxy-server=http://127.0.0.1:9']
            b=pw.chromium.launch(headless=True,channel=os.environ.get('QA_BROWSER','chrome'),args=args,
                                 ignore_default_args=['--no-sandbox'],timeout=18000)
            try:
                ctx=b.new_context(offline=True,java_script_enabled=False,viewport=dict(width=1440,height=1330),device_scale_factor=1)
                p=ctx.new_page();p.set_default_timeout(18000)
                errors=[]
                p.on('pageerror',lambda e:errors.append(str(e)))
                p.on('console',lambda m:errors.append(m.text[:220]) if m.type=='error' else None)
                p.goto(url,wait_until='load');p.evaluate('document.fonts.ready.then(()=>true)')
                yield Chrome(p),b.version
                assert not errors,errors
            finally:b.close()

def capture(d,box):
    if hasattr(d,'cdp'):
        # Supplying a clip makes Chromium resize twice even for an in-view box,
        # reshaping every preview. Crop the returned viewport in the verifier.
        q=d.cdp.send('Page.captureScreenshot',dict(format='png',optimizeForSpeed=True))
        frame=Image.open(io.BytesIO(base64.b64decode(q['data'])))
        x,y=box['x'],box['y']
        return np.asarray(frame.crop((x,y,x+box['width'],y+box['height'])).convert('RGB'))
    else:
        q=d.page.call('browsingContext.captureScreenshot',context=d.page.ctx,origin='viewport',clip=dict(type='box',**box))
    return np.asarray(Image.open(io.BytesIO(base64.b64decode(q['data']))).convert('RGB'))

def rect(d,selector):
    return json.loads(d.js('JSON.stringify(document.querySelector('+json.dumps(selector)+').getBoundingClientRect())'))
def click(d,selector,delay=.052):
    box=rect(d,selector)
    assert box['width']>0 and box['height']>0
    d.at(round(box['x']+box['width']/2),round(box['y']+box['height']/2))
    time.sleep(delay)
def framebox(state,width):
    crop={k:state['screen'][k] for k in ('x','y','width','height')}
    assert all(abs(v-round(v))<.01 for v in crop.values()),crop
    box={k:round(v) for k,v in crop.items()}
    assert box['width']==(768 if width==1440 else 384) and 2*box['width']==3*box['height'],box
    return box
def run_one(engine,directory,m,lines,images,mode,stamp):
    from live import status
    start=time.perf_counter();checks=directory/'checks'
    work=checks/mode;work.mkdir(exist_ok=True)
    print(m['title'],engine,mode,'starting',flush=True)
    frames=[];selections=[];breaks=[]
    with launch(engine,checks,(directory/'index.html').as_uri()) as (d,version):
        home=status(d)
        assert home['disabled'] and home['scripts']==0 and home['fonts']==['loaded'] and home['family']=='Neuron',home
        assert home['name']==m['cases'][0]['id'] and home['visible']==1 and int(home['step'])==16
        assert json.loads(d.js('JSON.stringify(Array.from(document.querySelectorAll("pre"),e=>e.textContent))'))==lines
        assert sorted(json.loads(d.js('JSON.stringify(Array.from(document.querySelectorAll(".thumb .print"),e=>e.textContent))')))==sorted(lines)
        d.capture().save(work/(engine+'-desktop.png'))
        for w,h in ((1440,1330),(408,2420)):
            d.view(w,h);time.sleep(.15)
            for j,c in enumerate(m['cases']):
                if mode=='quick' and j>0:break
                name=c['id'];pre='#'+name+' pre'
                click(d,'#pick-'+name,.085)
                key=d.node(pre)
                assert d.js("document.querySelector('#"+name+" .cap strong').textContent")==c['prompt']
                assert d.js("document.querySelector('#"+name+" .cap small').textContent")=='Seed '+str(c['seed'])
                steps=range(17) if mode=='full' else (0,8,16)
                for k in steps:
                    click(d,'#step-'+str(k))
                    state=status(d)
                    assert state['disabled'] and state['scripts']==0 and state['visible']==1 and state['name']==name,state
                    assert state['family']=='Neuron' and int(state['step'])==k and state['axis'].split()[-1]==str(k),state
                    box=framebox(state,w)
                    crop=capture(d,box)
                    factor=box['width']//192
                    target=images[j,k].repeat(factor,axis=0).repeat(factor,axis=1)
                    mismatch=int(np.count_nonzero(np.any(crop!=target,axis=2)))
                    if mismatch:
                        time.sleep(.35);crop=capture(d,box)
                    mismatch_final=int(np.count_nonzero(np.any(crop!=target,axis=2)))
                    if mismatch_final:
                        Image.fromarray(crop).save(work/(engine+'-failed-'+name+'-'+str(k)+'.png'))
                        d.capture().save(work/(engine+'-failed-screen.png'))
                        raise AssertionError((engine,w,name,k,box,mismatch,mismatch_final))
                    frames.append(dict(width=w,id=name,t=k,pixels=box['width']*box['height'],initialDifference=mismatch,
                                       mismatch=mismatch_final,rgb=sha256(crop.tobytes()).hexdigest()))
                click(d,'#'+name+' .cap')
                click(d,'#raw')
                plain=status(d)
                assert plain['mode'] and plain['family']!='Neuron' and plain['select']=='all' and key==d.node(pre),plain
                if j==0 and w==1440:d.capture().save(work/(engine+'-raw.png'))
                click(d,pre)
                whole=d.js('window.getSelection().toString()')
                assert whole==lines[j],(engine,name,len(whole),len(lines[j]))
                click(d,'#raw',.10)
                assert key==d.node(pre) and status(d)['family']=='Neuron'
                assert d.js('document.querySelector('+json.dumps(pre)+').textContent')==lines[j]
                restored=capture(d,box)
                assert np.array_equal(restored,target),(engine,w,name,'restore')
                selections.append(dict(width=w,id=name,chars=len(whole),selected=digest_line(whole),
                                       sameNode=True,exactRestoration=True))
                if j%4==0 or j+1==len(lines):print(m['title'],engine,w,j+1,'cases',len(frames),'frames',round(time.perf_counter()-start,2),'s',flush=True)
            click(d,'#pick-'+m['cases'][0]['id'])
        for w in ((320,390,645,961,1440) if mode!='full' else (320,360,390,412,480,645,646,768,900,960,961,1024,1216,1279,1280,1440)):
            d.view(w,1000);time.sleep(.07)
            state=status(d)
            assert state['controls'] and state['pageWidth']<=w and state['screen']['right']<=w,state
            assert d.js('''(()=>{const b=document.querySelector('header .download'),s=getComputedStyle(b);
                const h=b.clientHeight-parseFloat(s.paddingTop)-parseFloat(s.paddingBottom);
                return h<=parseFloat(s.lineHeight)+1 && b.scrollWidth<=b.clientWidth+1;})()'''),(w,'font download wrapped')
            if w==390:d.capture().save(work/(engine+'-mobile.png'))
            breaks.append(w)
    receipt=dict(engine=engine,version=version,mode=mode,fileURL=True,disabled=True,scripts=0,
                page=stamp['html'],ttf=stamp['ttf'],native=stamp['native'],widths=breaks,
                frames=len(frames),pixels=sum(r['pixels'] for r in frames),settledDifferences=sum(r['mismatch'] for r in frames),
                transientFrames=sum(r['initialDifference']>0 for r in frames),selections=selections,
                seconds=round(time.perf_counter()-start,2),comparisons=frames)
    save(work/(engine+'.json'),receipt)
    print(m['title'],engine,receipt['frames'],'frames,',receipt['pixels'],'pixels,',receipt['transientFrames'],'retries,',
          receipt['seconds'],'s. Exact match.',flush=True)
    return receipt
def digest_line(text):return sha256(text.encode('ascii')).hexdigest()
def browsers(key,engines,mode):
    d,m,lines,images=checked(key);out=d/'plain';checks=out/'checks'
    stamp=check(out,m,lines)
    assert get(checks/'page.json')==stamp
    profiles=checks/'profiles';profiles.mkdir(exist_ok=True)
    for name in ('VARPLAIN_PROFILES','TEMP','TMP','TMPDIR'):os.environ[name]=str(profiles)
    tempfile.tempdir=str(profiles)
    with ThreadPoolExecutor(max_workers=len(engines)) as pool:
        futures=[pool.submit(run_one,engine,out,m,lines,images,mode,stamp) for engine in engines]
        reports=[future.result() for future in futures]
    assert check(out,m,lines)==stamp
    if len(reports)==2:
        assert [[(r['width'],r['id'],r['t'],r['rgb']) for r in q['comparisons']] for q in reports][0]==[
            (r['width'],r['id'],r['t'],r['rgb']) for r in reports[1]['comparisons']]
        save(checks/mode/'summary.json',dict(key=key,mode=mode,chromeFirefoxIdentical=True,
             scripts=0,page=stamp['html'],ttf=stamp['ttf'],nativeFrames=m['frames'],
             browserFrames=sum(r['frames'] for r in reports),pixels=sum(r['pixels'] for r in reports),
             selections=sum(len(r['selections']) for r in reports),transientFrames=sum(r['transientFrames'] for r in reports),
             mismatchedPixels=0,versions={r['engine']:r['version'] for r in reports}))
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('key');cli.add_argument('--engine',choices=['both','chrome','firefox'],default='both')
    cli.add_argument('--mode',choices=['quick','sample','full'],default='full')
    args=cli.parse_args()
    browsers(args.key,['chrome','firefox'] if args.engine=='both' else [args.engine],args.mode)

