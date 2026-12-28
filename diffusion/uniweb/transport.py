"""Compare offline font data, local web assets and the raw OpenType program."""
from validate import config,digest
from pathlib import Path
from fontTools.ttLib import TTFont
from urllib.parse import unquote
import base64,io,json,re,sys

def run(name):
    root,checks,meta,folders=config(name)
    reports={}
    for page,site,keys in [('Neuron-Unified.html','index.html',[192,96]),
                           ('Neuron-Unified-proof.html','proof.html',[192,96]),
                           ('Neuron-Unified-gallery.html','gallery.html',[192])]:
        reports[page]=row={}
        stand=(root/page).read_bytes()
        asset=(root/'site'/site).read_bytes()
        row['offline']=digest(stand)
        row['site']=digest(asset)
        row['programs']={}
        for src in [stand,asset]:
            assert b'actorIds' not in src and b'worldIds' not in src
            assert b'canvas' not in src and b'<img ' not in src
            assert src.count(b'<script')==int(site=='index.html')
            if site!='index.html':assert b"script-src 'none'" in src or b"script-src &apos;none&apos;" in src
        for width in keys:
            font=meta['models'][str(width)]
            tag=b'@font-face{font-family:Unified'+str(width).encode()+b';src:url("'
            def url(src):
                assert src.count(tag)==1
                return src.split(tag)[1].split(b'"')[0]
            local=url(stand);prefix=b'data:font/woff2;base64,'
            assert local.startswith(prefix)
            web=base64.b64decode(local[len(prefix):],validate=True)
            assert url(asset).decode()==font['web']
            assert web==(root/'site'/font['web']).read_bytes()
            assert digest(web)==font['woff2']
            with TTFont(io.BytesIO(web),lazy=True) as w, TTFont(folders[width]/'Latent.ttf',lazy=True) as t:
                exact={k:digest(w.reader[k]) for k in t.keys() if k not in ('GlyphOrder','head')}
                assert exact==font['tables']
                assert all(t.reader[k]==w.reader[k] for k in exact)
                a,b=t.reader['head'],w.reader['head']
                assert a[:8]+a[12:16]+a[17:]==b[:8]+b[12:16]+b[17:] and b[16]==a[16]|8
                row['programs'][width]={'raw':font['source'],'woff2':digest(web),'exact':len(exact),'GSUB':exact['GSUB']}
    assert len({v['GSUB'] for x in reports.values() for v in x['programs'].values()})==1
    (checks/'transport.json').write_text(json.dumps(reports,indent=2)+'\n',encoding='utf8')
    print('Six delivery pages, five embedded font instances, two WOFF2 files and one shared GSUB confirmed.')
if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else 'unified')
