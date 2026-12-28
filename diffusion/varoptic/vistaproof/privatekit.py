"""Build local-only Vista or Solis and a minimal offline archive from verified outputs."""
from vista import PH,root,Iris,checked,get,save,CREDITS,HERE,sha256,digest,Image,np
from packageproof import check
from pathlib import Path,PurePosixPath
from html import escape
from html.parser import HTMLParser
from urllib.parse import urljoin,urlsplit,unquote
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import base64,os,re,tempfile,io,shutil,argparse
if not __debug__:raise RuntimeError('Verification needs assertions enabled.')
KEY=os.environ.get('NEURON_KIT','vista')
assert KEY in ('vista','solis','harbor')
SOLIS=KEY=='solis'
HARBOR=KEY=='harbor'
TITLE=KEY.capitalize()
D=root(KEY)
P=D/'plain'
CHECKS=P/'checks/local-kit'
TIERS=PH.parent/'layers'/KEY/'tiers'
HOME=Path.home()/'glyphs/outputs/Neuron-Photography'
STEM='Neuron-'+TITLE+'-local'
ZIP=PH/'downloads'/(STEM+'.zip')
INDEX=None if HARBOR else PH/('solis.html' if SOLIS else 'index.html')
CHANGE=PH/'comparisons/solis-vista/changes0.png'
RECEIPT=CHECKS/'kit.json'
SHEETS=['gallery',*['seeds'+str(i) for i in range(11 if SOLIS else 7)]]
CHOSEN=[0,13,1,3,0,3,1,2,14,2,4,8] if SOLIS else [0,13,1,3,0,4,1,2]
MARK='<!-- Neuron private local index v1 -->'
def sources():
    d,m,lines,images=checked(KEY)
    info=check(P,m,lines)
    assert info==get(P/'checks/page.json') and info['labels']==19 and m['fontFile']==TITLE+'.ttf'
    if SOLIS:
        assert info['ttf']=='8981b70dd18f4b0768fe812a31fbbb789e87859a443dc68f60aa8f35c6629478'
        assert info['credits']['COMMONS-CREDITS.txt']=='005fbc9b94b59091de91c6395062d0d69cb87540d6aa3b13a0a909ef5ad58baa'
        original=set((root('vista')/'COMMONS-CREDITS.txt').read_text(encoding='utf-8').splitlines()[9:])
        retained=set((P/'COMMONS-CREDITS.txt').read_text(encoding='utf-8').splitlines()[9:])
        assert len(retained)==6463 and len(original)==4949 and retained>original
        for path in (P,TIERS):
            html=(path/'index.html').read_text(encoding='utf-8')
            assert 'both training rounds' in html and 'CC0 via PD12M' in html and '14 subject families' in html
    summary=get(P/'checks/full/summary.json')
    assert summary['page']==info['html'] and summary['ttf']==info['ttf'] and summary['browserFrames']==1292
    assert summary['mismatchedPixels']==0 and summary['chromeFirefoxIdentical'] and summary['scripts']==0
    qa=get(P/'checks/interactive-firefox/report.json')
    demo=get(D/'demo.json')
    assert qa['offline'] and qa['completed'] and not qa['httpResources']
    assert qa['pageSHA256']==demo['page']==digest(D/'demo.html')
    assert qa['ttfSHA256']==demo['spec']['ttfSHA256']==info['ttf']
    html=(D/'demo.html').read_bytes()
    for name in ('Latent.ttf',*CREDITS):
        encoded=base64.b64encode((D/name).read_bytes())
        assert html.count(b';base64,'+encoded)==1,name
    assert not re.search(rb'file:///|[CDE]:[/\\]',html,re.I)
    assert not re.search(rb'file:///|[CDE]:[/\\]',(P/'index.html').read_bytes(),re.I)
    links=re.findall(rb'(?:href|src)="([^"]*)"',html)
    assert all(l.startswith((b'data:',b'https://creativecommons.org/licenses/by/2.0/')) or
               l==b'plain/index.html' for l in links),[l[:80] for l in links if not l.startswith(b'data:')]
    assert b'plain/index.html' in links
    portable=['index.html',m['fontFile'],'inputs.txt',*CREDITS,*['inputs/'+c['id']+'.txt' for c in m['cases']]]
    readme='kit-readme-'+KEY+'.txt' if KEY!='vista' else 'kit-readme.txt'
    items={'demo.html':D/'demo.html',**{'plain/'+n:P/n for n in portable},'README.txt':HERE/readme}
    assert len(items)==27 and len(list(n for n in items if n.endswith('.ttf')))==1
    return items,m,lines,images

def memberhashes(items):
    return {name:digest(path) for name,path in sorted(items.items())}
def manifest(hashes):
    return ''.join(f'{h}  {name}\n' for name,h in hashes.items()).encode('ascii')
def verify_zip(path,hashes,extract=None):
    expected={**hashes,'SHA256SUMS.txt':sha256(manifest(hashes)).hexdigest()}
    with ZipFile(path) as z:
        assert sorted(z.namelist())==sorted(STEM+'/'+n for n in expected)
        for data in z.infolist():
            rel=PurePosixPath(data.filename).relative_to(STEM)
            assert not rel.is_absolute() and '..' not in rel.parts and '\\' not in data.filename
            assert data.external_attr>>16==0o100644 and data.compress_type==ZIP_DEFLATED
            target=extract.joinpath(*rel.parts) if extract else None
            if target:
                assert target.resolve().is_relative_to(extract.resolve())
                target.parent.mkdir(parents=True,exist_ok=True)
            h=sha256()
            with z.open(data) as stream:
                if target:
                    with target.open('xb') as out:shutil.copyfileobj(stream,out,1024**2)
                    result=digest(target)
                else:
                    while chunk:=stream.read(1024**2):h.update(chunk)
                    result=h.hexdigest()
            assert result==expected[rel.as_posix()],data.filename
        assert z.read(STEM+'/SHA256SUMS.txt')==manifest(hashes)
    return dict(sha256=digest(path),bytes=path.stat().st_size,entries=len(expected),checksums=len(hashes))
def archive(items):
    hashes=memberhashes(items)
    assert ZIP.parent.resolve().parent==PH.resolve() and not ZIP.is_symlink()
    ZIP.parent.mkdir(exist_ok=True)
    if ZIP.exists():return verify_zip(ZIP,hashes)
    with tempfile.TemporaryDirectory(prefix='kit-',dir=ZIP.parent) as t:
        path=Path(t)/ZIP.name
        with ZipFile(path,'x') as z:
            for name in [*hashes,'SHA256SUMS.txt']:
                entry=ZipInfo(STEM+'/'+name,(2026,12,28,0,0,0))
                entry.create_system=3;entry.external_attr=0o100644<<16;entry.compress_type=ZIP_DEFLATED
                with z.open(entry,'w') as out:
                    if name in items:
                        with items[name].open('rb') as src:shutil.copyfileobj(src,out,1024**2)
                    else:out.write(manifest(hashes))
        result=verify_zip(path,hashes)
        if ZIP.exists():raise FileExistsError(ZIP)
        path.rename(ZIP)
        return result
def png(frame):
    s=io.BytesIO()
    Image.fromarray(frame).save(s,format='PNG',optimize=True)
    return 'data:image/png;base64,'+base64.b64encode(s.getvalue()).decode('ascii')
def pictures(images):
    model=Iris('lumen/'+KEY,False)
    font=digest(D/'Latent.ttf')
    thumbs={};summary={}
    for name,pick in zip(SHEETS,CHOSEN,strict=True):
        source=get(D/(name+'.json'));rows=source['records'];path=D/(name+'.png')
        assert source['native'] and source['digest']==font
        if name=='gallery':
            assert [[r['prompt'],r['seed']] for r in rows]==get(D/'demo.json')['spec']['examples']
            assert len(rows)==15
        else:
            assert len(set(r['prompt'] for r in rows))==1 and [r['seed'] for r in rows]==list(range(16))
        board=np.asarray(Image.open(path).convert('RGB'))
        h,w=board.shape[:2]
        [(z,c)]=[(z,c) for z in range(1,5) for c in range(1,10)
                 if w==(192*z+14)*c+14 and h==91+((len(rows)+c-1)//c)*(128*z+46)]
        for i,r in enumerate(rows):
            line=model.text(r['prompt'],r['seed'])
            actual=model.font.shape(line,16)
            assert sha256(actual).hexdigest()==r['pixels'] and sha256(line.encode()).hexdigest()==r['tape']
            assert np.array_equal(actual,list(model.sample(line))[-1][1])
            rgb=model.palette[actual]
            x=(192*z+14)*(i%c)+14;y=(128*z+46)*(i//c)+78
            assert np.array_equal(board[y:y+128*z,x:x+192*z],rgb.repeat(z,0).repeat(z,1)),(name,i)
            if i==pick:
                if name=='gallery':assert np.array_equal(images[0,-1],rgb)
                thumbs[name]=(png(rgb),r['prompt'],r['seed'])
        summary[name]=dict(png=digest(path),rows=len(rows),manifest=digest(D/(name+'.json')),
                           preview=pick,prompt=rows[pick]['prompt'])
        print(name,len(rows),'matched',flush=True)
    return thumbs,summary
def verify_tiers():
    info=get(TIERS/'checks/package.json')
    summary=get(TIERS/'checks/full/summary.json')
    assert summary['mismatchedPixels']==0 and summary['browserFrames']==1224 and summary['package']==info
    assert digest(TIERS/'index.html')==info['page']
    for width,h in info['fonts'].items():assert digest(TIERS/(TITLE+'-'+width+'.ttf'))==h
    for name,h in info['credits'].items():assert digest(TIERS/name)==h
    assert digest(TIERS/(TITLE+'-192.ttf'))==digest(P/(TITLE+'.ttf'))
    return info
def verify_comparison():
    if not SOLIS:return None
    metadata=get(CHANGE.parent/'result.json')
    board=np.asarray(Image.open(CHANGE).convert('RGB'))
    assert board.shape==(711,1696,3)
    for i,key in enumerate(('vista','solis')):
        assert metadata['fonts'][key]==digest(root(key)/'Latent.ttf')
        model=Iris('lumen/'+key,False)
        for j,phrase in enumerate(('a cat','a dog')):
            for s in range(8):
                line=model.text(phrase,s)
                actual=model.font.shape(line,16)
                assert np.array_equal(actual,list(model.sample(line))[-1][1])
                x=112+197*s;y=88+134*i+296*j
                assert np.array_equal(board[y:y+128,x:x+192],model.palette[actual]),(key,phrase,s)
    print('32 comparison frames matched',flush=True)
    return digest(CHANGE)
def targets(newer):
    links={'editor':D/'demo.html','download':ZIP,'hero':D/'gallery.png','plain':P/'index.html',
           'tiers':TIERS/'index.html','gallery':D/'gallery.png','twilight':PH/'lumen/twilight/demo.html',
           'lens':PH/'lens/demo.html','font':P/(TITLE+'.ttf'),'inputs':P/'inputs.txt',
           **{s:D/(s+'.png') for s in SHEETS[1:]},**{'credit'+str(i):P/n for i,n in enumerate(CREDITS)}}
    if SOLIS:
        links.update(changes=CHANGE,previous=PH/'index.html')
        assert digest(links['previous'])==get(root('vista')/'plain/checks/local-kit/verified.json')['index']
        with Image.open(CHANGE) as picture:picture.verify()
    if newer:
        assert newer not in ('twilight','vista',KEY)
        links['newer']=root(newer)/'demo.html'
    for k,p in links.items():
        assert p.is_file(),p
        if p.name=='demo.html':assert get(p.with_suffix('.json'))['page']==digest(p),p
    return links
def page(thumbs,kit,newer):
    links=targets(newer)
    hrefs={k:escape(p.as_uri() if k=='tiers' else p.relative_to(PH).as_posix()) for k,p in links.items()}
    data=(HERE/'home.html').read_text(encoding='utf-8-sig')
    extra='' if not newer else '<a id="newer" href="'+hrefs['newer']+'">'+escape(newer.capitalize())+' ↗</a>'
    tiles=[]
    order=['seeds'+str(n) for n in [7,4,8,9,10,0,1,2,3,5,6]] if SOLIS else SHEETS[1:]
    for s in order:
        pix,phrase,seed=thumbs[s];noun=re.sub('^an? ','',phrase).capitalize()
        tiles.append(f'<a id="{s}" href="{hrefs[s]}" title="{escape(phrase)} · Preview seed {seed}">'
                     f'<img width="192" height="128" src="{pix}" alt=""><span>{escape(noun)} <b>↗</b></span></a>')
    pix,phrase,seed=thumbs['gallery']
    if SOLIS:
        styles=(HERE/'solis.css').read_text(encoding='utf-8-sig')
        data=data.replace('Vista',TITLE).replace('id="vista"','id="solis"').replace('aria-labelledby="vista"','aria-labelledby="solis"')
        data=data.replace('</style>',styles+'\n</style>').replace(
            '<div class="strip">@@TILES@@</div>',
            '<div class="strip new">'+''.join(tiles[:5])+'</div>'
            '<a id="changes" href="@@changes@@"><strong>Vista → Solis</strong>'
            '<span>Compare cat and dog portraits across eight identical seeds</span><b>↗</b></a>'
            '<div class="strip familiar">'+''.join(tiles[5:])+'</div>')
        extra='<a id="previous" href="@@previous@@">Vista ↗</a>'+extra
        data=data.replace('@@MORE@@',extra)
    vals=dict(**hrefs,PREVIEW=pix,SEED=f'{seed:02}',PHRASE=escape(phrase),SIZE=f"{kit['bytes']/1e6:.1f}",
              MORE=extra,TILES='\n'.join(tiles))
    for k,v in vals.items():data=data.replace('@@'+k+'@@',v)
    assert '@@' not in data and MARK in data
    return data.encode('utf-8')
class Links(HTMLParser):
    def __init__(self):super().__init__();self.hrefs={};self.images=[]
    def handle_starttag(self,tag,attrs):
        opts=dict(attrs)
        assert tag not in ('script','iframe','object','embed','link','base')
        if tag=='a':
            assert opts['id'] not in self.hrefs
            self.hrefs[opts['id']]=opts['href']
        elif tag=='img':
            assert opts['src'].startswith('data:image/png;base64,')
            self.images.append(opts['src'])
def navigation(data,newer):
    a=Links();a.feed(data.decode('utf-8'));a.close()
    expect=targets(newer)
    assert a.hrefs.keys()==expect.keys() and len(a.images)==len(SHEETS)
    assert HOME.resolve()==PH.resolve()
    for base in [PH,HOME]:
        for k,href in a.hrefs.items():
            uri=urlsplit(urljoin((base/INDEX.name).as_uri(),href))
            assert uri.scheme=='file' and not uri.netloc and not uri.query and not uri.fragment
            path=Path(unquote(uri.path).lstrip('/'))
            assert path.is_file() and path.resolve()==expect[k].resolve(),(path,expect[k])
            assert href.startswith('file:///')==(k=='tiers')
    return a.hrefs
def main():
    if HARBOR:raise SystemExit('Use harbor.py for the standalone archive. No navigation page is built.')
    ap=argparse.ArgumentParser()
    ap.add_argument('--newer',help='Optional additional verified candidate under camera/lumen/<key>')
    ap.add_argument('--refresh-owned',action='store_true',help='Only refresh the matching, unmodified generated index')
    args=ap.parse_args()
    if INDEX.is_symlink():raise FileExistsError(INDEX)
    prior=None
    if INDEX.exists():
        if (not args.refresh_owned or not RECEIPT.is_file() or MARK.encode() not in INDEX.read_bytes()
            or get(RECEIPT)['index']!=digest(INDEX)):raise FileExistsError(INDEX)
        prior=digest(INDEX)
    items,m,lines,images=sources()
    print('Verified original demo, embedded files and 19-case proof',flush=True)
    tiers=verify_tiers()
    thumbs,sheets=pictures(images)
    comparison=verify_comparison()
    kit=archive(items)
    html=page(thumbs,kit,args.newer)
    links=navigation(html,args.newer)
    if prior:
        assert digest(INDEX)==prior
        if sha256(html).hexdigest()!=prior:
            with tempfile.NamedTemporaryFile(prefix='.local-home-',dir=PH,delete=False) as tmp:
                tmp.write(html)
            assert digest(INDEX)==prior
            Path(tmp.name).replace(INDEX)
    else:
        with INDEX.open('xb') as out:out.write(html)
    assert INDEX.read_bytes()==html and (HOME/INDEX.name).read_bytes()==html
    save(RECEIPT,dict(index=digest(INDEX),bytes=len(html),zip=kit,newer=args.newer,
                       links=links,sheets=sheets,tiers=tiers,members=memberhashes(items),
                       comparison=comparison))
    print(kit,len(html),'bytes navigation',len(links),'links')
if __name__=='__main__':main()
