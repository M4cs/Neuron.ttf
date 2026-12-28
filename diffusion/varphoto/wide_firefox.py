"""Check Wide in local, offline Firefox with JavaScript disabled.

Use the same model key and optional --picks file as wide_demo.py. Existing
specimens are reused by content hash. The default covers all stages for the
first example and the final stage for each subsequent example. Pass --full
to check every stage on every example at desktop and phone viewport widths.
"""
import argparse
import base64
import io
import json
from pathlib import Path
import sys
import time

from wide_demo import HERE, build, check, digest, save, sha, Image, np

# The same disposable offline Firefox profile as the Harbor scriptless tests.
sys.path[:0] = [str(HERE.parent / 'varoptic/vistaproof'), str(HERE.parent / 'varplain')]
from surface import firefox


def verify(out, model, pairs, lines, reference, full=False):
    checks = out / ('firefox-' + str(time.time_ns()))
    checks.mkdir()
    rows, toggled, layouts = [], [], []
    with firefox(checks, enable=False) as (browser, _):
        version = browser.page.info['capabilities']['browserVersion']
        browser.view(1440, 1820)
        browser.page.load((out/'Proof.html').as_uri())
        browser.page.ready()
        # External WebDriver inspection only. No JS in the specimen.
        check(browser.js("matchMedia('(scripting: none)').matches && !document.scripts.length"),
              'Page scripting enabled')
        check(browser.js("!document.querySelector('img,canvas,svg,video,iframe')"), 'Visual asset')

        def query(expression):
            return json.loads(browser.js('JSON.stringify('+expression+')'))

        def activate(control, force=False):
            key = 'document.getElementById('+json.dumps(control)+')'
            if not force and browser.js(key+'.checked'):
                return
            x,y,w,h = query('Array.from(['+key+'].map(n=>n.getBoundingClientRect()))'
                            '.map(r=>[r.x,r.y,r.width,r.height])[0]')
            check(w > 0 and h > 0, ('Hidden control', control))
            browser.at(round(x+w/2), round(y+h/2))
            time.sleep(.06)
            if not force:
                check(browser.js(key+'.checked'), ('Could not select',control))

        def capture(width, j, stage, restored=False):
            value = query("Array.from(document.querySelectorAll('pre')).filter(n=>n.offsetHeight)"
                          ".map(n=>{const s=getComputedStyle(n), b=n.parentNode.getBoundingClientRect();"
                          "return [n.id,s.fontFamily,s.fontVariationSettings,b.x,b.y,b.width,b.height]})")
            check(len(value) == 1, 'Multiple visible lines')
            name,family,axis,x,y,w,h = value[0]
            check(name == f'line{j}' and family == 'Wide' and 'PLAY' in axis and
                  float(axis.split()[-1]) == stage, (name,family,axis))
            scale = 4 if width > 1000 else 2
            check(w == 192*scale and h == 128*scale, ('Bad viewport',w,h))
            expected = reference[j][stage].repeat(scale,axis=0).repeat(scale,axis=1)
            clip = dict(type='box',x=round(x),y=round(y),width=w,height=h)
            for delay in (0,.3,.8):
                if delay:
                    time.sleep(delay)
                snap = browser.page.call('browsingContext.captureScreenshot',
                                         context=browser.page.ctx,origin='viewport',clip=clip)
                png = base64.b64decode(snap['data'])
                rgb = np.asarray(Image.open(io.BytesIO(png)).convert('RGB'))
                if np.array_equal(rgb,expected):
                    rows.append(dict(width=width,index=j,step=stage,restored=restored,
                                     digest=sha(rgb),pixels=int(w*h),retried=delay>0))
                    return
            save(checks/'mismatch.png',png)
            browser.capture().save(checks/'failure.png')
            different = int(np.any(rgb!=expected,2).sum()) if rgb.shape == expected.shape else 'size'
            raise ValueError(('Screenshot mismatch',width,j,stage,different,clip,rgb.shape))

        for width in (320,360,430,640,768,871,1024,1221,1440,390):
            browser.view(width,1820)
            time.sleep(.12)
            layout = query("[innerWidth,document.documentElement.clientWidth,document.documentElement.scrollWidth,"
                           "Array.from(document.querySelectorAll('pre')).filter(n=>n.offsetHeight).length]")
            check(layout[0]==width and layout[2]<=layout[1] and layout[3]==1,('Overflow',layout))
            layouts.append(layout)
            if width not in (1440,390):
                continue
            activate('q0')
            activate('s16')
            browser.capture().save(checks/f'Proof-{width}.png')
            for j, line in enumerate(lines):
                activate(f'q{j}')
                node = f'document.getElementById("line{j}")'
                check(browser.js(node+'.textContent')==line, ('Text drift',j))
                token = browser.node(f'#line{j}')
                for stage in (range(17) if full or not j else [16]):
                    activate(f's{stage}')
                    capture(width,j,stage)
                activate('raw')
                check(browser.js('getComputedStyle('+node+').fontFamily')!='Wide'
                      and browser.js(node+'.textContent')==line, 'Reveal failed')
                activate('raw',True)
                check(browser.node(f'#line{j}')==token and browser.js(node+'.textContent')==line,
                      'Changed text node')
                toggled.append(sha(line.encode()))
                if not j:
                    capture(width,j,16,True)
            print('Firefox',width,'exact frames',len(rows), flush=True)
        check(browser.js("!performance.getEntriesByType('resource').some(x=>/^https?:/.test(x.name))"),
              'Unexpected network resource')
    save(checks/'passed.json',dict(browser='Firefox '+version,manifest=digest(out/'manifest.json'),
         full=full,externalRequests=[],exact=len(rows),scriptDisabled=len(rows),comparisons=rows,
         layouts=layouts,textToggleDigests=toggled))
    print(checks/'passed.json', flush=True)


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('model')
    cli.add_argument('--picks',type=Path)
    cli.add_argument('--full',action='store_true')
    args=cli.parse_args()
    verify(*build(args.model,args.picks),full=args.full)
