"""Assemble private, local HTML around the numerical boards. No scripts or network calls."""
from pathlib import Path
from html import escape
from html.parser import HTMLParser
import sys,hashlib,json,re,os
BASE=Path('E:/Glyphs/Neuron-Research/petals')
def read(k):return json.loads((BASE/k).read_bytes())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def percentage(x):return f'{100*x:.1f}%'
def interval(t):return f'{t["mean"]:.5f} [{t["lo"]:.5f}, {t["hi"]:.5f}]'
def nd(v):return f'{v:.2f}'
def figure(k,title,txt):
    credits=k+'.credits.json'
    extra=' · <a href="'+credits+'">Photo credits</a>' if (BASE/credits).exists() else ''
    return (f'<figure><a href="{k}.png"><img alt="{escape(title)}" src="{k}.png"></a>'
        f'<figcaption><strong>{escape(title)}</strong> {escape(txt)}{extra}</figcaption></figure>')
def table(head,rows):
    def tr(row,typ):
        return '<tr>'+''.join(f'<{typ}>'+escape(str(a))+f'</{typ}>' for a in row)+'</tr>'
    return '<div class="scroll"><table><thead>'+tr(head,'th')+'</thead><tbody>'+''.join(tr(q,'td') for q in rows)+'</tbody></table></div>'
def assets(named):
    return '<div class="source">'+' '.join('<a href="'+path+'">'+escape(title)+'</a>' for title,path in named)+'</div>'
def document(step,start,main,links):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self' file:; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Petals · private offline teacher</title>
<style>
:root {{ --ink:#222427; --accent:#a93d1f; --paper:#f6f4ea; --line:#d0d1c6; --sub:#434b4f }}
* {{ box-sizing:border-box }} body {{ margin:0; color:var(--ink); background:var(--paper); font:17px/1.58 'Segoe UI',sans-serif }}
main {{ max-width:1210px; margin:auto; padding:30px clamp(15px,4vw,64px) 72px }}
header {{ display:flex; flex-wrap:wrap; justify-content:space-between; gap:12px; align-items:center; border-bottom:1px solid var(--line); padding-bottom:17px }}
small,header,dt,th {{ font:600 12px/1.55 Consolas,monospace; text-transform:uppercase; letter-spacing:.055em }}
header span,small {{ color:var(--accent) }} h1 {{ font-size:clamp(56px,8vw,102px); letter-spacing:-.065em; margin:48px 0 0; line-height:1 }}
h2 {{ font-size:clamp(27px,4vw,39px); line-height:1.15; letter-spacing:-.04em; margin:.35em 0 16px }}
p {{ max-width:75ch }} p.lead {{ font-size:clamp(19px,2.15vw,24px); line-height:1.4; max-width:67ch }}
section {{ margin-top:62px; padding-top:20px; border-top:1px solid var(--line) }}
a {{ color:var(--accent); text-decoration-thickness:1px; text-underline-offset:.2em }} a:hover {{ color:var(--ink) }}
dl {{ display:grid; grid-template-columns:repeat(4,1fr); gap:16px; margin:32px 0 12px }}
dl div {{ padding-left:15px; border-left:2px solid var(--line) }} dt {{ color:var(--sub) }}
dd {{ font-size:clamp(21px,3vw,33px); font-weight:600; letter-spacing:-.04em; margin:2px 0 0 }}
figure {{ margin:24px 0 }} img {{ display:block; width:100%; height:auto; image-rendering:pixelated }}
figcaption {{ max-width:92ch; font-size:15px; color:var(--sub) }} figcaption strong {{ color:var(--ink) }}
details {{ margin:15px 0; border-left:2px solid var(--line); padding:8px 16px }} summary {{ cursor:pointer; font-weight:600 }}
.scroll {{ overflow:auto; margin:20px 0 }} table {{ border-collapse:collapse; width:100%; font-variant-numeric:tabular-nums }}
th,td {{ padding:10px 12px; text-align:right; white-space:nowrap; border-bottom:1px solid var(--line) }}
th:first-child,td:first-child {{ text-align:left; font-weight:600 }} tbody tr:hover {{ background:#efebdc }}
.source {{ display:flex; flex-wrap:wrap; gap:10px 22px; margin-top:16px; font-size:15px }}
code {{ overflow-wrap:anywhere; font-size:.83em }} footer {{ margin-top:52px; font-size:15px; color:var(--sub) }}
@media(max-width:670px) {{ dl {{ grid-template-columns:1fr 1fr }} body {{ font-size:16px }} section {{ margin-top:35px }} }}
</style></head>
<body><main><header><span>Glyphs / Private research</span>PyTorch · offline · {step:,} updates</header>
<h1>Petals<span style="color:var(--accent)">.</span></h1>
<p class="lead">What can a small diffusion model learn from five kinds of flowers? Each image starts with noise and a category. The photos stay on the research drive.</p>
<dl><div><dt>Training photos</dt><dd>3,125</dd></div><div><dt>Reserved photos</dt><dd>527</dd></div>
<div><dt>Parameters</dt><dd>7.32 M</dd></div><div><dt>Output</dt><dd>96 × 64</dd></div></dl>
{start}{main}
<section><small>Source record</small><h2>Private research files</h2>
<p>The model runs in PyTorch. OpenType inference and free-form language are outside this experiment. The loader groups crops by photographer. Every real photo appears with a companion attribution record under the archive’s CC BY 2.0 terms.</p>{links}</section>
<footer>Keep this folder private. The pages and images open from disk. Click any sheet to inspect it at full size.</footer>
</main></body></html>"""
def section(n,t):return f'<section><small>{escape(n)}</small><h2>{escape(t)}</h2>'
def reveal(t,k,title,desc):return '<details><summary>'+escape(t)+'</summary>'+figure(k,title,desc)+'</details>'
def overview(step):
    return (section('Training','One seed across checkpoints')
            +'<p>Each column holds the noise and category fixed while the model learns. The five rows use the same starting noise.</p>'
            +figure('evolution','Training history.','Every panel uses seed 41, guidance 1.7 and 32 reverse steps.')
            +reveal('Compare three guidance strengths','panel-%06d'%step,'Matched seeds.','Greater guidance strengthens the effect of the category and can overstate colors.')
            +'</section>')
def report(d,post):
    z=d['generated'];v=d['proxies']['held'];q=d['copySearch']
    e=post['denoising']['aggregate'];tr=e['train'];te=e['held']
    start=figure('free-1','The first six fresh seeds.','Every column shares initial noise across all five categories. The primary run uses guidance 1.7 and 40 reverse steps.')
    main=section('01 / Generation','How strongly does the category change the picture?')
    main+=('<p>Each of 64 fresh seeds is repeated across all five labels at three levels of classifier-free guidance. This gives 960 synthetic images. Each score comes from a simple nearest-neighbor classifier built on training photos. A fixed prediction across all five labels would score 20%.</p>')
    def row(t,p):return [t]+[percentage(p[j]['balanced']) for j in ('color','grayGradient','mixed')]
    main+=table(['Source','Color','Gray gradients','Combined'],[row('Real held photos',v)]+[row('Guidance '+g,r['proxy']) for g,r in z.items()])
    main+=('<p>The table shows average class recall. Color and background can be strong clues. Even high agreement does not establish realistic petals or human recognizability.</p>'
           +reveal('View guidance 1.0','free-0','Single conditional prediction.','The six seeds match the opening sheet.')
           +reveal('View guidance 2.5','free-2','Stronger guidance.','The same seeds receive stronger category influence.')
           +reveal('See one reverse trajectory','trajectory','Denoising.','Clean estimates over one noise trajectory, starting at step 40.')
           +'</section>')
    main+=section('02 / Real photographs','Does the model work on unseen photographers?')
    main+=f'<p>Each of the 527 held photos is paired with a distinct training image of the same category. They receive identical perturbations at five noise levels. Mean velocity error is {tr:.5f} on training pairs and {te:.5f} on the held set. The paired gap is {interval(e["gap"])}.</p>'
    main+=table(['Noise time','Train error','Held error','Wrong minus correct','Unlabeled minus correct'],
        [[k,f'{r["train"]:.5f}',f'{r["held"]:.5f}',f'{r["wrongMinusCorrect"]["mean"]:.5f}',f'{r["unconditionalMinusCorrect"]["mean"]:.5f}'] for k,r in post['denoising']['perTime'].items()])
    main+='<p>Lower error is better. Positive control differences favor correct conditioning. Brackets show a 95% interval from resampling held photographers. The gap includes scene and photographer differences.</p>'
    main+=figure('real-vs-synthetic','Real and synthetic.','For each category the real photos were chosen by minimum source hash, without visual selection. Synthetic samples use the first fresh seed.')+'</section>'
    main+=section('03 / Reuse','How close are the generated samples to individual photos?')
    main+='<p>Each search compares every sample to all 3,125 training photos. Lower RGB error means a closer match. The second test removes brightness offsets and contrast scale, then checks twelve combinations of cropping and horizontal reflection. High correlation can also arise from similar composition.</p>'
    def nnrow(title,r,c):
        return [title,nd(r['thumb']['rmse']['p50']),nd(r['native']['rmse']['p50']),nd(r['native']['rmse']['min']),
                f'{c["similarity"]["max"]:.3f}',str(c['aboveRealP99'])+' / '+str(c['count'])]
    main+=table(['Query','Median at 24','Median at 96','Min at 96','Max correlation','Over held P99'],
                [nnrow('Real held photos',d['heldReal'],q['testToTrain'])]+[nnrow('Guidance '+g,r['nearest']['train'],q['byGuidance'][g]) for g,r in z.items()])
    a,b=q['knownExact'],q['knownOffGrid']
    main+=f'<p>The search recovered the source of {a["idCorrect"]} of {a["count"]} direct controls and {b["idCorrect"]} of {b["count"]} tilted, rescaled and noisy controls. The held 99th percentile is {q["naturalP99"]:.3f}. This finite check can miss copied details and transformed matches.</p>'
    main+=figure('nearest-aligned','A closer look.','The first fresh seed and the highest-correlation seed at guidance 1.7 appear beside their matched training photos. Reference photos use their original framing.')
    main+=reveal('Compare thumbnail and native RGB matches','nearest-samples','Nearest candidates.','The two sizes can select different references. Uniform backgrounds sometimes score well.')
    main+=reveal('Inspect the closest RGB results per class','closest-rgb','Most similar pairs.','These examples deliberately select the lowest errors across all three guidance settings.')+'</section>'
    main+=overview(d['teacher']['step'])
    main+='<p>Final teacher SHA-256<br><code>'+d['teacher']['teacher']+'</code></p>'
    return start,main
class Links(HTMLParser):
    def __init__(self):
        super().__init__();self.files=set()
    def handle_starttag(self,tag,attrs):
        assert tag not in ('script','video','iframe','object','audio','form','link','base')
        for name,value in attrs:
            if name not in ('href','src'):continue
            assert re.fullmatch(r'[a-zA-Z0-9._-]+',value)
            assert (BASE/value).is_file()
            self.files.add(value)
def main():
    draft='--draft' in sys.argv
    links=[('License and credits','LICENSE.txt'),('Training manifest','provenance.json'),('Evaluation plan','protocol.json')]
    if draft:
        n=max(int(k.stem.split('-')[-1]) for k in BASE.glob('four-*.png'))
        start=figure('four-'+str(n),'In progress.','Four repeated exploration seeds at guidance 2.5. The held evaluation is pending.')
        content=overview(n)
        path='training.html'
    else:
        d=read('review.json');post=read('postfit.json')
        assert d['teacher']==post['frozen']==read('frozen.json')
        n=d['teacher']['step']
        start,content=report(d,post)
        links.extend([('Denoising checks','postfit.json'),('Class and distance metrics','review.json'),
            ('Crop search','search.json'),('Artifact digests','evidence.json')])
        path='report.html'
    html=document(n,start,content,assets(links))
    c=Links();c.feed(html)
    assert 'http:' not in html and 'https:' not in html
    p=BASE/path
    tmp=p.with_suffix('.tmp')
    tmp.write_bytes(html.encode('utf-8'));os.replace(tmp,p)
    if not draft:
        a=read('evidence.json')['artifacts']
        for k in c.files:
            if k!='evidence.json':assert a[k]==digest(BASE/k)
        checksum={'script':digest(Path(__file__)),'report':digest(p),'evidence':digest(BASE/'evidence.json')}
        (BASE/'presentation.json').write_bytes((json.dumps(checksum,indent=2)+'\n').encode())
    print(p,len(c.files),'verified local links')
if __name__=='__main__':main()
