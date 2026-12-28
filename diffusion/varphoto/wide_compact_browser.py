"""Offline acceptance check of the compact program with page scripting disabled."""
import argparse, html, io, os, re, tempfile, time
from pathlib import Path
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
from wide_compact import LAB, w

def case_html(line):
    return """<!doctype html>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; font-src 'self' file:; style-src 'unsafe-inline'">
<title>Compact verification only</title>
<style>
@font-face {font-family:Measured;src:url(../Latent.ttf) format('truetype');font-display:block}
body,pre{margin:0;padding:0}
main{width:768px;height:512px;position:relative;overflow:hidden;background:#172623}
pre{position:absolute;inset:0 auto auto 0;display:block;width:768px;height:512px;
transform-origin:0 0;transform:perspective(100000px) rotateX(.01deg);
font:512px/1 Measured;font-synthesis:none;white-space:pre;
font-kerning:normal;font-feature-settings:"rlig" 1,"kern" 1;
font-variation-settings:"PLAY" var(--play,16);letter-spacing:0;word-spacing:0;
color:#fff;overflow:hidden;direction:ltr;will-change:transform}
#p0:target~main{--play:0}
#p8:target~main{--play:8}
</style><i id="p0"></i><i id="p8"></i><i id="p16"></i><main><pre>"""+html.escape(line)+"</pre></main>"

def test(out):
    chrome=Path(os.environ.get('CHROME_EXE','C:/Program Files/Google/Chrome/Application/chrome.exe'))
    w.check(chrome.is_file(),'Chrome unavailable')
    info=w.read(out/'wide-built.json')
    w.check(w.sha(out/'Latent.ttf')==info['font'],'Changed input font')
    root=out/('chrome-'+str(time.time_ns()))
    root.mkdir()
    tmp=root/'tmp'
    tmp.mkdir()
    for key in ('TMP','TEMP','TMPDIR'):os.environ[key]=str(tmp)
    tempfile.tempdir=str(tmp)
    m=w.Iris(out,trace=False)
    cases=[];errors=[];requests=[]
    # Probe both sides of the compact bank boundary and a high class ID.
    n=info['compact']['children']
    cut=0
    # Read the actual conditionals. The registry may have no old modes.
    live=0
    for j in range(len(m.b['even'])):
        if live==n:
            cut=j
            break
        nodes=(2*j,2*j+1)
        same=all(all(z==k for row in [*m.b['wings'][k],m.b['bridge'][k][k%2]] for z in row)
                 for k in nodes)
        live+=2 if same else 4
    plan=w.read(out/'wide-plan.json')
    labels=plan['classes']
    picks={x for x in (0,1,18,19,len(labels)-1) if x<len(labels)}
    for entry in plan['additions']:
        if entry['start']<=cut<entry['start']+entry['slots']:
            j=labels.index(entry['name'])
            picks.update([max(0,j-1),min(len(labels)-1,j+1)])
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=str(chrome),headless=True,args=[
            '--disable-gpu','--disable-background-networking','--disable-component-update',
            '--disable-default-apps','--disable-sync','--no-first-run','--disable-extensions',
            '--host-resolver-rules=MAP * ~NOTFOUND','--proxy-server=127.0.0.1:9',
            '--force-color-profile=srgb','--renderer-process-limit=1'])
        version=browser.version
        try:
            ctx=browser.new_context(offline=True,java_script_enabled=False,device_scale_factor=1,
                            service_workers='block',viewport=dict(width=810,height=555))
            page=ctx.new_page()
            page.on('request',lambda r:requests.append(r.url) if not r.url.startswith(('file:','data:')) else None)
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.on('console',lambda e:errors.append(str(e.text)) if 'font' in e.text.lower() or 'OTS' in e.text else None)
            for idx in sorted(picks):
                prompt=m.prior['prompts'][idx]
                if idx%2 and m.b['M']>32:
                    prompt=m.b['atmospheres'][0]+' '+prompt
                seed=64 if idx%2 else 0
                line=m.text(prompt,seed)
                filename=root/f'sample{idx}.html'
                filename.write_text(case_html(line),encoding='utf8')
                expected=[m.palette[a] for _,a in m.sample(line)]
                for t in (0,8,16):
                    t0=time.perf_counter()
                    page.goto(filename.as_uri()+f'#p{t}',wait_until='load')
                    check=expected[t].repeat(4,axis=0).repeat(4,axis=1)
                    for delay in (0,.3,1):
                        if delay:time.sleep(delay)
                        img=page.locator('main').screenshot()
                        actual=np.asarray(Image.open(io.BytesIO(img)).convert('RGB'))
                        if np.array_equal(actual,check):break
                    else:
                        (root/'failed.png').write_bytes(img)
                        raise ValueError((idx,t,actual.shape,errors[:6],requests[:3]))
                    cases.append(dict(index=idx,prompt=prompt,seed=seed,choices=m.choices,step=t,pixels=w.sha(actual),
                                      elapsed=round(time.perf_counter()-t0,3),retried=delay>0))
                print('Matched script-disabled Chrome',idx,flush=True)
        finally:browser.close()
    w.check(not requests and not errors,('Unexpected network or font warning',requests,errors))
    w.write(root/'passed.json',dict(font=info['font'],chrome=version,externalRequests=requests,
                                     scriptsEnabled=False,diagnostics=errors,cases=cases))
    print('Matched',len(cases),'script-free screenshot frames',version,root.name)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('key')
    args=p.parse_args()
    w.check(re.fullmatch(r'[a-z0-9-]+',args.key),'Unknown test key')
    test(LAB/args.key)
