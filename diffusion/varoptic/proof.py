"""Offline, script-free local proof. Font data and complete text strings only."""
from fit import *
import base64,html,io
from PIL import Image
from playwright.sync_api import sync_playwright
BANKS=['Fine','Photo4','Photo2Small','Photo2']
NAMES=['VarFine · 16 colors · 2 × 2','Photo · 255 colors · 4 × 4','Compact · 255 colors · 2 × 2','Photo · 255 colors · 2 × 2']
ZOOM=2
W,H=192*ZOOM,128*ZOOM
LEFT,TOP=30,184
DX,DY=W+12,H+36
WIDTH,HEIGHT=2*LEFT+len(BANKS)*DX-12,TOP+DY*4+82
def page():
    photos=read(OUT/'sources.json')['cyclists']
    stats=read(OUT/'metrics.json')
    css=[]
    text=[]
    for j,(bank,label) in enumerate(zip(BANKS,NAMES)):
        path=OUT/bank
        font=(path/'Decode.ttf').read_bytes()
        st=stats['native'][bank]
        assert sha(font)==st['ttf_sha256']
        raw=base64.b64encode(font).decode()
        css.append(f'@font-face{{font-family:Opt{j};src:url(data:font/ttf;base64,{raw}) format("truetype")}}')
        x=LEFT+j*DX
        text.append(f'<h3 style="left:{x}px">{label}</h3><p class="measure" style="left:{x}px">{st["codes"]:,} codes · {st["bytes"]:,} font bytes · {st["utf8_bytes_per_picture"]:,} characters</p>')
        for i,line in enumerate((path/'cyclists.txt').read_text(encoding='ascii').splitlines()):
            assert sha(line.encode())==st['line_hashes'][i]
            y=TOP+i*DY
            text.append(f'<pre lang="en" dir="ltr" style="top:{y}px;left:{x}px;font-family:Opt{j}">{html.escape(line)}</pre>')
    for i,photo in enumerate(photos):
        y=TOP+i*DY+H+6
        text.append(f'<p class="credit" style="top:{y}px">{html.escape(photo["sourceTitle"])} &nbsp; / &nbsp; {html.escape(photo["author"])} &nbsp; · &nbsp; {photo["page"]} &nbsp; · &nbsp; CC BY 2.0</p>')
    flower=(OUT/'TF-FLOWERS-CREDITS.txt').read_text(encoding='utf-8')
    original='\n'.join(v for _,v in read(OUT/'Fine'/'codec.json')['credits'])
    body=f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; font-src data:; style-src 'unsafe-inline'; script-src 'none'">
<title>Neuron.ttf / Reconstruction proof</title>
<style>
{''.join(css)}
*{{box-sizing:border-box;padding:0;margin:0}}
body{{background:#10151d;color:#eef3f8;min-width:{WIDTH}px;font:17px/1.3 'Segoe UI',sans-serif}}
main{{height:{HEIGHT}px;width:{WIDTH}px;position:relative}}
h1,h2,h3,p,pre,noscript{{position:absolute;left:{LEFT}px}}
h1{{font-size:34px;top:19px}}
h2{{font-size:18px;top:75px;font-weight:400;color:#b4bfd0}}
h3{{font-size:21px;top:117px}}
.measure{{font-size:15px;top:150px;color:#b4bfd0}}
pre{{display:block;width:{W}px;height:{H}px;overflow:hidden;white-space:pre;font-size:{H}px;line-height:1;letter-spacing:0;font-feature-settings:"rlig" 1,"kern" 1;font-kerning:normal;color:#f03549}}
.credit{{color:#aeb9c8;font-size:15px}}
noscript{{color:#89e5c0;top:32px;left:auto;right:{LEFT}px;font-size:17px}}
footer{{position:absolute;font-size:15px;top:{HEIGHT-68}px;left:{LEFT}px;color:#b4bfd0}}
details{{margin:0 {LEFT}px 28px}}summary{{color:#89e5c0;cursor:pointer}}article{{font:14px/1.3 Consolas,monospace;white-space:pre-wrap;margin:18px 0}}
</style>
<main><h1>Neuron.ttf &nbsp; / &nbsp; Photo reconstruction in native type</h1>
<noscript>Scripts disabled</noscript>
<h2>Each picture is selectable text. The string specifies a code for every patch in the source image. No prompt or generative model is involved.</h2>
{''.join(text)}
<footer>Cropped, resized and vector-quantized from the credited originals under https://creativecommons.org/licenses/by/2.0/ &nbsp; · &nbsp; No endorsement implied.<br>
The three 255-color fonts share a palette learned from the TF Flowers training subset. Every frame is 192 × 128, shown at 2× scale.</footer></main>
<details><summary>Photographer credits and license notices</summary>
<article>{html.escape(original)}\n\nTF Flowers archive credits. The study uses 3,125 training images from the archive. Study transforms include resizing, palette learning and VQ.\n{html.escape(flower)}</article>
</details></html>"""
    assert not any(tag in body.lower() for tag in ('<script','<canvas','<img','<svg','<video'))
    dest=OUT/'proof.html'
    dest.write_bytes(body.encode())
    return dest
def check(data,label,version):
    im=np.array(Image.open(io.BytesIO(data)).convert('RGB'))
    assert im.shape==(HEIGHT,WIDTH,3),im.shape
    wrong=allwrong=0
    errors={}
    for j,bank in enumerate(BANKS):
        x=LEFT+j*DX
        checks=[]
        for i,original in enumerate(np.load(OUT/bank/'cyclists.npy')):
            y=TOP+i*DY
            tile=im[y:y+H,x:x+W]
            sampled=tile[ZOOM//2::ZOOM,ZOOM//2::ZOOM]
            pixels=np.repeat(np.repeat(original,ZOOM,axis=0),ZOOM,axis=1)
            bad=int((sampled!=original).any(axis=2).sum())
            badall=int((tile!=pixels).any(axis=2).sum())
            wrong+=bad
            allwrong+=badall
            checks.append(dict(cells=bad,scaled_pixels=badall))
        errors[bank]=checks
    stats=dict(browser=label,version=version,javaScriptEnabled=False,html_sha256=sha((OUT/'proof.html').read_bytes()),
        screenshot_sha256=sha(data),native_cells=4*4*128*192,all_pixels=4*4*H*W,
        mismatch_cells=wrong,mismatch_scaled_pixels=allwrong,per_bank=errors,zoom=ZOOM)
    (OUT/(label+'.png')).write_bytes(data)
    save(OUT/(label+'.json'),stats)
    print(label,version,'cell mismatches',wrong,'scaled pixel mismatches',allwrong,flush=True)
    if wrong: print(errors,flush=True)
    assert wrong==0
def chromium(src):
    print('Starting offline browser',flush=True)
    with sync_playwright() as p:
        print('Opening Chrome',flush=True)
        browser=p.chromium.launch(timeout=15000,channel='chrome',headless=True,ignore_default_args=['--no-sandbox'],args=['--disable-extensions','--disable-background-networking','--disable-gpu'])
        try:
            print('Opening page',flush=True)
            ctx=browser.new_context(java_script_enabled=False,offline=True,viewport={'width':WIDTH,'height':HEIGHT},device_scale_factor=1)
            tab=ctx.new_page()
            errors=[]
            tab.on('pageerror',lambda e:errors.append(str(e)[:200]))
            tab.on('console',lambda m:errors.append(str(m.text)[:200]) if m.type=='error' else None)
            tab.goto(src.as_uri(),wait_until='load',timeout=60000)
            print('Capturing',flush=True)
            data=tab.screenshot(timeout=60000)
            assert not errors,errors[:3]
            check(data,'Chrome',browser.version)
            ctx.close()
        finally:
            browser.close()
if __name__=='__main__':
    chromium(page())

