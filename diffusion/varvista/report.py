"""Assemble private, local HTML around the numerical boards. No scripts or network calls."""
from pathlib import Path
from html import escape
from html.parser import HTMLParser
import sys,hashlib,json,re,os
BASE=Path('E:/Glyphs/Neuron-Research/vista')
def read(k):return json.loads((BASE/k).read_bytes())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def percentage(x):return f'{100*x:.1f}%'
def interval(t):
    if t["lo"] is None:return f'{t["mean"]:.5f}'
    return f'{t["mean"]:.5f} [{t["lo"]:.5f}, {t["hi"]:.5f}]'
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
def document(step,start,main,links,fit):
    coverage=fit["training"]
    count=len(fit["classes"])
    held=sum(sum(coverage[k]["heldCounts"].values()) for k in ("flowers","commons"))
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self' file:; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Vista · private offline teacher</title>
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
<h1>Vista<span style="color:var(--accent)">.</span></h1>
<p class="lead">One shared diffusion model now has {count} classes. The starting point was a five-flower model. Every generated image starts from a label and Gaussian noise.</p>
<dl><div><dt>Training photos</dt><dd>{coverage["total"]:,}</dd></div><div><dt>Reserved photos</dt><dd>{held:,}</dd></div>
<div><dt>Parameters</dt><dd>{(7321292+(count-5)*256)/1e6:.2f} M</dd></div><div><dt>Output</dt><dd>96 × 64</dd></div></dl>
{start}{main}
<section><small>Source record</small><h2>Private research files</h2>
<p>The model runs in PyTorch. OpenType inference and free-form language are outside this experiment. The five flower classes use the TensorFlow archive with its inherited credits. Other classes use the curated Wikimedia Commons subset. Every sheet containing a real photo has an adjacent attribution record. The new split is known-author, session and similarity grouped. Some authors remain unknown, so this cannot guarantee a photographer-disjoint split.</p>{links}</section>
<footer>Keep this folder private. The pages and images open from disk. Click any sheet to inspect it at full size.</footer>
</main></body></html>"""
def section(n,t):return f'<section><small>{escape(n)}</small><h2>{escape(t)}</h2>'
def reveal(t,k,title,desc):return '<details><summary>'+escape(t)+'</summary>'+figure(k,title,desc)+'</details>'
def overview(fit,n,draft):
    key=f'panel-{n:06d}'
    nclasses=len(fit['classes'])
    title='In progress.' if draft else 'Final weights.'
    start=figure(key+'-all0',title,'All classes at one seed. Guidance 1.7 uses more of the class-specific prediction than guidance 1.0.')
    content=section('01 / Noise held constant','How much does the class label change?')
    content+='<p>Changing the guidance can strengthen colors and outlines. The same three seeds repeat across the classes and guidance values below. These exploratory seeds are separate from the final quantitative comparisons.</p>'
    for k in range(0,nclasses,7):
        desc=', '.join(fit['classes'][k:k+7])
        content+=reveal(desc,key+'-'+str(1+k//7),'Same seeds, three guidance levels.','Read down each column to compare labels.')
    content+=reveal('Compare with the original flower model',key+'-base','Paired retention check.','Both networks receive the same initial noise, labels and guidance of 1.7.')
    if (BASE/'evolution-1.png').exists():
        for k in range(0,nclasses,7):
            desc=', '.join(fit['classes'][k:k+7])
            content+=reveal('Progress through training / '+desc,'evolution-'+str(1+k//7),'Repeated seed.','Columns show optimization steps. Seed 903 remains fixed.')
    groups=fit['training']['groupWeights']
    keys=sorted(groups,key=lambda k:(groups[k]['groups'],k))
    weak=[k for k in keys if groups[k]['groups']<10]
    content+='<h2>Training coverage</h2><p>The new split is known-author, session and similarity grouped. Fewer groups means less independent evidence. The sampler caps a single photo at three times the within-category uniform mass and reduces the weight of classes with little support.</p>'
    if weak:
        content+='<p><strong>Limited diversity.</strong> '+escape(', '.join(weak))+' have fewer than ten known training groups. A sample that resembles one familiar view provides little evidence of generalization.</p>'
    stats=[]
    for k in keys:
        z=groups[k]
        stats.append([k,z['n'],z['groups'],percentage(z['maxImageBefore']),percentage(z['maxImageAfter']),
                         percentage(z['maxGroupAfter']),percentage(z['relativeWeight'])])
    content+=table(['Category','Photos','Groups','Peak image before','After','Largest group','Class weight'],stats)
    content+='</section>'
    return start,content

def results(fit,a,p):
    generated=p['generated']
    lower=p['denoising'];classes=fit['classes']
    content=section('02 / Unselected seeds','Free samples after training')
    content+=f'<p>The model produced {generated["count"]:,} images at 40 steps, using the same 32 fresh seeds for each category and three guidance levels. The following sheets use the first six seeds in order.</p>'
    for k in range(0,len(classes),7):
        desc=', '.join(classes[k:k+7])
        for i,g in enumerate((1.,1.7,2.5)):
            content+=reveal(f'Guidance {g} / '+desc,'free-'+str(i)+'-'+str(1+k//7),'Unselected seeds.','Each column shares one seed.')
        content+=reveal('Denoising / '+desc,'trajectory-'+str(1+k//7),'Clean estimates.','The same noise is used for every label. Guidance 1.7.')
    content+='</section>'+section('03 / Held photographs','What changed on real photos?')
    content+='<p>Lower velocity error means better denoising. Each held photo shares its noise and class with a training peer. The other two columns show how much more error appeared when we swapped or removed the label. Brackets are approximate 95% intervals from resampling source groups.</p>'
    comparisons=[]
    for key,name in [('petals','Petals on flowers'),('flowers','Vista on flowers'),('commons','Vista on new classes')]:
        z=lower[key]['aggregate']
        comparisons.append([name,lower[key]['rows'],f'{z["train"]:.5f}',f'{z["held"]:.5f}',interval(z['wrongMinusCorrect']),interval(z['unconditionalMinusCorrect'])])
    content+=table(['Model and data','Held','Train','Held','Wrong minus correct','No label minus correct'],comparisons)
    content+='<p>On the original held flower set, the change in error from Petals to Vista was '+interval(lower['heldFlowerDifference'])+'. Negative values favor the expanded model.</p></section>'
    content+=section('04 / Color and edges','Which visual cues carry the label?')
    content+='<p>A fixed nearest-neighbor test looks at color and grayscale gradients. It measures low-level resemblance, which can reflect color, framing or background alone. A high score does not establish recognizable anatomy.</p>'
    rows=[]
    for name,pr in [('Held photographs',a['heldProxy'])]+[('Generated / '+k,v['proxy']) for k,v in a['scores'].items()]:
        rows.append([name]+[percentage(pr[t][scope]) for scope in ('old','new') for t in ('color','grayGradient','mixed')])
    content+=table(['Images','Flowers / color','Edges','Mixed','New / color','Edges','Mixed'],rows)
    per=[]
    main=a['scores']['1.7']['proxy']
    for j,c in enumerate(classes):
        src=fit['training']['commons' if j>=5 else 'flowers']
        perc=lambda x:'n/a' if x is None else percentage(x)
        per.append([c,src['categoryCounts'][c],src['heldCounts'].get(c,0),perc(a['heldProxy']['mixed']['recall'][j]),
                       perc(main['color']['recall'][j]),perc(main['grayGradient']['recall'][j]),perc(main['mixed']['recall'][j])])
    content+=table(['Category','Train','Held','Held / mixed','CFG 1.7 / color','Edges','Mixed'],per)
    if (BASE/'probe-test.json').exists():
        probe=read('probe-test.json')
        assert probe['teacher']==a['teacher']
        content+='<h2>Independent classifier</h2><p>A randomly initialized convolutional classifier trained on the training set alone predicts the category from 48 × 32 samples. Its grayscale control removes color and its shuffled control rearranges 24 square tiles. If the classifier still recognizes shuffled images, colors or local textures might explain some of its score.</p>'
        values=[]
        for title,vals in [('Train subset',probe['reference']['train']),('Held photographs',probe['reference']['test'])]+[('Generated / '+k,v) for k,v in probe['generated'].items()]:
            values.append([title]+[percentage(vals[k][scope]) for scope in ('old','new') for k in ('rgb','gray','scrambled')])
        content+=table(['Images','Flowers / RGB','Gray','Shuffled','New / RGB','Gray','Shuffled'],values)
    content+='</section>'+section('05 / Source resemblance','How close are the nearest photos?')
    c=a['copies'];count=c['sampleToTrain']['aboveRealP99']
    content+=f'<p>The crop search compared 12 transforms of every training photo at 24 × 16. Its strongest matches are useful for checking possible copies. {count} generated images exceeded the 99th percentile of held-to-train matches. Similarity is not proof of copying. The search can also miss altered copies.</p>'
    for k in range(0,len(classes),7):
        desc=', '.join(classes[k:k+7])
        content+=reveal('Real and sampled / '+desc,'reference-'+str(1+k//7),'Source photographs and samples.','Source photos were selected by pixel digest order. Generated samples use the first seed.')
        content+=reveal('Closest photographs / '+desc,'nearest-'+str(1+k//7),'RGB comparisons.','The left column shows a generated sample. Other columns show its closest training and held photos at 24 × 16 and 96 × 64.')
        content+=reveal('Crops and reflections / '+desc,'nearest-aligned-'+str(1+k//7),'Best match at guidance 1.7.','Each row shows the first seed and the closest seed to any training source. Each sample is paired with its closest original photo.')
    return content+'</section>'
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
    links=[('Flower license and credits','tf-LICENSE.txt'),('Training manifest','provenance.json')]
    fit=read('provenance.json')
    links.extend([(k,'commons-'+k) for k in fit['training']['commons']['credits'] if re.fullmatch(r'[a-zA-Z0-9._-]+',k)])
    if (BASE/'protocol.json').exists():links.append(('Evaluation plan','protocol.json'))
    if draft:
        n=max(int(k.stem.split('-')[1]) for k in BASE.glob('panel-*-all0.png'))
        start,content=overview(fit,n,True)
        path='training.html'
    else:
        a=read('analysis.json');p=read('postfit.json')
        assert a['teacher']==p['frozen']['teacher']==read('frozen.json')['teacher']
        n=p['frozen']['step']
        start,content=overview(fit,n,False)
        content+=results(fit,a,p)
        links.extend([('Denoising checks','postfit.json'),('Class and distance metrics','analysis.json'),
            ('Crop search','search.json')])
        if (BASE/'probe-test.json').exists():links.append(('Independent classifier','probe-test.json'))
        path='report.html'
    html=document(n,start,content,assets(links),fit)
    c=Links();c.feed(html)
    assert 'http:' not in html and 'https:' not in html
    p=BASE/path
    tmp=p.with_suffix('.tmp')
    tmp.write_bytes(html.encode('utf-8'));os.replace(tmp,p)
    print(p,len(c.files),'verified local links')
if __name__=='__main__':main()
