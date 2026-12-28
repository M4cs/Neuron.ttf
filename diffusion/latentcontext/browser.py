"""Render paired native fonts in a fresh script-disabled, offline headless Chrome profile."""
from base import np,ROOT,OUT,BANK,SPLIT,load,save,sha,check
from check import Font,shot
from infer import Sampler
from playwright.sync_api import sync_playwright
from PIL import Image
import os

def capture(page,field,parser):
    panels=[]
    fonts=[]
    for model,label in [("bit9","Binary 81"),("edge9","Edges 81"),("edge16","Edges 256")]:
        name=field+"-"+model
        ref=load(ROOT/(name+"-metrics.json"))
        font=Font(OUT/name/"Latent.ttf")
        check(font.path,ref["native"]["font"])
        fonts.append((label,font))
    demos=["Purple winged fox","Robot reading at dawn","Fox playing guitar","Toad above the canal"]
    for i,text in enumerate(demos):
        line=parser.text(parser.meta["prompts"][i+1],i)
        for label,font in fonts:
            panels.append((label+"   /   "+text,font,line,8))
    zoom=5
    shot(OUT/field,panels,columns=3,zoom=zoom,embed=False)
    meta=load(OUT/(field+".manifest.json"))
    page.set_viewport_size({"width":meta["width"],"height":meta["height"]})
    page.goto((OUT/(field+".html")).as_uri(),wait_until="load")
    path=ROOT/(field+".png")
    page.screenshot(path=path)
    screenshot=np.asarray(Image.open(path).convert("RGB"))
    centers=0
    for i,(label,font,line,step) in enumerate(panels):
        x=i%3*zoom*font.W+zoom//2
        y=i//3*(zoom*font.H+34)+zoom//2
        crop=screenshot[y:y+zoom*font.H:zoom,x:x+zoom*font.W:zoom]
        expected=np.array(font.meta["palette"])[font.shape(line,step)]
        assert np.array_equal(crop,expected),(label,int((crop!=expected).any(2).sum()))
        centers+=font.W*font.H
    print(field,centers,"native pixel centers verified",flush=True)
    return dict(centers=centers,image=sha(path),fonts=[sha(font.path) for _,font in fonts])
def run():
    m=Sampler(BANK,SPLIT,False,False)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel=os.environ.get("QA_BROWSER","chrome"),headless=True,
            args=["--disable-extensions"],ignore_default_args=["--no-sandbox"])
        ctx=browser.new_context(java_script_enabled=False,offline=True)
        ctx.route("**/*",lambda r:r.continue_() if r.request.url.startswith("file:") else r.abort())
        page=ctx.new_page()
        errors=[]
        page.on("pageerror",lambda q:errors.append(str(q)))
        page.on("console",lambda m:errors.append(m.text) if m.type=="error" else None)
        page.set_default_timeout(90000)
        out=dict(chrome=browser.version,scripts=False,offline=True)
        for field in ["strong","weak"]:
            out[field]=capture(page,field,m)
            page.goto("about:blank")
        assert not errors,errors
        ctx.close()
        browser.close()
    save(ROOT/"browser.json",out)
if __name__=="__main__":
    run()
