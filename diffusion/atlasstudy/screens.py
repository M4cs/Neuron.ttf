"""Inspect original PNGs as static HTML with nearest-neighbor CSS and no scripts. Internal review only."""
from decode import OUT,ROOT,data,batches,digest
from PIL import Image
from playwright.sync_api import sync_playwright
import numpy as np,html,base64,json,os,sys
BASE=['robot','fox','toad','owl','cat','rabbit']
NEW=['cow','frog','horse','sparrow','lantern','car','book','potion bottle','vase','apple','shield','wizard']
NOUNS=BASE+NEW

def panels(rr):
    candidates=[i for word in NOUNS for i,r in enumerate(rr) if r['subject']==word]
    rng=np.random.default_rng(4912)
    blind=[]
    for j in range(16):
        ix=[i for i,r in enumerate(rr) if r['shard']==j]
        blind.extend(map(int,rng.choice(ix,6,replace=False)))
    return [('blind',blind,12,False),('proposed',candidates,10,True)]
def shot(page,name,items,cols,labels,pngs,rr,x):
    width,height=124,125
    if not labels:width=height=110
    size=96
    css=f"""*{{box-sizing:border-box}}body{{font:12px Consolas,monospace;background:#172431;color:#fff;margin:0;display:grid;grid-template-columns:repeat({cols},{width}px)}}section{{width:{width}px;height:{height}px;display:flex;align-items:center;flex-direction:column}}img{{image-rendering:pixelated;background:#d4d9de;width:{size}px;height:{size}px}}b{{line-height:14px}}span{{font-size:11px;color:#cae8ff}}"""
    roles=set(json.loads((ROOT/"selected.json").read_bytes())["localTest"]) if name=="screened" else set()
    tiles=[]
    for j,i in enumerate(items):
        img=base64.b64encode(pngs[i]).decode()
        title=f'<b>{html.escape(rr[i]["subject"])}</b>' if labels else f'<b>{j}</b>'
        info=f'<span>#{i} · {"test" if i in roles else rr[i]["split"]}</span>' if labels else ''
        tiles.append(f'<section><img alt="sprite" src="data:image/png;base64,{img}">{title}{info}</section>')
    path=OUT/(name+'.html')
    path.write_bytes((f'<!doctype html><meta charset="utf-8"><style>{css}</style>'+''.join(tiles)).encode())
    page.set_viewport_size(dict(width=width*cols,height=height*((len(items)+cols-1)//cols)))
    page.goto(path.as_uri(),wait_until='load')
    dest=OUT/(name+'.png')
    page.screenshot(path=dest)
    rendered=np.asarray(Image.open(dest).convert('RGB'))
    for j,i in enumerate(items):
        y=(j//cols)*height+3
        z=(j%cols)*width+(width-size)//2+3
        observed=rendered[y:y+size:6,z:z+size:6]
        expected=np.where(x[i,:,:,3:]!=0,x[i,:,:,:3],np.array([212,217,222],np.uint8))
        assert np.array_equal(observed,expected),(j,i)
    (OUT/(name+'.json')).write_text(json.dumps(dict(indices=items,sha256=digest(dest.read_bytes()),
             checkedPixels=256*len(items),scripts=False,offline=True),indent=2))
    print(name,len(items),digest(dest.read_bytes()),flush=True)
def run():
    rr,x=data()
    sets=panels(rr)
    screened=ROOT/'selected.json'
    if screened.exists() and '--audit' not in sys.argv:
        approved=json.loads(screened.read_bytes())['indices']
        sets=[('screened',approved,10,True)]
    wanted={i for _,ix,_,_ in sets for i in ix}
    pngs={i:p for i,(r,a,p) in enumerate(batches()) if i in wanted and digest(p)==rr[i]['png']}
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel=os.getenv('QA_BROWSER','chrome'),headless=True,
                    ignore_default_args=['--no-sandbox'],args=['--disable-extensions'])
        ctx=browser.new_context(java_script_enabled=False,offline=True)
        ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith('file:') else r.abort())
        page=ctx.new_page()
        for args in sets:shot(page,*args,pngs,rr,x)
        ctx.close()
        browser.close()
if __name__=='__main__':run()
