"""Through the same page text node, exercise every font, scene and PLAY position."""
from tier_native import *
from tier_page import build
from run import configure
from collections import Counter
from concurrent.futures import ThreadPoolExecutor,as_completed
import traceback
SIZES=[(1440,1040),(408,1450)]
MOBILE=(320,360,375,390,408,412,480,645,646,697,698,768,900,901,1024,1215,1216,1280,1440)
def metrics(d):
    return json.loads(d.js("""JSON.stringify((()=>{
      const a=[...document.querySelectorAll('article')].filter(x=>x.getClientRects().length);
      const pre=a[0].querySelector('pre'),css=getComputedStyle(pre);
      const b=a[0].querySelector('.screen').getBoundingClientRect();
      const links=[...document.querySelectorAll('.file')].filter(el=>el.getClientRects().length);
      const font=[...document.fonts].find(f=>f.family===css.fontFamily);
      return {scene:a[0].id, visible:a.length, box:[b.x,b.y,b.width,b.height],
          family:css.fontFamily,fontStatus:font&&font.status,step:+document.querySelector('[name=step]:checked').value,
          tier:+document.querySelector('[name=tier]:checked').value,axis:css.fontVariationSettings,
          raw:document.querySelector('#raw').checked,select:css.userSelect,
          link:links[0]?.querySelector('a').getAttribute('href'),links:links.length,
          script:matchMedia('(scripting: none)').matches,tags:document.scripts.length,dpr:devicePixelRatio,
          prompt:a[0].querySelector('.cap strong').textContent,seed:a[0].querySelector('.cap small').textContent,
          viewport:innerWidth,page:document.documentElement.scrollWidth,
          overflow:[...document.querySelectorAll('main label,main .viewer,header a')].filter(el=>{
            const r=el.getBoundingClientRect();return r.right>innerWidth+.01||r.left<-.01
          }).length}
    })())"""))
def wait_face(d,w):
    until=time.monotonic()+16
    while time.monotonic()<until:
        current=metrics(d)
        if current['family']==LABELS[w] and current['fontStatus']=='loaded':
            time.sleep(.07);return current
        time.sleep(.04)
    raise RuntimeError(('No usable font',w,current))
def crop(image,box):
    x,y,w,h=box
    assert all(abs(i-round(i))<.01 for i in box),box
    x,y,w,h=map(round,box)
    assert min(x,y)>=0 and x+w<=image.width and y+h<=image.height
    return np.asarray(image)[y:y+h,x:x+w,:3]
def probe(browser,stamp,frames,lines,quick):
    from live import launch,click
    output=RUNS/('quick' if quick else 'full')/browser
    output.mkdir(parents=True,exist_ok=True)
    start=time.perf_counter()
    captures=[];selections=[];layouts=[];midstep=[]
    print('Starting',browser,flush=True)
    with launch(browser,ART/'index.html') as (driver,version):
        state=wait_face(driver,192)
        print(browser,version,state,flush=True)
        assert state['script'] and state['tags']==0 and state['dpr']==1
        assert state['visible']==state['links']==1 and state['tier']==192 and state['step']==16
        assert json.loads(driver.js('JSON.stringify([...document.querySelectorAll("pre")].map(p=>p.textContent))'))==lines
        ids={n:driver.node('#'+n+' pre') for n,p,s in cases()}
        for width,height in SIZES:
            driver.view(width,height);time.sleep(.18)
            for index,(name,prompt,seed) in enumerate(cases()[:1] if quick else cases()):
                click(driver,'#pick-'+name)
                pre='#'+name+' pre'
                for w in (192,96,384):
                    prior=metrics(driver)
                    click(driver,'#tier-'+str(w))
                    state=wait_face(driver,w)
                    assert state['step']==prior['step'] and state['scene']==prior['scene']==name
                    assert state['prompt']==prompt and state['seed']=='Seed '+str(seed)
                    assert state['tier']==w and state['links']==1 and state['link']=='./'+NAMES[w],state
                    assert driver.node(pre)==ids[name]
                    assert driver.js('document.querySelector('+json.dumps(pre)+').textContent')==lines[index]
                    for t in ([0,8,16] if quick else range(17)):
                        click(driver,'#step-'+str(t))
                        state=metrics(driver)
                        assert state['script'] and not state['tags'] and not state['raw'] and state['scene']==name
                        assert state['family']==LABELS[w] and state['tier']==w and state['fontStatus']=='loaded',state
                        assert state['step']==t and state['axis'].split()[-1]==str(t)
                        assert state['visible']==1 and state['page']<=width and not state['overflow'],state
                        shot=driver.capture()
                        box=state['box']
                        assert box[2:]==([768,512] if width==1440 else [384,256]),box
                        actual=crop(shot,box)
                        factor=int(box[2])//w
                        expected=frames[w,name,t].repeat(factor,axis=0).repeat(factor,axis=1)
                        wrong=int((actual!=expected).any(axis=2).sum())
                        if wrong:
                            shot.save(output/f'failure-{w}-{width}-{name}-{t}.png')
                            raise AssertionError((browser,w,width,name,t,wrong,box))
                        captures.append(dict(width=width,font=w,scale=factor,name=name,step=t,wrong=wrong,
                            pixels=actual.shape[0]*actual.shape[1],rgb=sha256(actual.tobytes()).hexdigest()))
                        if t==16 and index==0:shot.save(output/f'view-{width}-{w}.png')
                        if w==384 and width==1440 and index==0 and t==8:shot.save(output/'half.png')
                    click(driver,'#'+name+' .cap')
                    click(driver,'#raw')
                    plain=metrics(driver)
                    assert plain['raw'] and plain['family'] not in LABELS.values() and plain['select']=='all'
                    assert driver.node(pre)==ids[name]
                    if width==1440 and w==192 and index==0:driver.capture().save(output/'text.png')
                    click(driver,pre)
                    selected=driver.js('window.getSelection().toString()')
                    assert selected==lines[index],(browser,width,w,name,len(selected))
                    click(driver,'#raw')
                    state=wait_face(driver,w)
                    assert driver.node(pre)==ids[name] and state['step']==16
                    restored=crop(driver.capture(),state['box'])
                    assert np.array_equal(restored,actual),(browser,width,w,name,'restored')
                    selections.append(dict(width=width,font=w,name=name,characters=len(selected),line=sha256(selected.encode()).hexdigest()))
                # Explicitly test a resolution change while paused on a partially denoised frame.
                click(driver,'#step-8')
                for w in (96,192):
                    click(driver,'#tier-'+str(w))
                    state=wait_face(driver,w)
                    assert state['step']==8 and state['scene']==name and state['tier']==w
                    assert driver.node(pre)==ids[name] and driver.js('document.querySelector('+json.dumps(pre)+').textContent')==lines[index]
                    actual=crop(driver.capture(),state['box'])
                    magnify=actual.shape[1]//w
                    assert np.array_equal(actual,frames[w,name,8].repeat(magnify,0).repeat(magnify,1))
                    midstep.append(dict(name=name,width=width,font=w,step=8,rgb=sha256(actual.tobytes()).hexdigest()))
                click(driver,'#step-16')
                print(browser,width,name,'checked',len(captures),'frames,',len(selections),'restores',flush=True)
        click(driver,'#pick-'+cases()[0][0])
        for width in MOBILE:
            driver.view(width,980);time.sleep(.08)
            m=metrics(driver)
            assert m['page']<=width and m['overflow']==0 and m['box'][0]+m['box'][2]<=width+.01,m
            layouts.append(width)
            if width==390:driver.capture().save(output/'mobile.png')
    stats=dict(engine=browser,version=version,quick=quick,scriptDisabled=True,sameTextNodes=True,
        page=stamp['page'],input=stamp['input'],ttf={w:stamp['tiers'][str(w)]['ttf'] for w in SOURCE},
        elapsedSeconds=round(time.perf_counter()-start,3),frames=len(captures),pixels=sum(x['pixels'] for x in captures),
        mismatch=sum(x['wrong'] for x in captures),widths=layouts,checks=captures,selections=selections,midstep=midstep)
    save(output/'report.json',stats)
    return stats
def execute(key='both',quick=False):
    start=time.perf_counter()
    stamp,frames,lines=solve()
    build(stamp,lines)
    configure(ART)
    engines=['chrome','firefox'] if key=='both' else [key]
    results={}
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures={pool.submit(probe,b,stamp,frames,lines,quick):b for b in engines}
        for future in as_completed(futures):
            try:results[futures[future]]=future.result()
            except Exception:
                print('Browser failure',futures[future],flush=True)
                traceback.print_exc()
    if len(results)!=len(engines):raise RuntimeError('Incomplete tier checks')
    if len(results)==2:
        assert results['chrome']['checks']==results['firefox']['checks']
        assert results['chrome']['selections']==results['firefox']['selections']
        assert results['chrome']['midstep']==results['firefox']['midstep']
        summary=dict(nativeFrames=stamp['nativeFrames'],nativePixels=stamp['nativePixels'],traceTokens=stamp['traceTokens'],
                     sameBrowserHashes=True,page=stamp['page'],input=stamp['input'],elapsedSeconds=round(time.perf_counter()-start,3),
                     browsers={name:{k:v for k,v in stats.items() if k not in ('checks','selections','midstep')} for name,stats in results.items()},
                     pausedSwitches=sum(len(v['midstep']) for v in results.values()),
                     frames=sum(v['frames'] for v in results.values()),pixels=sum(v['pixels'] for v in results.values()),
                     mismatches=sum(v['mismatch'] for v in results.values()),restores=sum(len(v['selections']) for v in results.values()))
        if not quick:assert (summary['frames'],summary['pixels'],summary['restores'])==(612,150405120,36)
        save(RUNS/('quick' if quick else 'full')/'summary.json',summary)
        print('All passed',summary['frames'],'frames,',summary['pixels'],'pixels,',summary['elapsedSeconds'],'seconds',flush=True)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--browser',choices=['chrome','firefox','both'],default='both')
    p.add_argument('--quick',action='store_true')
    args=p.parse_args();execute(args.browser,args.quick)

