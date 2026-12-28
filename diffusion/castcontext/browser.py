"""Offline proof of native text output with all page scripts disabled. No canvas or external assets."""
from inputs import np,ROOT,OUT,HIGH,LOW,load,save,check,sha
from check import Font,shot
from transfer import METHOD
from playwright.sync_api import sync_playwright
from PIL import Image
import os

def capture(page,s):
    lines=load(OUT/'lines.json')
    check(OUT/'lines.json',load(ROOT/'panel.json')['lines'])
    pinned=load(ROOT/'native.json')
    base=Font([LOW,HIGH][s-1]/'Latent.ttf')
    new=Font(OUT/(METHOD+('96' if s==1 else ''))/'Latent.ttf')
    for name,font in [('cast',base),(METHOD,new)]:check(font.path,pinned[name][str(s)]['font'])
    subjects=['Toad driving','Cat at the piano','Robot reading','Fox playing guitar','Owl fishing','Rabbit in flight']
    panels=[]
    for i,title in enumerate(subjects):
        seed=(0,1,2,3,4,5)[i]
        line=lines[i*32+seed]
        panels.extend([(f'Cast  /  {title}  /  {seed}',base,line,8),
                       (f'Directional  /  {title}  /  {seed}',new,line,8),
                       (f'Refined  /  {title}  /  {seed}',new,line,9)])
    stem=f'comparison-{s}'
    zoom=4 if s==1 else 3
    shot(OUT/stem,panels,columns=3,zoom=zoom,embed=False)
    manifest=load(OUT/(stem+'.manifest.json'))
    page.set_viewport_size(dict(width=manifest['width'],height=manifest['height']))
    page.goto((OUT/(stem+'.html')).as_uri(),wait_until='load')
    dest=ROOT/(stem+'.png')
    page.screenshot(path=dest)
    pixels=np.asarray(Image.open(dest).convert('RGB'))
    seen=0
    for i,(label,font,line,step) in enumerate(panels):
        x=i%3*zoom*font.W+zoom//2
        y=i//3*(zoom*font.H+34)+zoom//2
        actual=pixels[y:y+zoom*font.H:zoom,x:x+zoom*font.W:zoom]
        z=font.shape(line,step)
        expected=np.array(font.meta['palette'])[z]
        assert np.array_equal(actual,expected),(label,int((actual!=expected).any(2).sum()))
        seen+=font.W*font.H
    print(s,seen,'pixel centers verified',flush=True)
    return dict(centers=seen,mismatches=0,proof=sha(dest),fonts=[sha(f.path) for f in (base,new)],
        panels=manifest['panels'])
def run():
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel=os.getenv('QA_BROWSER','chrome'),headless=True,
            args=['--disable-extensions'],ignore_default_args=['--no-sandbox'])
        ctx=browser.new_context(java_script_enabled=False,offline=True)
        ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith('file:') else r.abort())
        page=ctx.new_page()
        errors=[]
        page.on('pageerror',lambda x:errors.append(str(x)))
        page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
        page.set_default_timeout(90000)
        report=dict(chrome=browser.version,scripts=False,offline=True)
        for s in [2,1]:
            report[str(s)]=capture(page,s)
            page.goto('about:blank')
        assert not errors,errors
        ctx.close();browser.close()
    save(ROOT/'browser.json',report)
if __name__=='__main__':run()
