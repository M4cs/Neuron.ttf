"""Produce a self-contained static comparison page with two local TTFs.
Only actual text and CSS. Cross-check every text and pixel receipt.
"""
from numerical import *
import html
folder=PH/'comparisons/heldmode'
models=['solis','harbor']
prompts=['a dog','a cat']
levels=(0,4,8,12,16)
def snapshot(name):
    d=PH/'lumen'/name
    doc=read(folder/(name+'.json'))
    assert sha((d/'Latent.ttf').read_bytes())==doc['font']
    for notice in ['COMMONS-CREDITS.txt','TF-FLOWERS-CREDITS.txt','LICENSE-Metadata.txt']:
        assert (d/notice).read_bytes()==(folder/notice).read_bytes()
    frames=np.load(folder/(name+'.npy'),mmap_mode='r')
    assert frames.shape==(2,32,4,128,192,3) and sha(frames)==doc['digest']
    used={(x['prompt'],x['seed']):x for x in doc['rows'] if x['native']}
    assert len(used)==256
    return doc,used,frames
def button(kind,stem,v,title,checked):
    id=stem+str(v)
    state=' checked' if checked else ''
    return f'<input type="radio" name="{kind}" value="{v}" id="{id}"{state}><label for="{id}">{title}</label>'
def build():
    docs=[];index={};images={}
    for model in models:
        doc,index[model],images[model]=snapshot(model)
        docs.append(doc['font'])
    fit=Iris('lumen/harbor',False)
    css=[f'main:has(#play{t}:checked){{ --step:{t} }}' for t in levels]
    cards=[];count=0
    for i,prompt in enumerate(prompts):
        for n in range(32):
            key=f'set-{i}-{n}'
            css.append(f'main:has(#pet{i}:checked):has(#start{n}:checked) .{key}{{display:grid}}')
            cards.append(f'<div class="set {key}">')
            for name in models:
                for b in (0,2):
                    j=n+32*b
                    line=fit.text(prompt,j)
                    entry=index[name][prompt,j]
                    pix=images[name][1-i,n,b]
                    assert entry['text']==sha(line.encode()) and entry['rgb']==sha(pix)
                    assert entry['choices']['style']==index[name][prompt,n]['choices']['style']
                    cards.append(f'<figure><figcaption><b>{name.title()}</b><small>Seed {j}</small></figcaption><div class="paper"><pre tabindex="0" spellcheck="false" translate="no" class="print">{html.escape(line)}</pre></div></figure>')
                    count+=1
            cards.append('</div>')
    fields=dict(SELECTORS='\n'.join(css),CARDS='\n'.join(cards),PETS=''.join(button('subject','pet',i,t[2:].title(),i==0) for i,t in enumerate(prompts)),
                SEEDS=''.join(button('start','start',i,f'{i:02d}',i==13) for i in range(32)),
                PLAY=''.join(button('play','play',i,str(i),i==16) for i in levels))
    page=(ROOT/'compare_fonts.html').read_text('utf8')
    for name,s in fields.items():
        assert '@@'+name+'@@' in page
        page=page.replace('@@'+name+'@@',s)
    assert '@@' not in page and count==256 and not re.search(r'<(script|canvas|img|svg|object|video|iframe|embed)|data:|https?://',page,re.I)
    path=PH/'compare.html'
    path.write_text(page,'utf8',newline='\n')
    sig=sha(path.read_bytes())
    print('Native text instances',count,'bytes',path.stat().st_size,sig)
    put(folder/'pair-proof.json',dict(sha=sig,models=dict(zip(models,docs)),nativeTexts=count))
if __name__=='__main__':build()
