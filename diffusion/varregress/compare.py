"""Native GSUB, GPOS and COLR evidence. No sampler-side image enters either font."""
import sys, os, json, hashlib, itertools, csv, functools, subprocess
from pathlib import Path
sys.dont_write_bytecode=True
os.environ.update(OMP_NUM_THREADS='1', MKL_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', CUDA_VISIBLE_DEVICES='-1')
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/k) for k in ('legacycoverage','latent')]
from actual import Release
from infer import Sampler
from overgrammar import select
import numpy as np
import uharfbuzz as hb
from fontTools.ttLib import TTFont
def read(path):return json.loads(Path(path).read_bytes())
def write(path,x):path.write_bytes((json.dumps(x,indent=2,ensure_ascii=True)+'\n').encode())
def digest(x):return hashlib.sha256(x).hexdigest()
def sha(path):return digest(path.read_bytes())
from headers import header,actor_fields,vehicle
import argparse,base64
ap=argparse.ArgumentParser(description='Native Ultra vs candidate prompt routing and output comparison')
ap.add_argument('--model',default='vartone',help='folder, or direct sibling of latent/detail')
ap.add_argument('--out',help='output directory, relative to varregress (default out for vartone, trial-MODEL otherwise)')
ap.add_argument('--proof',action='store_true',help='also emit the labelled proof sheets with Node 22')
ap.add_argument('--focus',action='store_true',help='pelican controls, six seeds and all nine deletions only')
args=ap.parse_args()
D=Path(args.model)
if not D.is_dir():D=HERE.parent/'latent/detail'/D
D=D.resolve()
default=(HERE.parent/'latent/detail/vartone').resolve()
out=(HERE/(args.out or ('out' if D==default and not args.focus else 'trial-'+D.name+('-focus' if args.focus else '')))).resolve()
if out.parent!=HERE or (out.name=='out' and (D!=default or args.focus)):
    ap.error('Choose a new immediate child folder to keep the baseline out/ intact')
if not (D/'Latent.ttf').is_file():ap.error('No Latent.ttf in '+str(D))
out.mkdir(exist_ok=True)
suite=read(HERE/'suite.json')
o=Release('hd',True)
m=Sampler(D,D,trace=False)
g=m.prior['composition']
s=hb.Font(hb.Face((D/'Selector.ttf').read_bytes()))
p=read(D/'Selector.json')
op=np.zeros((65536,3),np.uint8)
active=np.zeros(65536,bool)
with TTFont(o.source/'Neuron.ttf',lazy=True) as font:
    for name,idx in o.meta['colors'].items():
        layer,=font['COLR'].ColorLayers[font.getGlyphName(idx)]
        c=font['CPAL'].palettes[0][layer.colorID]
        op[idx]=c.red,c.green,c.blue
        active[idx]=True
        assert c.alpha==255 and op[idx].tobytes()==bytes.fromhex(name[1:])
npal=np.uint8(m.meta['palette'][:16])
assert m.steps==8 and o.w==96 and o.hgt==64
assert (m.font.W,m.font.H)==(192,128)
def select_ids(t,seed):
    buf=hb.Buffer()
    buf.add_str(t+'|'+m.alphabet[seed%32])
    buf.guess_segment_properties()
    hb.shape(s,buf)
    return header([v.codepoint for v in buf.glyph_infos],p,g)
@functools.lru_cache(None)
def old(t,seed):
    line=t+' '+str(seed).zfill(4)
    buf,gids,tr,_=o.shape(line+'|'+o.noise,play=16)
    assert tr==o.projection(o.parse(line))
    o.verify_geometry(buf)
    assert active[gids[:,2]].all()
    rgb=op[gids[:,2]].reshape(64,96,3)
    sem=o.semantic(tr[-1])
    return dict(input=digest((line+'|'+o.noise).encode()),rgb=digest(rgb.tobytes()),raw=o.semantic(tr[0]),route=sem),rgb
@functools.lru_cache(None)
def new(t,seed):
    native=select_ids(t,seed)
    try:i,j=m.parse(t)
    except ValueError:
        assert native is None,(t,seed,native)
        return dict(route=None),None
    assert native is not None,(t,seed)
    direct,stamp=native
    assert select(g,i,j,seed%32)==direct[:2],(t,direct)
    w=g['settings'][j%len(g['settings'])]
    attachment=m.parse.flex.attachment(t) if 'stencil' in g else None
    pool=m.parse.flex.pool(t)
    seq=m.text(t,seed)
    pixels=m.font.shape(seq,m.steps)
    assert np.array_equal(pixels,list(m.sample(seq))[-1][1])
    rgb=npal[pixels]
    route=dict(**actor_fields(g,i,attachment,stamp),
        place=w['setting'],light=w['light'],view=w['view'],explicit=pool[4]>=0,rows=direct)
    return dict(input=digest(seq.encode()),rgb=digest(rgb.tobytes()),paletteIndex=digest(pixels.tobytes()),
        pool=pool,tokens=m.parse.flex.tokens(t),route=route),rgb
DEFAULT=(107,0)
def pair(t,seeds=DEFAULT):
    return old(t,seeds[0]),new(t,seeds[1])
def records(t,seeds=DEFAULT):
    (a,_),(b,_)=pair(t,seeds)
    return dict(text=t,seeds=seeds,ultra=a,vartone=b)
def delta(a,b):
    return int(np.any(a!=b,axis=2).sum()) if a is not None and b is not None else None
def changed(a,b):
    return [k for k,v in a.items() if k not in ('rows','foreground','layout','explicit') and v!=b.get(k)] if a and b else ['invalid']
def ablate(t):
    base=pair(t)
    words=t.split()
    rows=[]
    for j,v in enumerate(words):
        q=' '.join(words[:j]+words[j+1:])
        r=dict(pos=j,token=v,text=q)
        for name,(a,pix),(b,pix2) in zip(('ultra','vartone'),base,pair(q)):
            r[name]=dict(pixels=delta(pix,pix2),changed=changed(a['route'],b['route']),route=b['route'],rgb=b.get('rgb'))
        rows.append(r)
    return rows
def tab(path,rows):
    with path.open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
def matrix():
    c=suite['matrix']
    rows=[]
    for who,(routine,verb,prop),(where,place) in itertools.product(c['actors'],c['verbs'],c['places']):
        prompt=('an ' if who[0] in 'aeiou' else 'a ')+who+' '+routine+' '+where
        (a,_),(b,_)=pair(prompt)
        oa=a['route']
        nb=b['route']
        subj=a['raw']['objects'][0]==who and (oa['objects'][0] or '').removesuffix('-face')==who
        bound=oa['objects'][1]=={'bicycle':'action-bicycle','motorcycle':'open-motorcycle','car':'convertible'}[prop]
        pose=oa['mode']==('sitting' if prop=='bicycle' else 'driving')
        setting=oa['scene']==place.replace(' ','')
        subj2,pose2,bound2,setting2=vehicle(nb,who,verb,prop,place)
        rows.append(dict(text=prompt,actor=who,prop=prop,place=place,
            ultra_actor=int(subj),ultra_pose=int(pose),ultra_prop=int(bound),ultra_place=int(setting),ultra_all=int(subj and pose and bound and setting),
            vartone_actor=int(subj2),vartone_pose=int(pose2),vartone_prop=int(bound2),vartone_place=int(setting2),vartone_all=int(subj2 and pose2 and bound2 and setting2),
            ultra_subject=oa['objects'][0],ultra_object=oa['objects'][1],ultra_mode=oa['mode'],ultra_scene=oa['scene'],vartone_foreground=nb['foreground'],vartone_scene=nb['place'],
            ultra_rgb=a['rgb'],vartone_rgb=b['rgb']))
    tab(out/'matrix.csv',rows)
    def counts(z):
        return {'n':len(z),**{k:sum(r[k] for r in z) for k in rows[0] if k.endswith(('_actor','_place','_pose','_prop','_all'))}}
    result=dict(all=counts(rows))
    for k in ('prop','place'):
        for v in sorted(set(r[k] for r in rows)):result[v]=counts([r for r in rows if r[k]==v])
    write(out/'matrix.json',result)
    print('Matrix',result['all'],flush=True)
def emit(cases):
    first=cases[0]
    omit={r['token']:r for r in first['omit']}
    chosen=[first,omit['riding'],omit['rainbow'],records('a pelican')]
    def frame(r):
        frames=[]
        for name,(a,pix) in zip(('ultra','vartone'),pair(r['text'])):
            assert a['rgb']==r[name]['rgb']
            frames.append(base64.b64encode(pix.tobytes()).decode())
        return dict(text=r['text'],frames=frames)
    data=dict(label=D.name,focus=[frame(r) for r in chosen],pairs=[] if args.focus else [frame(r) for r in cases])
    subprocess.run(['node',str(HERE/'proof.mjs')],input=json.dumps(data).encode(),check=True,cwd=out)
def main():
    base=suite['analogs'][0][0]
    status=[]
    for text in [base]+suite['controls']:
        status.append(records(text))
    write(out/'controls.json',status)
    cases=[]
    for x in suite['seeds']:
        (a,p1),(b,p2)=pair(base,(x,x))
        (c,q1),(d,q2)=pair('a pelican',(x,x))
        cases.append(dict(seed=x,full=records(base,(x,x)),alone=records('a pelican',(x,x)),
                          ultraDifference=delta(p1,q1),vartoneDifference=delta(p2,q2)))
    write(out/'seeds.json',cases)
    print('Seeds',[(r['seed'],r['ultraDifference'],r['vartoneDifference']) for r in cases],flush=True)
    words=[]
    details=[]
    for item in (suite['analogs'][:1] if args.focus else suite['analogs']):
        t=item[0]
        result=records(t)
        result['omit']=ablate(t)
        for q in result['omit']:
            words.append(dict(text=t,word_index=q['pos'],deleted=q['token'],ultra_pixels=q['ultra']['pixels'],vartone_pixels=q['vartone']['pixels'],
                ultra_fields=' '.join(q['ultra']['changed']),vartone_fields=' '.join(q['vartone']['changed'])))
        print(t,result['ultra']['route']['objects'][:2],result['ultra']['route']['mode'],result['ultra']['route']['scene'],result['vartone']['route']['foreground'],result['vartone']['route']['place'],flush=True)
        details.append(result)
    (out/'ablations.jsonl').write_bytes(''.join(json.dumps(r,separators=(',',':'))+'\n' for r in details).encode())
    tab(out/'ablations.csv',words)
    if not args.focus:matrix()
    if args.proof:emit(details)
    hashes={}
    for z,folder,files in [('ultra',o.source,'Neuron.ttf Parser.ttf noise.txt Neuron.json Parser.json vocab.json'),
                           ('vartone',D,'Latent.ttf Selector.ttf Selector.json Latent.json prior.json')]:
        hashes[z]={name:sha(folder/name) for name in files.split()}
    write(out/'checks.json',dict(candidate=D.name,focus=args.focus,hb=hb.version_string(),uharfbuzz=hb.__version__,suite=sha(HERE/'suite.json'),files=hashes,
          fullUltra=old.cache_info().misses,fullVartone=new.cache_info().misses,play=[16,8],default=DEFAULT))
if __name__=='__main__':main()
