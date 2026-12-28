"""Click the actual controls with page scripts disabled and verify visible font ink."""
from core import np,ROOT,OUT,save,sha
from studio import render,STANDALONE
from playwright.sync_api import sync_playwright
from PIL import Image
from io import BytesIO
import os,time
def run():
    m,panels=render()
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel=os.environ.get("QA_BROWSER","chrome"),headless=True,
                           args=["--disable-extensions"],ignore_default_args=["--no-sandbox"])
        ctx=browser.new_context(java_script_enabled=False,offline=True,viewport={"width":1400,"height":980})
        assert list(STANDALONE.parent.iterdir())==[STANDALONE]
        ctx.route("**/*",lambda r:r.continue_() if r.request.url==STANDALONE.as_uri() else r.abort())
        page=ctx.new_page()
        page.set_default_timeout(20000)
        errors=[]
        page.on("pageerror",lambda x:errors.append(str(x)))
        page.on("console",lambda x:errors.append(x.text) if x.type=="error" else None)
        page.goto(STANDALONE.as_uri(),wait_until="load")
        assert page.title()=="Neuron.ttf · Pose lab"
        page.screenshot(path=ROOT/"studio.png",full_page=True)
        assert not errors,errors
        def verify(i,step,zoom):
            pre=page.locator(f"pre.shot{i}")
            assert pre.is_visible() and pre.text_content()==panels[i][2]
            pixels=np.asarray(Image.open(BytesIO(pre.screenshot())).convert("RGB"))
            center=pixels[zoom//2::zoom,zoom//2::zoom][:64,:96]
            target=np.asarray(m.meta["palette"])[m.font.shape(panels[i][2],step)]
            assert np.array_equal(center,target),(i,step,pixels.shape,int((center!=target).any(2).sum()))
        total=0
        for i in range(9):
            page.locator(f"label[for=p{i}]").click()
            for j in range(9):
                page.locator(f"label[for=s{j}]").click()
                verify(i,j,8)
                total+=6144
        page.locator("summary").click()
        assert page.locator("details code.shot8").text_content()==panels[8][2]
        page.locator("summary").click()
        targets=[np.asarray(m.meta["palette"])[m.font.shape(panels[8][2],s)] for s in range(9)]
        page.locator("label[for=s9]").click()
        start=time.perf_counter()
        seen=set()
        while time.perf_counter()-start<6.5 and len(seen)<9:
            data=np.asarray(Image.open(BytesIO(page.locator("pre.shot8").screenshot())).convert("RGB"))
            actual=data[4::8,4::8][:64,:96]
            seen.update(k for k,t in enumerate(targets) if np.array_equal(actual,t))
        assert 8 in seen and any(0<v<8 for v in seen),seen
        page.locator("label[for=s8]").click()
        page.set_viewport_size({"width":424,"height":900})
        page.locator("label[for=p0]").click()
        verify(0,8,4)
        page.screenshot(path=OUT/"mobile.png",full_page=True)
        assert not errors,errors
        save(ROOT/"studio.json",dict(chrome=browser.version,scripts=False,offline=True,
             font=sha(m.font.path),page=sha(STANDALONE),desktopCenters=total,mobileCenters=6144,
             bytes=STANDALONE.stat().st_size,loopSteps=sorted(seen)))
        print(total+6144,"pixel centers exact",flush=True)
        ctx.close()
        browser.close()
if __name__=="__main__":
    run()
