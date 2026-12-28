"""Check the actual editable specimen, including the raw tape and binary download."""
from numerical import *
import io,base64
sys.path.insert(0,str(ROOT.parents[1]/'qa'))
from browser import browser,goto,resize,assertFit
def test(key):
    fit=Iris(key,False)
    d=fit.d
    info=read(d/'demo.json')
    spec=info['spec']
    assert info['page']==sha((d/'demo.html').read_bytes())
    size=fit.meta['height']
    seen=[];stages=0;downloads={};trials=[]
    for active in (False,True):
        with browser({'java_script_enabled':active}) as (ctx,errors):
            ctx.set_offline(True)
            p=ctx.new_page()
            p.set_default_timeout(30000)
            goto(p,(d/'demo.html').as_uri())
            useragent=p.evaluate('navigator.userAgent')
            assert p.locator('img,canvas,iframe,object,video,svg,picture').count()==0
            art=p.locator('#art')
            for width in [1440,1366,1024,872,804,790,390,360,320]:
                resize(p,width,900)
                assertFit(p)
                if width in (1440,390) and active:p.screenshot(path=d/f'editor-{width}.png',full_page=True)
                if width==1440 and not active:p.screenshot(path=d/'editor-noscript.png',full_page=True)
            resize(p,1440,1010)
            sample=spec['examples']
            for i,(label,value) in enumerate(sample):
                assert p.locator('.example .print').nth(i).text_content()==fit.text(label,value)
            if active:
                assert p.locator('#status').text_content()=='Running offline'
                files=[('ttf','Latent.ttf',spec['ttfSHA256']),('credits','TF-FLOWERS-CREDITS.txt',spec['photoCreditsSHA256'])]
                if spec.get('licenses'):
                    files.extend((k,f,spec['licenses'][f]) for k,f in [('commons','COMMONS-CREDITS.txt'),('metadata','LICENSE-Metadata.txt')])
                for element,path,want in files:
                    with p.expect_download() as item:
                        p.evaluate('id=>document.getElementById(id).click()',element)
                    item=item.value
                    assert sha(item.path().read_bytes())==want==sha((d/path).read_bytes())
                    downloads[item.suggested_filename]=want
            p.evaluate('''()=>{window.original=document.getElementById('art').firstChild;document.getElementById("screen").style.cssText='position:fixed!important;top:0;left:0;width:768px!important;height:512px!important;z-index:100;pointer-events:none'}''')
            for i,(label,value) in enumerate(sample if active else sample[:1]):
                if i:p.locator('.example').nth(i).evaluate('b=>b.click()')
                text=art.text_content()
                assert text==fit.text(label,value) and sha(text.encode())==info['checks'][i]['text']
                if active:
                    p.locator('#toggle').evaluate('b=>b.click()')
                    assert art.text_content()==text and 'text' in art.get_attribute('class')
                    p.locator('#toggle').evaluate('b=>b.click()')
                assert art.evaluate('e=>window.original===e.firstChild&&e.childNodes.length===1')
                wanted=list(fit.sample(text))
                for j in (range(17) if active and i==0 else [16]):
                    if active:p.locator('#stage').evaluate("(e,i)=>{e.value=i;e.dispatchEvent(new Event('input'))}",j)
                    raw=p.screenshot(clip=dict(x=0,y=0,width=768,height=512))
                    a=np.array(Image.open(io.BytesIO(raw)).convert('RGB'))
                    ref=fit.palette[wanted[j][1]]
                    b=ref.repeat(512//size,0).repeat(512//size,1)
                    diff=np.any(a!=b,2)
                    if diff.any():
                        (d/'failed.png').write_bytes(raw)
                        raise AssertionError((active,i,j,int(diff.sum())))
                    trials.append((active,i,j,sha(a)));stages+=1
            if active:
                p.evaluate('document.getElementById("screen").removeAttribute("style")')
                if spec.get('licenses'):
                    p.locator('#browse').click()
                    assert p.locator('#words button:visible').count()==len(spec['classes'])
                    p.locator('#words button').nth(7).click()
                    assert art.text_content().startswith(spec['classes'][7]+'|')
                    p.locator('#inspect summary').click()
                    for _ in range(100):
                        if len(p.locator('#line').input_value())>12000:break
                        p.wait_for_timeout(60)
                    else:raise AssertionError('Inspector did not receive the current tape')
                    raw=fit.text('a red panda in a forest',5173)
                    p.locator('#line').fill(raw);p.locator('#apply').click()
                    assert art.text_content()==raw==p.locator('#left').text_content()
                    p.locator('#alternate').fill('754')
                    assert p.locator('#right').text_content()==fit.text('a red panda in a forest',754)
                    p.locator('#line').fill(raw[:-1]);p.locator('#apply').click()
                    assert art.text_content()==raw and 'Paste' in p.locator('#report').text_content()
                    p.locator('#inspect summary').click()
                last=art.text_content()
                p.locator('#prompt').fill('this label is unavailable');p.locator('#go').click()
                assert art.text_content()==last and p.locator('#hint.error').count()
                p.locator('#prompt').fill('A White DAISY in the grass?!')
                p.locator('#seed').fill('4294967295');p.locator('#go').click()
                assert art.text_content()==fit.text('a white daisy in the grass',4294967295)
                p.locator('#next').click();assert art.text_content()==fit.text('a white daisy in the grass',0)
                p.locator('#prev').click();assert art.text_content()==fit.text('a white daisy in the grass',4294967295)
                p.locator('#replay').click()
                for _ in range(70):
                    p.wait_for_timeout(230)
                    if p.locator('#stage').input_value()=='16' and 'Replay' in p.locator('#replay').inner_text():break
                else:raise AssertionError('Replay did not finish')
                assert art.evaluate('e=>window.original===e.firstChild&&e.childNodes.length===1')
            assert not errors,errors
            print('Scripts',active,'verified',stages,'frames so far, downloads',len(downloads),flush=True)
    put(d/'editor-checks.json',dict(browser=useragent,sha=info['page'],frames=stages,rgbPixels=stages*768*512,trials=trials,downloads=downloads,offline=True,verbatim=True))
if __name__=='__main__':test(sys.argv[1])
