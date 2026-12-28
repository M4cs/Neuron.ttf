"""Emit a script-free, local page and compare every rendered cell to its archive."""
from measure import *
from html import escape
from shutil import copyfile
import io
sys.path.insert(0,str(HERE.parents[1]/'qa'))
from browser import browser,local,goto
import firecheck

def build(folder):
    raw=get(folder/'run.json')
    assert raw['nativeFrames']==80,'Run sample.py with --native first'
    dest=folder/'proof'
    dest.mkdir(exist_ok=True)
    target=dest/('Neuron-'+raw['directory']+'.ttf')
    src=LAT/'detail'/raw['directory']/'Latent.ttf'
    if not target.is_file() or digest(target.read_bytes())!=raw['sourceHashes']['ttf']:
        copyfile(src,target)
    assert digest(target.read_bytes())==raw['sourceHashes']['ttf']==digest(src.read_bytes())
    panel=freeze()
    panel={**panel,'tapes':raw.get('extendedTapes',panel['tapes'])}
    css=[];links=[];targets=[];cases=[]
    for k,text in zip(NAMES,PROMPTS):
        label=escape(text)
        href='#'+k
        rule='body:has('+href+':target)'
        fall='body:not(:has(.target:target))' if k==NAMES[0] else None
        selectors=[rule]+([fall] if fall else [])
        css.append(','.join(prefix+' article.'+k for prefix in selectors)+'{display:block}')
        css.append(','.join(prefix+' a[href="'+href+'"]' for prefix in selectors)+'{background:#1c1d25;color:#fff}')
        targets.append('<span class="target" id="'+k+'"></span>')
        links.append('<a href="'+href+'">'+k.capitalize()+'</a>')
        figs=[]
        for i,t in enumerate(panel['tapes']):
            ink=escape(text+'|'+t+'.')
            caption='Pose '+str(i%raw['slots'])+' · Backdrop '+chr(65+(i//raw['slots'])%raw['worlds'])
            figs.append('<figure><div class="frame"><pre contenteditable="plaintext-only" dir="ltr" translate="no" spellcheck="false">'+ink+
                '</pre></div><figcaption><strong>Seed '+str(i).zfill(2)+'</strong><span>'+caption+'</span></figcaption></figure>')
        cases.append('<article class="'+k+'"><h1>'+label+'</h1><p>One caption, sixteen lines of type. The first character after | selects a pose and backdrop. The remaining '+format(len(panel['tapes'][0])-1,',')+' set the noise. No JavaScript runs here.</p><div class="grid">'+''.join(figs)+'</div></article>')
    s=(HERE/'proof.html').read_text(encoding='utf8')
    for key,value in dict(NAME=raw['directory'],FILE=target.name,URL=target.name,STEP=str(raw['steps']),
      LINKS=''.join(links),TARGETS=''.join(targets),CASES=''.join(cases),SELECTION='\n'.join(css)).items():
        s=s.replace('@@'+key+'@@',value)
    assert '@@' not in s and not re.search('<(?:script|canvas|img|svg|video|iframe)',s)
    assert s.count('<pre ')==80
    (dest/'index.html').write_text(s,encoding='utf8',newline='\n')
    print('Prepared',dest/'index.html',flush=True)
    return dest

def test(folder,engine,targets):
    dest=build(folder)
    panel=freeze();raw=get(folder/'run.json')
    panel={**panel,'tapes':raw.get('extendedTapes',panel['tapes'])}
    checks=[]
    def compare(k,img,bounds,actual):
        caption=PROMPTS[NAMES.index(k)]
        assert actual==[caption+'|'+t+'.' for t in panel['tapes']]
        x,info=loadrun(folder,k)
        targets=x['palette'][x['pixels']]
        pixels=np.asarray(img.convert('RGB'),np.int16)
        for j,(rect,expected) in enumerate(zip(bounds,targets,strict=True)):
            x0,y0,w,h=[rect[z] for z in ['x','y','width','height']]
            assert all(abs(v-round(v))<.01 for v in (x0,y0,w,h)),rect
            assert (w,h)==(384,256)
            a,b=round(x0),round(y0)
            sample=pixels[b:b+256,a:a+384]
            truth=np.repeat(np.repeat(expected,2,0),2,1)
            assert sample.shape==truth.shape,(sample.shape,rect,img.size)
            delta=np.abs(sample-truth).max(axis=-1)
            checks.append(dict(case=k,seed=j,sites=int(delta.size),different=count(delta),above4=count(delta>4),
               peak=int(delta.max()),centers=count(delta[1::2,1::2]),support=digest(sample.astype('u1').tobytes())))
        img.save(dest/(engine+'-'+k+'.png'))
        print(engine,k,len(checks),'frames, differing device pixels',sum(i['different'] for i in checks),flush=True)
    with local(dest) as base:
        if engine=='chrome':
            with browser({'java_script_enabled':False}) as (ctx,errors):
                p=ctx.new_page();p.set_viewport_size(dict(width=1650,height=1340))
                version=ctx.browser.version
                for k in targets:
                    goto(p,base+'#'+k)
                    assert p.locator('script').count()==0
                    shots=p.locator('article:visible .frame')
                    assert shots.count()==16
                    rects=shots.evaluate_all("els=>els.map(e=>e.getBoundingClientRect().toJSON())")
                    actual=p.locator('article:visible pre').all_text_contents()
                    compare(k,Image.open(io.BytesIO(p.screenshot())),rects,actual)
                p.locator('#raw').check()
                assert p.locator('article:visible pre').first.evaluate("e=>getComputedStyle(e).userSelect")=='text'
                assert not errors,errors
        else:
            firecheck.out=dest
            with firecheck.session() as f:
                f.view(1650,1340,1)
                version=f.info['capabilities']['browserVersion']
                for k in targets:
                    f.load(base+'#'+k);f.ready()
                    assert f.js('document.scripts.length')==0
                    rects=json.loads(f.js('JSON.stringify(Array.from(document.querySelectorAll("article.'+k+' .frame"),e=>e.getBoundingClientRect().toJSON()))'))
                    actual=json.loads(f.js('JSON.stringify(Array.from(document.querySelectorAll("article.'+k+' pre"),e=>e.textContent))'))
                    compare(k,f.capture(),rects,actual)
    m=dict(engine=engine,version=version,rawTTF=raw['sourceHashes']['ttf'],source=digest((dest/'index.html').read_bytes()),
       panel=raw['panel'],noPageScripts=True,javaScriptDisabledByProfile=engine=='chrome',frames=len(checks),
       displayPixels=sum(v['sites'] for v in checks),different=sum(v['different'] for v in checks),
       centerMismatch=sum(v['centers'] for v in checks),above4=sum(v['above4'] for v in checks),samples=checks)
    save(dest/(engine+'.json'),m)
    assert m['frames']==len(targets)*16 and not m['different'],(m['different'],m['above4'])
    print(version,m['frames'],'frames,',m['displayPixels'],'exact display pixels',flush=True)

if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('run',type=name)
    args.add_argument('--engine',choices=['build','chrome','firefox'],default='build')
    args.add_argument('--prompts',nargs='+',choices=NAMES)
    a=args.parse_args()
    folder=HERE/a.run
    if a.engine=='build':build(folder)
    else:test(folder,a.engine,a.prompts or NAMES)
