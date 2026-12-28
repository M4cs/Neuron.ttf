"""Script-disabled native proof. The browser sees just OpenType, text and CSS."""
from core import np,ROOT,FIT,OUT,load,save,check,sha
from program import Controller
from check import shot
from playwright.sync_api import sync_playwright
from PIL import Image
import os

def draw(page,m,stem,panels,ncols,zoom):
    path=OUT/stem
    shot(path,panels,columns=ncols,zoom=zoom,embed=False)
    meta=load(path.with_suffix(".manifest.json"))
    page.set_viewport_size(dict(width=meta["width"],height=meta["height"]))
    page.goto(path.with_suffix(".html").as_uri(),wait_until="load")
    dest=ROOT/(stem+".png")
    page.screenshot(path=dest)
    data=np.asarray(Image.open(dest).convert("RGB"))
    for i,(label,font,line,step) in enumerate(panels):
        x=i%ncols*zoom*96+zoom//2
        y=i//ncols*(zoom*64+34)+zoom//2
        sample=data[y:y+zoom*64:zoom,x:x+zoom*96:zoom]
        target=np.array(font.meta["palette"])[font.shape(line,step)]
        assert np.array_equal(sample,target),(label,int((sample!=target).any(2).sum()))
    print(stem,len(panels)*6144,flush=True)
    return dict(cells=len(panels)*6144,image=sha(dest),headers=[v.split("|")[1][:7] for _,_,v,_ in panels])

def eye_grid(m,caption):
    # First seed whose actor has all nine reachable offsets. Each text changes one digit.
    for seed in range(128):
        start=m.text(caption,seed,"H",local=0)
        prefix,noise=start.split("|")
        choices={}
        for digit in m.alphabet:
            text=prefix+"|"+noise[:6]+digit+noise[7:]
            (a,_,_,k),_,_=m.read(text)
            pos=m.d["maps"][k,0]
            x,y=m.book["delta"][a,pos]
            choices.setdefault((int(y),int(x)),(digit,text))
        if len(choices)==9:
            panels=[]
            for (y,x),(digit,line) in sorted(choices.items()):
                panels.append((f"{digit}    eye relative to neck    ({x}, {y})",m.font,line,8))
            assert max(sum(a!=b for a,b in zip(start,line)) for _,_,line,_ in panels)==1
            return panels,seed
    raise RuntimeError("No compatible field")

def run():
    m=Controller(True)
    check(m.font.path,load(ROOT/"verification.json")["font"])
    captions=[("Purple winged fox",m.meta["prompts"][1]),("Blue robot fishing","a blue robot fishing beneath a cherry blossom tree at sunset")]
    views=[]
    for label,text in captions:
        for mode,subtitle in [("H","locked"),("M","auto")]:
            for seed in range(10):
                views.append((f"{label}   /   {subtitle} {seed}",m.font,m.text(text,seed,mode,local=0),8))
    fixed,seed=eye_grid(m,captions[0][1])
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel=os.environ.get("QA_BROWSER","chrome"),headless=True,
                           args=["--disable-extensions"],ignore_default_args=["--no-sandbox"])
        ctx=b.new_context(java_script_enabled=False,offline=True)
        ctx.route("**/*",lambda r:r.continue_() if r.request.url.startswith("file:") else r.abort())
        page=ctx.new_page()
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.on("console",lambda msg:errors.append(msg.text) if msg.type=="error" else None)
        page.set_default_timeout(90000)
        out=dict(scripts=False,offline=True,chrome=b.version,font=sha(m.font.path),localSeed=0)
        out["eyes"]=draw(page,m,"eyes",fixed,3,5)
        out["eyes"].update(caption=captions[0][1],controllerSeed=seed)
        for j,(label,text) in enumerate(captions):
            key=["fox","robot"][j]
            out[key]=draw(page,m,key,views[20*j:20*j+20],5,3)
            out[key].update(caption=text,seeds=list(range(10)))
        assert not errors,errors
        ctx.close()
        b.close()
    save(ROOT/"browser.json",out)
if __name__=="__main__":
    run()
