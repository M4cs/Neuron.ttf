"""One portable, no-script comparison. All art is native text, with both fonts live."""
from transport import *
from html import escape
from base64 import b64encode
import argparse
LABELS={'unified':'3,456 · Unified','varsize10':'10k · Same designs','varnarrow10':'10k · Fewer designs',
        'varstrong10':'10k · More designs','varjoint10':'10k · Joint','varjoint50':'50k · Joint',
        'varwide50':'50k · Expanded','varwide10':'10k · Expanded','varpeak50':'50k · Summit',
        'varfresh50':'50k · Landscape','varfine50':'50k · Detail'}
def radio(group,id_,text,chosen):
    return f'<label><input id="{group}-{id_}" name="{group}" type="radio"'+(' checked' if chosen else '')+f'>{escape(text)}</label>'
def build(keys,dest,side_a,side_b):
    assert len(keys)==len(set(keys))
    assert {side_a,side_b}<=set(keys)
    panel=get(QA/'panel.json')
    assert panel['seeds']==list(range(16))
    css=[];fontlist=[];prompt=[];content=[]
    for key in keys:
        meta,data=transport(key)
        fontlist.append(meta)
        css.append('@font-face{font-family:'+key+';src:url(data:font/woff2;base64,'+b64encode(data).decode()+') format("woff2");font-display:block}')
        for code in ['A','B']:
            css.append('body:has(#'+code+'-'+key+':checked) .side'+code+'{--face:'+key+';--name:"'+LABELS[key]+'"}')
    for j,case in enumerate(panel['prompts']):
        name=case['name']
        caption=case['prompt']
        prompt.append(radio('topic',name,name.capitalize(),j==0))
        css.append('body:has(#topic-'+name+':checked) #'+name+'{display:block}')
        content.append(f'<section id="{name}"><h2>{escape(caption)}</h2><div class="grid">')
        for i,t in enumerate(panel['tapes']):
            assert h(t.encode())==panel['tapeSha256'][i]
            line=escape(caption+'|'+t+'.')
            content.append(f'<div class="duo"><div class="seed">Seed {i:02}</div>')
            for c in ['A','B']:
                content.append(f'<figure class="side{c}"><div class="tile"><pre dir="ltr" translate="no" spellcheck="false" tabindex="0">{line}</pre></div><figcaption>{c} · </figcaption></figure>')
            content.append('</div>')
        content.append('</div></section>')
    steps=''.join(radio('phase',i,str(i),i==8) for i in range(9))
    for i in range(9):css.append('body:has(#phase-'+str(i)+':checked){--play:'+str(i)+'}')
    opts=dict(HEAD='\n'.join(css),LABELS=' · '.join(LABELS[k] for k in keys),TOPICS=''.join(prompt),STEPS=steps,ART='\n'.join(content))
    for code,chosen in [('A',side_a),('B',side_b)]:
        opts[code]=''.join(radio(code,k,LABELS[k],k==chosen) for k in keys)
    html=(HERE/'compare.html').read_text(encoding='utf8')
    for k,v in opts.items():html=html.replace('@@'+k+'@@',v)
    assert '@@' not in html and not re.search(r'<(script|canvas|video|img|svg|iframe)\b',html)
    assert html.count('<pre ')==160
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_bytes(html.encode())
    save(dest.with_suffix('.json'),dict(panel=h((QA/'panel.json').read_bytes()),models=fontlist,a=side_a,b=side_b,
        page=h(dest.read_bytes()),bytes=dest.stat().st_size))
    print(dest,dest.stat().st_size)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('keys',nargs='+')
    p.add_argument('--name',default='Matched-seeds')
    p.add_argument('--a',default='unified')
    p.add_argument('--b',default='varstrong10')
    a=p.parse_args()
    assert re.fullmatch('[A-Za-z0-9-]+',a.name)
    build(a.keys,OUT/(a.name+'.html'),a.a,a.b)
