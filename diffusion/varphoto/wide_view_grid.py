"""Export native seed sequences and a deterministic comparison with links."""
from pathlib import Path
from urllib.parse import urlencode
import argparse, base64, io, json, re, html
from wide_release import checked_source, check, digest, np, meaning, Image, sha, PROGRAM, views
from wide_demo import BROAD


def draw(web, path):
    path = path.resolve()
    check(path.is_relative_to(BROAD.parent) and not path.exists(), 'Choose a new folder on the research volume')
    page = (web/'site/neuron/harbor/index.html').read_text('utf8')
    seeds = json.loads(re.search('<script type="application/json" id="metadata">(.*?)</script>',page,re.S)[1])['viewSeeds']
    m, plan, built, fixture = checked_source('harbor85-16')
    check(not fixture and built['font']==PROGRAM, 'Wrong checkpoint')
    views(m, seeds)
    sections = []
    records = []
    for phrase, n in [('a castle',32),('a castle in snow',8),('a red panda',8),('a fox',8),('a city',8),('a bicycle',8)]:
        noun, cue = meaning(m.b,phrase)
        assert noun is not None
        table = m.b['byScene'][noun][cue]
        check(not cue or phrase=='a castle in snow','Unexpected cue')
        tiles, cells, fields, pixels = [], [], set(), set()
        for seed in seeds[:n]:
            line = m.text(phrase, seed)
            alphabet = line.split('|')[1]
            pos = (table[m.alphabet.index(alphabet[0])],m.alphabet.index(alphabet[3])//16)
            codes = m.font.shape(line,16)
            rgb = m.palette[codes]
            signature = sha(rgb.tobytes())
            fields.add(pos)
            pixels.add(signature)
            values = rgb.astype(np.float32) @ np.array([.299,.587,.114])
            values = values.reshape(8,16,12,16).mean((1,3))
            cells.append(values-values.mean())
            b = io.BytesIO()
            Image.fromarray(rgb).save(b,'PNG')
            image = base64.b64encode(b.getvalue()).decode()
            address = 'https://glyphs.maxbridgland.com/neuron/harbor/#'+urlencode(dict(v=85,prompt=phrase,seed=seed))
            tiles.append(f'<a href="{html.escape(address)}"><img src="data:image/png;base64,{image}" alt="{phrase} · {seed}" width="192" height="128"><span>Seed {seed}</span></a>')
            records.append(dict(prompt=phrase,seed=seed,controls=list(pos),inputSHA256=sha(line.encode()),pixels=signature))
        table = np.array(cells)
        gaps = np.sqrt(((table[:,None]-table[None])**2).mean((2,3)))[np.triu_indices(n,1)]
        print(phrase, 'starting fields',len(fields),'pixel hashes',len(pixels), 'centered coarse RMSE, min & median', round(float(gaps.min()),2), round(float(np.median(gaps)),2), 'below 5', int((gaps<5).sum()),'/',len(gaps))
        sections.append(f'<section><h2>“{phrase}” <small>{len(fields)} starting views · {n} seeds</small></h2><div>{"".join(tiles)}</div></section>')
    doc = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'">
<title>One prompt, different seeds · Harbor 85</title>
<style>
*{box-sizing:border-box}body{background:#f7f5ee;color:#171719;font:16px/1.35 system-ui;margin:0 auto;max-width:1690px;padding:28px 38px}
header{display:flex;align-items:baseline;justify-content:space-between;gap:8px;flex-wrap:wrap;border-bottom:1px solid #16171a;padding-bottom:13px}
h1,h2,p{margin:0}b,small,a{font:14px/1.2 Consolas,monospace}b{letter-spacing:.04em}b:before{content:"";background:#f95122;width:11px;height:11px;display:inline-block;margin-right:10px}
h1{font-size:36px;letter-spacing:-.053em}h2{display:flex;align-items:baseline;flex-wrap:wrap;gap:12px;letter-spacing:-.044em;margin:16px 0 12px;font-size:25px}
small{color:#605b58;letter-spacing:0}em{font-style:normal;color:#f74f21}
div{display:grid;grid-template-columns:repeat(8,minmax(0,1fr));gap:10px 9px}
a{display:block;text-decoration:none;color:inherit;border-radius:5px}
a:hover{color:#a83711;outline:2px solid #f74f21;outline-offset:2px}
img{display:block;width:100%;height:auto;border-radius:5px}span{display:block;margin-top:5px}p{font-size:15px}
section{padding-bottom:16px;border-bottom:1px solid #c6c2bb}
footer{padding-top:12px;font-size:14px;color:#46443c}
@media(max-width:970px){body{padding:16px}div{grid-template-columns:repeat(4,minmax(0,1fr))}h1{font-size:29px}}
@media(max-width:520px){div{grid-template-columns:repeat(2,minmax(0,1fr))}}
</style></head><body><header><h1>Harbor <em>85</em> · One prompt, different seeds</h1>
<b>NEURON.TTF &nbsp; / &nbsp; 192 × 128 &nbsp; / &nbsp; STEP 16</b>
<p>Follow the New view button from seed 0. Every picture is a capture of the font. Select one to open its prompt and seed.</p></header>"""
    doc += ''.join(sections)+"""<footer>Changing a seed can change the composition or just the texture. A specific cue can sharply reduce the number of starting views. Counts refer to the learned layouts, not to a human judgment of visual variety.</footer></body></html>"""
    path.mkdir(parents=True)
    (path/'index.html').write_bytes(doc.encode())
    (path/'measurements.json').write_bytes((json.dumps(dict(font=PROGRAM,inputs=records),indent=1)+'\n').encode())
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel='chrome',headless=True,ignore_default_args=['--no-sandbox'],args=['--disable-extensions'])
        pg=b.new_page(java_script_enabled=False,offline=True,viewport={'width':1675,'height':1024})
        pg.goto((path/'index.html').as_uri())
        assert pg.locator('img').count()==len(records)
        pg.screenshot(path=path/'views.png',full_page=True)
        bottom=pg.locator('section').nth(1).bounding_box()
        pg.screenshot(path=path/'castle.png',clip={'x':0,'y':0,'width':1675,'height':int(bottom['y']+bottom['height']+5)})
        b.close()


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('web',type=Path)
    cli.add_argument('output',type=Path)
    args=cli.parse_args()
    draw(args.web,args.output)
