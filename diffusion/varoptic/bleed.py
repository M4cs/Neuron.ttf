"""Isolate seam leakage by changing only the background of real shaped text."""
from proof import *
import firefox,tempfile
SCALES=[1.5,1.75,2]
width=4*192*2
height=2*sum(round(128*s) for s in SCALES)
def demo(p):
    html0=(OUT/'proof.html').read_text(encoding='utf-8')
    fonts=html0.split('<style>',1)[1].split('*{box-sizing',1)[0]
    assert fonts.count('@font-face')==4
    panels=[]
    y=0
    for scale in SCALES:
        w,h=round(192*scale),round(128*scale)
        for color in ('black','white'):
            for j,bank in enumerate(BANKS):
                line=(OUT/bank/'cyclists.txt').read_text(encoding='ascii').splitlines()[0]
                panels.append(f'<pre style="position:absolute;left:{j*w}px;top:{y}px;background:{color};font-family:Opt{j};width:{w}px;height:{h}px;font-size:{h}px">{html.escape(line)}</pre>')
            y+=h
    body=f"""<!doctype html><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none';font-src data:;style-src 'unsafe-inline';script-src 'none'">
<style>{fonts}
*{{margin:0;padding:0;box-sizing:border-box}}pre{{line-height:1;white-space:pre;display:block;overflow:hidden;letter-spacing:0;font-feature-settings:"rlig" 1,"kern" 1;font-kerning:normal;color:#f03549}}
</style>{''.join(panels)}
<!-- Local only. Matej Jurco by Ludovic Péron, https://www.flickr.com/photos/ludo29/708804504/ , cropped and quantized. CC BY 2.0, https://creativecommons.org/licenses/by/2.0/ . Credits and license notices in adjacent proof.html. -->"""
    p.write_bytes(body.encode())
def chrome(p):
    with sync_playwright() as playwright:
        b=playwright.chromium.launch(channel='chrome',headless=True,ignore_default_args=['--no-sandbox'],
                args=['--disable-extensions','--disable-background-networking','--disable-gpu'],timeout=20000)
        try:
            ctx=b.new_context(java_script_enabled=False,offline=True,viewport=dict(width=width,height=height),device_scale_factor=1)
            tab=ctx.new_page()
            tab.goto(p.as_uri(),wait_until='load',timeout=60000)
            return tab.screenshot(timeout=60000),b.version
        finally: b.close()
def main(renderer=demo,dest='seams.json'):
    rates={}
    with tempfile.TemporaryDirectory(prefix='vqo-seams-',dir=OUT,ignore_cleanup_errors=True) as tmp:
        file=Path(tmp)/'test.html'
        renderer(file)
        for name,call in [('Firefox',lambda p:firefox.snapshot(p,width,height)),('Chrome',chrome)]:
            data,ver=call(file)
            shot=np.array(Image.open(io.BytesIO(data)).convert('RGB'))
            assert shot.shape==(height,width,3)
            y=0
            results={}
            for scale in SCALES:
                w,h=round(192*scale),round(128*scale)
                items={}
                for j,bank in enumerate(BANKS):
                    a=shot[y:y+h,j*w:(j+1)*w]
                    b=shot[y+h:y+2*h,j*w:(j+1)*w]
                    expect=np.load(OUT/bank/'cyclists.npy')[0].repeat(2,0).repeat(2,1)
                    ideal=np.array(Image.fromarray(expect).resize((w,h),Image.Resampling.BILINEAR)).astype(np.int16)
                    mean_error=float((np.abs(a-ideal).mean()+np.abs(b-ideal).mean())/2.)
                    if scale==2:
                        assert np.array_equal(a,expect) and np.array_equal(b,expect),bank
                    change=np.abs(b.astype(np.int16)-a)
                    items[bank]=dict(mae_bilinear=mean_error,affected_percent=100*float((change>2).any(-1).mean()),
                        mean_channel_change=float(change.mean()),max_channel_change=int(change.max()))
                results[str(scale)]=items
                print(name,scale,[(k,round(v['affected_percent'],2),round(v['mean_channel_change'],2)) for k,v in items.items()],flush=True)
                y+=2*h
            rates[name]=dict(version=ver,measurements=results)
    save(OUT/dest,rates)
if __name__=='__main__': main()

