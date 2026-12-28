"""Paint ordinary <pre> text in native Chrome with JavaScript disabled."""
from pathlib import Path
import argparse,io,json,html,time
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
from scale import artifact

def render(browser,path,k):
 j,pixels,text,ref=artifact(path)
 W,H=j['width'],j['height'];w,h=W*k,H*k
 page=path.with_suffix('.html')
 page.write_text(f"""<!doctype html><meta charset="utf-8">
 <style>
 @font-face{{font-family:N;src:url('{path.with_suffix('.ttf').name}')}}
 *{{margin:0}}
 body{{background:#ff00ff}}
 pre{{font:{h}px/{h}px N,monospace;width:{w}px;height:{h}px;overflow:hidden;white-space:pre;letter-spacing:0;
       font-feature-settings:'rlig' 1,'kern' 1; font-kerning:normal; text-rendering:geometricPrecision}}
 </style><pre translate="no">{html.escape(text)}</pre>""",encoding='utf-8')
 ctx=browser.new_context(viewport={'width':w,'height':h},java_script_enabled=False)
 try:
  ctx.route('**/*',lambda r:r.continue_() if r.request.url.startswith('file:') else r.abort())
  tab=ctx.new_page()
  notes=[]
  tab.on('console',lambda e:notes.append(e.text[:160]))
  t=time.perf_counter_ns()
  tab.goto(page.resolve().as_uri(),wait_until='load')
  tload=time.perf_counter_ns()
  buf=tab.screenshot(path=str(path.with_suffix('.png')),timeout=90000)
  ts=time.perf_counter_ns()
  data=np.asarray(Image.open(io.BytesIO(buf)).convert('RGB'))
  sample=data[k//2::k,k//2::k]
  ok=(sample==ref).all(-1)
  blank=(sample==[255,0,255]).all(-1)
  good=ok.all(axis=1)
  summary={'name':path.stem,'input':len(text),'output':j['output'],'cellScale':k,'cells':ok.size,
    'same':int(ok.sum()),'blank':int(blank.sum()),'firstFailure':None if good.all() else int(np.flatnonzero(~good)[0]),
    'loadMs':round((tload-t)/1e6,1),'screenMs':round((ts-tload)/1e6,1),'notes':notes}
  print(path.stem,summary['same'],'/',ok.size,'blank',summary['blank'],'bad row',summary['firstFailure'],'ms',summary['screenMs'],*notes,flush=True)
  return summary
 finally:ctx.close()

if __name__=='__main__':
 parser=argparse.ArgumentParser()
 parser.add_argument('paths',nargs='+')
 parser.add_argument('--k',type=int,default=3)
 parser.add_argument('--out',default='chrome.json')
 args=parser.parse_args()
 with sync_playwright() as pw:
  b=pw.chromium.launch(channel='chrome',headless=True,ignore_default_args=['--no-sandbox'],args=['--disable-extensions','--disable-background-networking','--disable-sync','--no-first-run'])
  print('Chrome',b.version,flush=True)
  try:
   result={'version':b.version,'rows':[]}
   for name in args.paths:
    for p in sorted(Path('.').glob(name)):
     result['rows'].append(render(b,p,args.k))
     Path(args.out).write_text(json.dumps(result,indent=2)+'\n')
  finally:b.close()
