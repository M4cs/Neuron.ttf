"""Take unmodified browser screenshots with scripts off. No image transforms."""
import sys
from pathlib import Path
home=Path(__file__).resolve().parent
sys.path.insert(0,str(home.parents[1]/"qa"))
from browser import browser,goto,assertFit,resize
with browser({"java_script_enabled":False}) as (context,errors):
    page=context.new_page()
    goto(page,(home/"out/Photo-Study.html").as_uri())
    for w in (1260,360):
        resize(page,w,906)
        for i,name in enumerate(("conversion","transfer","teacher")):
            page.locator(f"#t{i}").check()
            assert page.locator(f".v{i}").is_visible()
            assert page.locator(f".v{i} img").count()==16
            assert page.evaluate("Array.from(document.images).every(i=>i.complete && i.naturalWidth>0)")
            assert assertFit(page)
            if w==1260:page.screenshot(path=home/"out"/(name+".png"),full_page=True)
    assert not errors,errors
    print("Verified three sheets with scripts disabled at 1260 and 360 pixels.")
