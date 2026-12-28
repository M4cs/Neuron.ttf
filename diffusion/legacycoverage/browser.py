"""Read-only, offline, script-disabled Chrome check of release TTF pixels."""
from common import *
import html,io,time,threading,http.server,shutil
from PIL import Image
from playwright.sync_api import sync_playwright
def page(tier,seed,unit=3):
    root=release(tier);meta=read(root/'Neuron.json')
    w,h=meta['w']*unit,meta['h']*unit
    tape=(root/'noise.txt').read_text().strip()
    style="""<!doctype html><html lang="en"><meta charset="utf-8">
    <link rel="icon" href="data:,">
    <style>@font-face{font-family:N;src:url('/Neuron.ttf') format('truetype')}
    *{margin:0;padding:0;box-sizing:border-box}
    body{display:grid;grid-template-columns:repeat(8,WIDTHpx);background:#d81f85}
    pre{width:WIDTHpx;height:HEIGHTpx;overflow:hidden;color:#fc5238;font:HEIGHTpx/1 N,monospace;
      letter-spacing:0;white-space:pre;font-kerning:normal;font-feature-settings:"rlig" 1,"kern" 1;
      font-variation-settings:"PLAY" 16}
    </style><body>""".replace('WIDTH',str(w)).replace('HEIGHT',str(h))
    text=''.join('<pre translate="no">'+html.escape(index(r['prompt'],seed)+'|'+tape)+'</pre>' for r in PROMPTS)
    return style+text+'</body></html>',dict(width=8*w,height=8*h)
def proof(browser,tier,seed,unit=3):
    root=release(tier);dest=target(tier)
    meta=read(root/'Neuron.json');w,h=meta['w'],meta['h']
    doc,size=page(tier,seed,unit)
    class Local(http.server.BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_GET(self):
            if self.path=='/':
                body=doc.encode()
                self.send_response(200);self.send_header('Content-Type','text/html')
                self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
            elif self.path=='/Neuron.ttf':
                src=root/'Neuron.ttf'
                self.send_response(200);self.send_header('Content-Type','font/ttf')
                self.send_header('Content-Length',str(src.stat().st_size));self.end_headers()
                with src.open('rb') as f:shutil.copyfileobj(f,self.wfile)
            else:self.send_error(404)
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Local)
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    address='http://127.0.0.1:'+str(server.server_port)+'/'
    ctx=browser.new_context(viewport=size,java_script_enabled=False,device_scale_factor=1,accept_downloads=False)
    blocked=[];errors=[];fetched=[]
    def local(route):
        url=route.request.url;fetched.append(url)
        if url in [address,address+'Neuron.ttf']:route.continue_()
        else:blocked.append(url);route.abort()
    ctx.route('**/*',local)
    tab=ctx.new_page();tab.set_default_timeout(240000)
    tab.on('console',lambda m:errors.append(m.text[:540]) if m.type in ('error','warning') else None)
    try:
        start=time.perf_counter();tab.goto(address,wait_until='load',timeout=240000)
        path=dest/f'chrome-{seed}.png';shot=tab.screenshot(path=path,timeout=240000)
        elapsed=time.perf_counter()-start
    finally:
        server.shutdown();server.server_close();thread.join();ctx.close()
    assert not blocked and not errors,(blocked,errors)
    assert address+'Neuron.ttf' in fetched
    data=np.asarray(Image.open(io.BytesIO(shot)).convert('RGB'))
    centers=data[unit//2::unit,unit//2::unit].reshape(8,h,8,w,3).transpose(0,2,1,3,4).reshape(64,h,w,3)
    pal=np.zeros((65536,3),np.uint8)
    for k,val in meta['colors'].items():pal[val]=list(bytes.fromhex(k[1:]))
    ids=np.memmap(dest/'colors.u16',dtype='<u2',mode='r',shape=(64,10,h,w))
    diff=(pal[ids[:,SEEDS.index(seed)]]!=centers).any(3).sum((1,2))
    manifest=dict(seed=seed,unit=unit,ttf=sha(root/'Neuron.ttf'),suite=sha(SUITE),viewport=size,
        html=digest(doc.encode()),screenshot=sha(path),version=browser.version,prompts=64,
        total=w*h*64,wrong=int(diff.sum()),byPrompt=diff.tolist(),seconds=round(elapsed,3),scripts=False,
        requests=fetched,blocked=blocked)
    save(dest/f'chrome-{seed}.json',manifest)
    print(tier,seed,'seconds',manifest['seconds'],'mismatch',manifest['wrong'],'of',manifest['total'],flush=True)
    assert not diff.any(),diff
if __name__=='__main__':
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='chrome',headless=True,args=['--disable-extensions'],ignore_default_args=['--no-sandbox'])
        try:
            for tier in sys.argv[1:] or TIER:
                for seed in [int(k) for k in os.environ.get('LEGACY_PROOF','0').split(',')]:
                    proof(browser,tier,seed)
        finally:browser.close()
