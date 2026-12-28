"""Local Firefox regression checks. Uses a disposable headless profile."""
import base64,json,time,socket,tempfile,subprocess,io,contextlib,os
from pathlib import Path

from websockets.sync.client import connect
from PIL import Image
here=Path(__file__).resolve().parent
out=Path(os.environ.get('VARPLAIN_PROFILES',here/'check'))
out.mkdir(parents=True,exist_ok=True)
firefox=os.environ.get('FIREFOX_EXE',r'C:\Program Files\Mozilla Firefox\firefox.exe')
class Page:
    def __init__(self,con):
        self.con=con
        self.counter=0
        self.info=self.call('session.new',capabilities={'alwaysMatch':{'acceptInsecureCerts':False}})
        self.ctx=self.call('browsingContext.getTree')['contexts'][0]['context']
    def call(self,method,**params):
        self.counter+=1
        self.con.send(json.dumps(dict(id=self.counter,method=method,params=params)))
        while True:
            resp=json.loads(self.con.recv(timeout=12))
            if resp.get('id')!=self.counter:continue
            if resp.get('type')=='error':raise RuntimeError(method,resp.get('message'))
            return resp['result']
    def js(self,expr):
        r=self.call('script.evaluate',expression=expr,target={'context':self.ctx},awaitPromise=False)
        if r['type']=='exception':raise ValueError(r['exceptionDetails']['text'])
        return r['result'].get('value')
    def view(self,w,h=940,dpr=1.0):
        return self.call('browsingContext.setViewport',context=self.ctx,viewport={'width':w,'height':h},devicePixelRatio=dpr)
    def load(self,url):
        return self.call('browsingContext.navigate',context=self.ctx,url=url,wait='complete')
    def ready(self):
        for _ in range(200):
            if self.js('document.fonts.status')=='loaded':break
            time.sleep(.05)
        time.sleep(.2)
    def capture(self):
        q=self.call('browsingContext.captureScreenshot',context=self.ctx,origin='viewport')
        return Image.open(io.BytesIO(base64.b64decode(q['data']))).convert('RGB')
@contextlib.contextmanager
def session(scale=1):
    with tempfile.TemporaryDirectory(prefix='glyphs-firefox-',dir=out,ignore_cleanup_errors=True) as profile:
        with socket.socket() as s:
            s.bind(('127.0.0.1',0))
            port=s.getsockname()[1]
        prefs={'javascript.enabled':False,'browser.shell.checkDefaultBrowser':False,'browser.startup.page':0,'browser.aboutwelcome.enabled':False,
               'datareporting.healthreport.uploadEnabled':False,'toolkit.telemetry.enabled':False,
               'browser.startup.homepage_override.mstone':'ignore','layout.css.devPixelsPerPx':str(scale),
               'browser.tabs.warnOnClose':False,'browser.tabs.warnOnCloseOtherTabs':False,
               'browser.newtabpage.enabled':False,'app.update.auto':False}
        Path(profile,'user.js').write_text(''.join('user_pref('+json.dumps(k)+','+json.dumps(v)+');\n' for k,v in prefs.items()),encoding='utf8')
        with (out/'engine-startup.log').open('w') as log:
            p=subprocess.Popen([firefox,'-headless','-no-remote','-profile',profile,'--remote-debugging-port',str(port),'about:blank'],
                    stdout=log,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            try:
                for i in range(90):
                    try:
                        con=connect(f'ws://127.0.0.1:{port}/session',open_timeout=2,proxy=None,max_size=32000000)
                        break
                    except (OSError,TimeoutError):
                        if p.poll() is not None:raise RuntimeError('Firefox startup',p.returncode)
                        time.sleep(.25)
                else:raise RuntimeError('Firefox unavailable')
                with con:
                    f=Page(con)
                    try:yield f
                    finally:
                        try:f.call('browser.close')
                        except Exception:pass
            finally:
                try:p.wait(6)
                except subprocess.TimeoutExpired:p.terminate();p.wait(12)
