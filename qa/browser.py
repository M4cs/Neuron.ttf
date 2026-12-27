"""Run the site in a temporary browser profile with no remote network use."""
import sys,os,contextlib,threading,functools,http.server
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).parents[1].resolve()
out=root/'qa'/'screens';out.mkdir(exist_ok=True)
class Server(http.server.ThreadingHTTPServer):
 request_queue_size=128
class Static(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
 def copyfile(self,source,output):
    try:return super().copyfile(source,output)
    except (BrokenPipeError,ConnectionResetError):return
 def end_headers(self):
    self.send_header('Cache-Control','no-cache')
    super().end_headers()
@contextlib.contextmanager
def local(folder=Path(os.getenv('QA_SITE',root/'release/site')).resolve()):
 httpd=Server(('127.0.0.1',0),functools.partial(Static,directory=str(folder)))
 thread=threading.Thread(target=httpd.serve_forever,daemon=True)
 thread.start()
 try:yield 'http://127.0.0.1:'+str(httpd.server_port)+'/'
 finally:httpd.shutdown();httpd.server_close();thread.join()
@contextlib.contextmanager
def browser(options=None):
 with sync_playwright() as pw:
    b=pw.chromium.launch(channel=os.environ.get('QA_BROWSER','chrome'),headless=True,args=['--disable-extensions'],ignore_default_args=['--no-sandbox'])
    errors=[]
    c=b.new_context(viewport={'width':1440,'height':960},accept_downloads=True,**(options or {}))
    def avoid(r):
        if r.request.url.startswith(('http://127.0.0.1:','blob:','data:','file:')):return r.continue_()
        errors.append('Unexpected network '+r.request.url[:110]);r.abort()
    c.route('**/*',avoid)
    def report(s):
        t=str(s)[:340]
        print(t,flush=True);errors.append(t)
    def handle(p):
        p.set_default_timeout(12000)
        p.on('pageerror',report)
        p.on('console',lambda m:report('console: '+m.text[:330]) if m.type=='error' and not any(t in m.text for t in ['favicon.ico','the page was closed']) else None)
        p.on('requestfailed',lambda r:print('request:',r.url[:90],r.failure,flush=True) if r.failure!='net::ERR_ABORTED' else None)
    c.on('page',handle)
    try:yield c,errors
    finally:c.close();b.close()
def snap(p,dest,full=False):
 p.screenshot(path=out/(dest+'.png'),full_page=full,animations='disabled')
def urlFor(src,url):
 return url if src=='web' else Path(src).resolve().as_uri()
def resize(p,w,h):
 p.set_viewport_size(dict(width=w,height=h));p.wait_for_timeout(125)
def goto(p,url):
 p.goto(url,wait_until='domcontentloaded')
 p.evaluate("document.fonts.ready.then(()=>true)")
 p.wait_for_timeout(240)
def assertFit(p):
 w,h=p.evaluate('()=>[document.documentElement.clientWidth,document.documentElement.scrollWidth]')
 if h>w+1:
    print('overflow',w,h,p.evaluate('''()=>Array.from(document.body.querySelectorAll('*')).filter(e=>e.getBoundingClientRect().right>document.documentElement.clientWidth+2&&!e.closest(".game-line,.line-wrap,.tape-view,.proof,.surface")).map(e=>e.className.toString()).slice(0,12)'''))
    return False
 return True
