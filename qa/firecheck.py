"""Local Firefox regression checks. Uses a disposable headless profile."""
import base64,json,time,socket,tempfile,subprocess,io,contextlib,os,sys
from pathlib import Path
from browser import local
from websockets.sync.client import connect
from PIL import Image
import numpy as np
here=Path(__file__).resolve().parent
out=here/'ff-results'
out.mkdir(exist_ok=True)
site=Path(os.environ.get('GLYPHS_SITE',Path.home()/'glyphs/site')).resolve()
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
            resp=json.loads(self.con.recv(timeout=90))
            if resp.get('id')!=self.counter:continue
            if resp.get('type')=='error':raise RuntimeError(method,resp.get('message'))
            return resp['result']
    def js(self,expr):
        r=self.call('script.evaluate',expression=expr,target={'context':self.ctx},awaitPromise=True)
        if r['type']=='exception':raise ValueError(r['exceptionDetails']['text'])
        return r['result'].get('value')
    def view(self,w,h=940,dpr=1.0):
        return self.call('browsingContext.setViewport',context=self.ctx,viewport={'width':w,'height':h},devicePixelRatio=dpr)
    def load(self,url):
        return self.call('browsingContext.navigate',context=self.ctx,url=url,wait='complete')
    def ready(self):
        return self.js('''(async()=>{await document.fonts.ready;await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));return document.fonts.status;})()''')
    def capture(self):
        q=self.call('browsingContext.captureScreenshot',context=self.ctx,origin='viewport')
        return Image.open(io.BytesIO(base64.b64decode(q['data']))).convert('RGB')
    def region(self,selector='.field'):
        return json.loads(self.js('JSON.stringify(document.querySelector('+json.dumps(selector)+').getBoundingClientRect())'))
    def styles(self,css):
        self.js('''(()=>{let el=document.querySelector('#testing');if(!el){el=document.createElement('style');el.id="testing";document.head.append(el)}el.textContent='''+json.dumps(css)+'''})()''')
        self.ready()
@contextlib.contextmanager
def session(scale=1):
    with tempfile.TemporaryDirectory(prefix='glyphs-firefox-',ignore_cleanup_errors=True) as profile:
        with socket.socket() as s:
            s.bind(('127.0.0.1',0))
            port=s.getsockname()[1]
        prefs={'browser.shell.checkDefaultBrowser':False,'browser.startup.page':0,'browser.aboutwelcome.enabled':False,
               'datareporting.healthreport.uploadEnabled':False,'toolkit.telemetry.enabled':False,
               'browser.startup.homepage_override.mstone':'ignore','layout.css.devPixelsPerPx':str(scale),
               'browser.tabs.warnOnClose':False,'browser.tabs.warnOnCloseOtherTabs':False,
               'browser.newtabpage.enabled':False,'app.update.auto':False}
        Path(profile,'user.js').write_text(''.join('user_pref('+json.dumps(k)+','+json.dumps(v)+');\n' for k,v in prefs.items()),encoding='utf8')
        with (out/'last-startup.log').open('w') as log:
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

def extract(f,selector='.field'):
    pos=f.region(selector)
    shot=f.capture()
    fact=shot.width/f.js('window.innerWidth')
    rect=[round(pos[k]*fact) for k in ['left','top','right','bottom']]
    return shot.crop(rect)
def setup(f,base,width=1445,scale=1):
    f.view(width,1090,scale)
    f.load(base)
    f.ready()
    print('Firefox',f.info['capabilities']['browserVersion'],f.js('window.devicePixelRatio'),f.region(),flush=True)
if __name__=='__main__':
    with local(site) as base,session() as f:
        setup(f,base)
        pix=extract(f)
        pix.save(out/'before.png')
        print('Snapshot',pix.size,flush=True)
