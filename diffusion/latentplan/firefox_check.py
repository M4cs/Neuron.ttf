"""Optional system Firefox CLI screenshot in a disposable profile with page scripts disabled."""
from core import np,ROOT,OUT,save,sha
from studio import STANDALONE
from program import Controller
from browser import eye_grid
from PIL import Image
from pathlib import Path
import os,subprocess,tempfile

def run():
    browser=Path(os.environ.get("FIREFOX_BIN",r"C:\Program Files\Mozilla Firefox\firefox.exe"))
    source=STANDALONE
    m=Controller(True)
    panel,_=eye_grid(m,"a purple winged fox")
    expected=np.array(m.meta["palette"])[m.font.shape(panel[4][2],8)]
    prefs="""
user_pref("javascript.enabled", false);
user_pref("network.captive-portal-service.enabled", false);
user_pref("network.connectivity-service.enabled", false);
user_pref("network.prefetch-next", false);
user_pref("browser.shell.checkDefaultBrowser", false);
user_pref("datareporting.policy.dataSubmissionEnabled", false);
user_pref("toolkit.telemetry.enabled", false);
user_pref("browser.startup.page", 0);
user_pref("layout.css.devPixelsPerPx", "1.0");
user_pref("network.proxy.type", 1);
user_pref("network.proxy.http", "127.0.0.1");
user_pref("network.proxy.http_port", 1);
user_pref("network.proxy.ssl", "127.0.0.1");
user_pref("network.proxy.ssl_port", 1);
"""
    img=OUT/"firefox.png"
    with tempfile.TemporaryDirectory(prefix="firefox-test-",dir=OUT) as profile:
        Path(profile,"user.js").write_bytes(prefs.encode())
        args=[str(browser),"-headless","-no-remote","-profile",profile,"-window-size","1400,980",
              "-screenshot",str(img),source.as_uri()]
        subprocess.run(args,check=True,timeout=80,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
        assert 'user_pref("javascript.enabled", false)' in Path(profile,"prefs.js").read_text("utf8")
    data=np.asarray(Image.open(img).convert("RGB"))
    candidates=[]
    for x in range(118,138):
        for y in range(252,349):
            sample=data[y:y+512:8,x:x+768:8]
            diff=int((sample!=expected).any(2).sum())
            candidates.append((diff,y,x))
    diff,y,x=min(candidates)
    print("Firefox sampled differences",diff,"at",x,y,flush=True)
    assert diff==0
    save(ROOT/"firefox.json",dict(centers=6144,scripts=False,pose=4,page=sha(source),
                               cssPixels=[1400,980],sampleOffset=[x,y],disagreements=diff))
if __name__=="__main__":
    run()
