"""Blind randomized comparisons rendered from raw text by script-disabled Chrome."""
from common import np, HERE, CACHE, BANK, SPLIT, load, save, sha, check
from control import METHODS
from infer import Sampler
from check import shot
from playwright.sync_api import sync_playwright
from PIL import Image
import os

def browser_check(page,panels,columns,zoom,name):
    path=CACHE/name
    shot(path,panels,columns=columns,zoom=zoom,embed=False)
    manifest=load(path.with_suffix(".manifest.json"))
    page.set_viewport_size(dict(width=manifest["width"],height=manifest["height"]))
    page.goto(path.with_suffix(".html").as_uri(),wait_until="load")
    page.screenshot(path=HERE/(name+".png"))
    raster=np.asarray(Image.open(HERE/(name+".png")).convert("RGB"))
    total=0
    for i,(title,font,line,step) in enumerate(panels):
        x=(i%columns)*zoom*font.W+zoom//2
        y=(i//columns)*(zoom*font.H+34)+zoom//2
        seen=raster[y:y+zoom*font.H:zoom,x:x+zoom*font.W:zoom]
        pixels=font.shape(line,step)
        assert np.array_equal(seen,np.array(font.meta["palette"])[pixels]),title
        total+=pixels.size
    print(name,total,"exact native pixel centers",flush=True)
    return total

def render():
    model={}
    lock=load(HERE/"native.json")["models"]
    for name in ["mode","independent","full","weakFull","cpu8","cpu32"]:
        path=SPLIT if name in ("full","independent") else CACHE/name
        model[name]=Sampler(BANK,path,METHODS[name][1]!="reverse",False)
        check(model[name].font.path,lock[name]["font"])
    m=model["full"]
    rng=np.random.default_rng(6027)
    order=rng.permutation(["mode","independent","full","weakFull"])
    columns=rng.permutation(4)
    panels,steps,answer=[],[],[]
    for i,short in enumerate(["Purple winged fox","Robot reading by a lake","Fox playing guitar","Toad over a canal"]):
        prompt=m.meta["prompts"][i+1]
        seed=i
        line=m.text(prompt,seed)
        labels=np.roll(order,i)[columns].tolist()
        answer.append(dict(prompt=prompt,seed=seed,methods=labels))
        for j,name in enumerate(labels):
            panels.append((f"{i+1}{'ABCD'[j]}   {short}",model[name].font,line,8))
        for name in ("cpu8","cpu32"):
            steps.append((f"{short}   /   {model[name].steps} bins",model[name].font,line,model[name].steps))
    errors=[]
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel=os.getenv("QA_BROWSER","chrome"),headless=True,
            args=["--disable-extensions"],ignore_default_args=["--no-sandbox"])
        ctx=b.new_context(java_script_enabled=False,offline=True)
        ctx.route("**/*",lambda r:r.continue_() if r.request.url.startswith("file:") else r.abort())
        page=ctx.new_page()
        page.set_default_timeout(90000)
        page.on("pageerror",lambda q:errors.append(str(q)))
        page.on("console",lambda m:errors.append(m.text) if m.type=="error" else None)
        blind=browser_check(page,panels,4,4,"blind")
        paired=browser_check(page,steps,2,5,"steps")
        assert not errors,errors
        version=b.version
        ctx.close()
        b.close()
    save(HERE/"answer.json",dict(blind=answer,steps=["cpu8","cpu32"],chrome=version,
            scripts=False,validatedPixelCenters=blind+paired,
            blindImage=sha(HERE/"blind.png"),stepsImage=sha(HERE/"steps.png")))
if __name__=="__main__":
    render()
