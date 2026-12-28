"""Verify script-disabled, same-input Sky-v, static edge mode and static edge sampling in actual Chrome and Firefox."""
from webfont import *
from skycheck import Cascade
from check import Font,shot
from playwright.sync_api import sync_playwright
from PIL import Image
import base64,subprocess,tempfile
SCENES=[(48,0),(53,7),(58,3),(63,5)]
def proof():
    src=Cascade(STYLE,trace=False)
    fonts=[src.font]+[Font(output(k)/'Sky.ttf') for k in KINDS]
    titles=['Sky-v','Edge mode','Edge sample']
    s=read(ROOT/'webfont.json')
    for (k,path),f in zip(indices().items(),fonts):
        assert path==f.path
        verify(path,s[k]['font'])
        verify(OUT/(k+'.woff2'),s[k]['woff2'])
    sheets={}
    for key,scenes,zoom,axis,embedded in [('comparison',SCENES,3,16,True),('halfway',SCENES[:2],2,12,False)]:
        panels=[]
        for idx,seed in scenes:
            line=src.text(idx,seed)
            phrase=src.meta['prompts'][idx].split(' by the ')[-1]
            for f,title in zip(fonts,titles):panels.append((f'{title}  /  {phrase}  /  {seed}',f,line,axis))
        path=OUT/key
        shot(path,panels,columns=3,zoom=zoom,embed=False)
        page=path.with_suffix('.html')
        html=page.read_text(encoding='utf-8')
        if embedded:
            for k,f in zip(indices(),fonts):
                data=base64.b64encode((OUT/(k+'.woff2')).read_bytes()).decode()
                html=html.replace(f.path.as_uri(),'data:font/woff2;base64,'+data)
            html=html.replace('format("truetype")','format("woff2")')
            assert 'file:///' not in html and html.count('data:font/woff2')==3
            page.write_bytes(html.encode())
        assert '<script' not in html and '<canvas' not in html and '<img' not in html
        sheets[key]=page,panels,read(path.with_suffix('.manifest.json'))
    return sheets
def check(path,panels,meta):
    pixels=np.asarray(Image.open(path).convert('RGB'))
    assert pixels.shape[:2]==(meta['height'],meta['width']),pixels.shape
    n=0
    total=0
    deviations=0
    zoom=meta['zoom']
    for i,(title,font,line,axis) in enumerate(panels):
        x=i%3*zoom*font.W
        y=i//3*(zoom*font.H+34)
        piece=pixels[y:y+zoom*font.H,x:x+zoom*font.W]
        actual=piece[zoom//2::zoom,zoom//2::zoom]
        expected=np.array(font.meta['palette'])[font.shape(line,axis)]
        wrong=np.any(expected!=actual,axis=-1)
        assert not wrong.any(),(title,int(wrong.sum()),actual[0,0],expected[0,0])
        mask=np.ones(wrong.shape,bool)
        for dy in range(-1,2):
            for dx in range(-1,2):mask&=(expected==np.roll(expected,(dy,dx),axis=(0,1))).all(-1)
        mask[[0,-1]]=False;mask[:,[0,-1]]=False
        flat=mask.repeat(zoom,0).repeat(zoom,1)
        gold=expected.repeat(zoom,0).repeat(zoom,1)[flat]
        err=np.abs(piece[flat]-gold).max(-1)
        deviations+=int((err>4).sum());total+=len(err)
        n+=font.W*font.H
    assert deviations==0,(deviations,total)
    print(path.name,'centers',n,'uniform pixels',total,'exact within tolerance',flush=True)
    return dict(cells=n,centerErrors=0,flatPixels=total,flatErrors=deviations,image=sha(path),panels=meta['panels'])
def chrome(sheets):
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel=os.environ.get('QA_BROWSER','chrome'),headless=True,
             args=['--disable-extensions'],ignore_default_args=['--no-sandbox'])
        ctx=b.new_context(java_script_enabled=False,offline=True)
        ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith('file:') else r.abort())
        page=ctx.new_page()
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('console',lambda msg:errors.append(msg.text) if msg.type=='error' else None)
        page.set_default_timeout(90000)
        result=dict(version=b.version,scripts=False,offline=True)
        for key,(html,panels,meta) in sheets.items():
            page.set_viewport_size(dict(width=meta['width'],height=meta['height']))
            page.goto(html.as_uri(),wait_until='load')
            dest=(ROOT if key=='comparison' else OUT)/(key+'.png')
            page.screenshot(path=dest)
            result[key]=check(dest,panels,meta)
            page.goto('about:blank')
        assert not errors,errors
        ctx.close();b.close()
    return result
def firefox(sheet):
    html,panels,meta=sheet
    exe=Path(os.environ.get('FIREFOX',r'C:\Program Files\Mozilla Firefox\firefox.exe'))
    if not exe.exists():return None
    dest=OUT/'firefox.png'
    # Isolate the browser from the normal user profile. Every font is inline.
    with tempfile.TemporaryDirectory(prefix='sky-test-',dir=OUT) as d:
        prefs={'javascript.enabled':False,'browser.shell.checkDefaultBrowser':False,
            'network.captive-portal-service.enabled':False,'network.connectivity-service.enabled':False,
            'datareporting.healthreport.uploadEnabled':False,'layout.css.devPixelsPerPx':'1.0'}
        (Path(d)/'user.js').write_text(''.join('user_pref('+json.dumps(k)+','+json.dumps(v)+');\n' for k,v in prefs.items()),encoding='utf8')
        cmd=[str(exe),'--headless','--no-remote','--profile',d,'--window-size',f"{meta['width']},{meta['height']}",'--screenshot',str(dest),html.as_uri()]
        subprocess.run(cmd,check=True,timeout=90)
        version=(exe.parent/'application.ini').read_text(encoding='utf8',errors='replace')
        version=next(line.partition('=')[2] for line in version.splitlines() if line.startswith('Version='))
        return dict(version=version,scripts=False,embedded=True,comparison=check(dest,panels,meta))
def run():
    sheets=proof()
    if '--firefox-only' not in sys.argv:
        report=dict(chrome=chrome(sheets),html=sha(sheets['comparison'][0]),fonts=read(ROOT/'webfont.json'))
        save(ROOT/'browser.json',report)
    else:report=read(ROOT/'browser.json')
    if '--chrome-only' not in sys.argv:
        report.update(firefox=firefox(sheets['comparison']))
        save(ROOT/'browser.json',report)
if __name__=='__main__':run()
