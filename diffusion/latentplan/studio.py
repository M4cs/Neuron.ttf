"""Build a self-contained local UI next to Plan.ttf. No scripts, canvas, images or binary pixel data."""
from core import ROOT,OUT,load,save,check,sha
from program import Controller
from browser import eye_grid
import base64,html

STANDALONE=OUT/"portable/Neuron-Pose-Lab.html"

def render():
    m=Controller(True)
    check(m.font.path,load(ROOT/"verification.json")["font"])
    panels,seed=eye_grid(m,"a purple winged fox")
    controls=[]
    extra=[]
    keys=[]
    views=[]
    digits=[]
    lines=[]
    for i,(label,_,line,_) in enumerate(panels):
        digits.append(label[0])
        lines.append(line)
        controls.append(f'<input type="radio" id="p{i}" name="pose" aria-label="{html.escape(label)}"'+(' checked' if i==4 else '')+'>')
        keys.append(f'<label for="p{i}">{label[0]}</label>')
        views.append(f'<pre class="scene shot{i}" aria-label="A purple winged fox">{html.escape(line)}</pre>')
        extra.append(f'#p{i}:checked ~ main .shot{i}{{display:block}}#p{i}:checked ~ main [for=p{i}]{{background:var(--hit);color:white;border-color:var(--hit)}}')
        extra.append(f'#p{i}:focus-visible ~ main [for=p{i}]{{outline:3px solid navy}}')
    stages=[]
    for i in range(10):
        label=str(i) if i<9 else "▶ Loop"
        controls.append(f'<input type="radio" id="s{i}" name="step" aria-label="Denoising {label}"'+(' checked' if i==8 else '')+'>')
        stages.append(f'<label for="s{i}">{label}</label>')
        prop=f'font-variation-settings:"PLAY" {i}' if i<9 else "animation:play 4.8s steps(8,end) infinite"
        extra.append(f'#s{i}:checked ~ main .scene{{{prop}}}#s{i}:checked ~ main [for=s{i}]{{background:var(--ink);color:white;border-color:var(--ink)}}')
        extra.append(f'#s{i}:focus-visible ~ main [for=s{i}]{{outline:3px solid var(--hit)}}')
    marker=lines[0].index("|")+7
    assert len({q[:marker] for q in lines})==1 and len({q[marker+1:] for q in lines})==1
    short=''.join(f'<code class="shot{i}">{html.escape(line[:marker])}<b>{digit}</b>{line[marker+1:marker+10]}…</code>' for i,(digit,line) in enumerate(zip(digits,lines)))
    full=''.join(f'<code class="shot{i}">{html.escape(line[:marker])}<b>{digit}</b>{line[marker+1:]}</code>' for i,(digit,line) in enumerate(zip(digits,lines)))
    style="""
@font-face{font-family:Plan;src:url(Plan.ttf) format("truetype");font-display:block}
*{box-sizing:border-box;margin:0;padding:0}
:root{--hit:#f54d23;--ink:#171a24;--muted:#5a5960;--line:#cfcbc0;--paper:#f7f4eb;--zoom:8px;--mono:Consolas,"Courier New",monospace}
body{background:var(--paper);color:var(--ink);font:17px/1.45 "Segoe UI",Arial,sans-serif}
.wrap{max-width:1192px;padding:0 24px 40px;margin:auto}
header{height:80px;border-bottom:1px solid var(--line);display:flex;align-items:center;justify-content:space-between}
header div{display:flex;gap:10px;align-items:center;font:600 16px var(--mono)}
header div:before{content:"";height:13px;width:13px;background:var(--hit)}
a{color:inherit;text-decoration:none;font:600 14px var(--mono);border-bottom:1px solid var(--hit);padding:4px 0}
h1{font:bold clamp(40px,5.3vw,79px)/1.02 "Segoe UI",Arial,sans-serif;letter-spacing:-.065em;margin:30px 0 12px}
h1 span{color:var(--hit)}
.intro{color:var(--muted);font-size:19px;margin-bottom:28px}
main{display:grid;grid-template-columns:calc(96 * var(--zoom)) minmax(270px,1fr);gap:42px;align-items:start}
input{position:absolute;clip-path:inset(50%);width:1px;height:1px}
.shot0,.shot1,.shot2,.shot3,.shot4,.shot5,.shot6,.shot7,.shot8{display:none}
figure{background:#151321;color:#fff;border-radius:10px 10px 0 0;overflow:hidden}
.scene{font-family:Plan;font-size:calc(64 * var(--zoom));width:calc(96 * var(--zoom));height:calc(64 * var(--zoom));overflow:hidden;white-space:pre;letter-spacing:0;line-height:1;font-kerning:normal;font-feature-settings:"rlig" 1,"kern" 1}
figcaption,.steps,.overline,summary{font:600 14px/1.3 var(--mono)}
figcaption{display:flex;justify-content:space-between;align-items:center;padding:15px 17px;background:#1c1b2c}
figcaption span{color:#c2bbd4;font-size:13px}
.overline{color:var(--muted);text-transform:uppercase;letter-spacing:.06em;font-size:12px}
h2{font-size:26px;line-height:1.2;letter-spacing:-.04em;margin:8px 0}
aside p{font-size:16px;color:var(--muted)}
.keys{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:18px 0}
label{display:flex;align-items:center;justify-content:center;background:#fffcf5;border:1px solid #a8a499;border-radius:6px;cursor:pointer;user-select:none}
label:hover{border-color:var(--hit);background:#ffe2d9}
.keys label{height:62px;font:600 24px var(--mono)}
hr{border:none;border-top:1px solid var(--line);margin:22px 0}
.steps{display:grid;grid-template-columns:repeat(5,1fr);gap:6px;margin:16px 0 0}
.steps label{height:43px;font-size:15px}
.steps label:last-child{font-size:12px}
code{font:15px/1.55 var(--mono);overflow-wrap:anywhere}
b{background:var(--hit);color:white;padding:2px 3px;border-radius:2px}
.raw{grid-column:1/-1;border-top:1px solid var(--line);padding:17px 0;margin-top:-15px}
.raw .preview{display:flex;justify-content:space-between;align-items:center;gap:12px}
summary{cursor:pointer;margin:15px 0}
details code{background:#ebe6db;padding:15px;max-height:190px;overflow-y:auto;user-select:all}
@keyframes play{0%{font-variation-settings:"PLAY" 0}78%,100%{font-variation-settings:"PLAY" 8}}
@media(max-width:1149px){:root{--zoom:7px}main{gap:28px}}
@media(max-width:1039px){:root{--zoom:6px}.keys label{height:55px}}
@media(max-width:937px){:root{--zoom:5px}.keys label{height:45px}hr{margin:14px 0}.keys{margin:12px 0}}
@media(max-width:835px){:root{--zoom:min(8px,calc((100vw - 40px)/96))}.wrap{padding:0 20px 30px}main{display:flex;flex-direction:column;gap:18px}aside{width:100%}.keys label{height:48px}.raw{width:100%;margin-top:6px}.raw .preview{display:block}.raw code{margin-top:10px}header{height:58px}header div,a{font-size:12px}h1{margin-top:24px}.intro{font-size:16px}figcaption{font-size:13px}figcaption span{font-size:11px}}
"""
    page=f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; font-src 'self' file:">
<title>Neuron.ttf · Pose lab</title><style>{style}{''.join(extra)}</style>
<body><div class="wrap"><header><div>GLYPHS / Neuron.ttf</div><a href="Plan.ttf" download>Download 54.7 MB ↓</a></header>
<h1>One character <span>moves the fox.</span></h1>
<p class="intro">Choose a letter or number to change its head pose. The browser draws the scene by shaping one line of text.</p>
{''.join(controls)}
<main><figure><figcaption>A purple winged fox <span>96 × 64 · Plan.ttf</span></figcaption>{''.join(views)}</figure>
<aside><div class="overline">01 / Pose</div><h2>Move the head</h2><p>The same fox, wings and moonlight stay in place. Only one character in the line changes.</p>
<div class="keys">{''.join(keys)}</div>
<hr><div class="overline">02 / Denoising</div><h2>Reveal the scene</h2>
<p>Move from a fully masked grid to the final image. Each step runs inside the font.</p>
<div class="steps">{''.join(stages)}</div></aside>
<section class="raw"><div class="preview"><span class="overline">The selected text · {len(lines[0]):,} characters</span><div>{short}</div></div>
<details><summary>Show the entire line</summary>{full}</details></section>
</main></div></body></html>"""
    assert "<script" not in page and "<canvas" not in page and "<img" not in page
    (OUT/"studio.html").write_bytes(page.encode())
    source=OUT/"Plan.woff2"
    lock=load(ROOT/"compression.json")
    check(source,lock["woff2"])
    check(m.font.path,lock["font"])
    payload=base64.b64encode(source.read_bytes()).decode()
    standalone=page.replace("font-src 'self' file:","font-src data:")
    standalone=standalone.replace('url(Plan.ttf) format("truetype")',
        'url("data:font/woff2;base64,'+payload+'") format("woff2")')
    standalone=standalone.replace('<a href="Plan.ttf" download>Download 54.7 MB ↓</a>',
                                  '<a href="#line">View the text ↓</a>')
    standalone=standalone.replace('<section class="raw">','<section class="raw" id="line">')
    assert 'url(Plan.ttf)' not in standalone and 'href="Plan.ttf"' not in standalone
    assert standalone.count("data:font/woff2;base64,")==1
    STANDALONE.parent.mkdir(exist_ok=True,parents=True)
    STANDALONE.write_bytes(standalone.encode())
    return m,panels
if __name__=="__main__":
    render()
