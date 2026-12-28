"""Assemble the private research front door from exact native trial receipts."""
from independent_pairs import *
import html,base64
portal=PH/'harbor.html'
digits=STORE/'layers/harbor/one-digit'
def study():
    report=read(d/'random.json')
    assert sha((d/'random-plan.json').read_bytes())==report['plan']
    plan=read(d/'random-plan.json')
    ss=report['results']
    buf={}
    for key,v in ss.items():
        f=d/(key+'-random.npy')
        x=np.load(f)
        assert sha(x)==v['digest'] and sha((PH/'lumen'/key/'Latent.ttf').read_bytes())==v['font']
        assert x.shape==(2,32,2,128,192,3)
        assert dist(x[:,:,0],x[:,:,1])==v['highBits']
        for i,r in enumerate(v['cases']):
            j,k,b=np.unravel_index(i,(2,32,2))
            assert sha(x[j,k,b])==r['pixels'] and plan['draw'][k][b]==r['seed']
        buf[key]=x
    assert ss['solis']['highBits']['both']==0
    # No best-of selection. Every output from both randomized prefixes for
    # each subject and both native fonts, sorted by the first character.
    canvas=Image.new('RGB',(4*424+24,16*318+120),'#122128')
    draw=ImageDraw.Draw(canvas)
    def label(x,y,s,c='#e9f2f2',n=16):draw.text((x,y),s,fill=c,font=typography(n,True))
    label(18,10,'Same two random inputs    /    Solis above, Harbor below    /    64 pairs, all 256 shaped lines',n=24)
    label(18,46,'Read across each cell. Both seeds share the first noise symbol. A dot marks a large change by the fixed color and light test. No subject screen.',c='#b5dcc7')
    flips=0
    for j,p in enumerate(labels):
        for k,(a,b) in enumerate(plan['draw']):
            x=22+k%4*424;y=84+(j*8+k//4)*318
            label(x,y,p[2:].title()+'   '+str(k).zfill(2))
            label(x+98,y,str(a)+'     /     '+str(b),c='#c1d5dc',n=15)
            for i,key in enumerate(models):
                A,B=buf[key][j,k]
                if dist(A[None],B[None])['both']:
                    flips+=1
                    draw.ellipse((x+395,y+87+i*134,x+405,y+97+i*134),fill='#ffbf65')
                canvas.paste(Image.fromarray(A),(x,y+27+i*134))
                canvas.paste(Image.fromarray(B),(x+196,y+27+i*134))
    label(18,canvas.height-34,'Native glyph colors at 192 × 128   ·   TF Flowers CC BY 2.0   ·   PD12M Commons CC0   ·   Adjacent credits   ·   Private research',n=15)
    assert flips==ss['harbor']['highBits']['both']
    canvas.save(d/'random-pairs.png')
    return flips
def line(info,flag):
    entry=info[flag]
    path=digits/entry['text']['file']
    assert sha(path.read_bytes())==entry['text']['sha256']
    return path.read_text('ascii')
def portable(text,test):
    # No JS and no relative resources. Keep all three credits inside the file.
    home=PH/'lumen/harbor'
    def uri(name,mime):
        blob=(home/name).read_bytes()
        if name=='Latent.ttf':assert sha(blob)==test['font']
        return 'data:'+mime+';base64,'+base64.b64encode(blob).decode('ascii')
    text=text.replace('Photo study &nbsp; / &nbsp; 19 subjects','Type experiment &nbsp; / &nbsp; four portraits')
    text=text.replace('font-src \'self\' file:', 'font-src data:')
    text=text.replace('Private · offline study','Offline · no JavaScript')
    text=text.replace('url("lumen/harbor/Latent.ttf")','url("'+uri('Latent.ttf','font/ttf')+'")')
    i=text.index('<div class="row">')
    j=text.index('</div>\n<div class="cards">',i)
    text=text[:i]+'''<p>Choose Dog 13 and change <strong>F</strong> to <strong>3</strong>. Select <strong>Show text</strong> to read or copy the complete input.</p>
'''+text[j:]
    i=text.index('<div class="tools">')
    j=text.index('<footer>',i)
    text=text[:i]+'''<details open><summary>How can a letter change the picture?</summary>
<p>Each version is one unbroken line of text. It starts with a prompt and a vertical bar. Then 12,296 symbols provide the random choices. The fourth one tells the middle of this portrait which of two variations to sample. Its neighbors depend on that choice. All four examples change just one symbol and hold the rest of the line fixed.</p>
<p>The browser reads 16 rounds of substitutions and draws 6,144 small color patches. The buttons switch between complete text lines with CSS. This document contains the TrueType font, the eight lines and credits. It contains no image files. Use a desktop browser with color font support.</p>
<p>A larger model learned from photographs offline. The compact model in the font learned from its samples and real photos. The possible compositions are limited. These selected pairs demonstrate control over the learned choices. They do not measure how often random seeds change a scene.</p>
</details>
'''+text[j:]
    for file in ('TF-FLOWERS-CREDITS.txt','COMMONS-CREDITS.txt','LICENSE-Metadata.txt'):
        text=text.replace('href="lumen/harbor/'+file+'"','download="'+file+'" href="'+uri(file,'text/plain;charset=utf-8')+'"')
    assert text.count('href="data:')==text.count('href=')==3
    assert text.count('url("data:font/ttf;')==1 and text.count('<pre ')==8 and '<script' not in text
    assert 'file:' not in text and 'http://' not in text and 'https://' not in text
    dest=PH/'downloads/Harbor-One-Character.html'
    dest.write_text(text,encoding='utf8',newline='\n')
    print(dest.name,dest.stat().st_size)
    return sha(dest.read_bytes())
def build():
    flips=study()
    info=read(digits/'pairs.json')
    test=read(d/'ablation/harbor.json')
    assert test['font']==sha((PH/'lumen/harbor/Latent.ttf').read_bytes()) and test['allSix']==56
    assert test['coarse']['both']==64 and read(d/'ablation/solis.json')['coarse']['both']==0
    cards=[];buttons=[];rules=[];radios=[]
    for j,rec in enumerate(info['cases']):
        base,edit=[line(rec,kind) for kind in ('base','edit')]
        i=rec['index0']
        assert len(base)==len(edit)==12303 and [l for l,(a,b) in enumerate(zip(base,edit)) if a!=b]==[i]
        assert i==base.index('|')+4 and rec['prompt']==base.split('|')[0]
        if rec['seed']<32:
            witness=next(t for t in test['cases'] if (t['prompt'],t['seed'])==(rec['prompt'],rec['seed']))
            assert witness['edit']==sha(edit.encode()) and witness['modified']==rec['edit']['rgb']['192']['sha256']
        desc=rec['prompt'][2:].title()+' '+str(rec['seed'])
        radios.append(f'<input type="radio" name="which" id="view{j}" aria-label="{desc}"'+(' checked' if not j else '')+'>')
        buttons.append(f'<label for="view{j}">{desc}</label>')
        # The initial visible node must not depend on a later radio button
        # appearing in the final chunk of an embedded font document.
        rules.append(f'#view{j}:checked ~ .card{j}{{display:block}}')
        rules.append(f'#view{j}:checked ~ .legend label[for=view{j}]{{background:#fdf4e4;color:#202429}}')
        rules.append(f'#view{j}:focus-visible ~ .legend label[for=view{j}]{{outline:3px solid #378fe7}}')
        a,b=base[i],edit[i]
        prefix=html.escape(base[:i]);suffix=html.escape(base[i+1:14])
        cards.append(f'''<div class="plate card{j}">
<div class="box">
<pre class="origin" tabindex="0" translate="no" spellcheck="false">{html.escape(base)}</pre>
<pre class="variant" tabindex="0" translate="no" spellcheck="false">{html.escape(edit)}</pre>
</div>
<div class="pager"><code>{prefix}<mark><span class="first">{a}</span><span class="swap">{b}</span></mark>{suffix}…</code>
<span class="flip"><input type="checkbox" id="flip{j}" aria-label="Switch the fourth noise symbol between {a} and {b}"><label for="flip{j}"><span class="question">Change {a} to {b}</span><span class="result">Restore {a}</span></label></span></div>
</div>''')
    tiers=STORE/'layers/harbor/tiers/index.html'
    assert tiers.is_file()
    text=(ROOT/'harbor.html').read_text('utf8')
    for field,t in [('RADIOS',''.join(radios)),('CASES','\n'.join(cards)),('RULES','\n'.join(rules)),('BUTTONS',''.join(buttons)),
                    ('RATE',str(flips/64*100)),('HITS',str(flips)),('TIERS',tiers.as_uri())]:
        assert text.count('@@'+field+'@@')==1
        text=text.replace('@@'+field+'@@',t)
    assert '@@' not in text and not re.search(r'<(img|script|picture|svg|canvas|iframe|object)|data:|https?://',text)
    separate=portable(text,test)
    for href in re.findall(r'href="([^"]+)"',text):
        assert href==tiers.as_uri() or (PH/href).resolve().is_relative_to(PH.resolve()) and (PH/href).is_file(),href
    portal.write_text(text,'utf8',newline='\n')
    put(d/'portal.json',dict(standalone=separate,html=sha(portal.read_bytes()),source=sha((digits/'pairs.json').read_bytes()),font=test['font'],
            random=sha((d/'random-pairs.png').read_bytes()),count=flips))
    print(portal,portal.stat().st_size,sha(portal.read_bytes()))
if __name__=='__main__':build()
