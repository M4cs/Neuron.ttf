"""Native GSUB, GPOS and COLR evidence. No sampler-side image enters either font."""
import sys, os, json, hashlib, functools
from pathlib import Path
sys.dont_write_bytecode=True
os.environ.update(OMP_NUM_THREADS='1', MKL_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', CUDA_VISIBLE_DEVICES='-1')
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'latent'))
from ultra import Release
from infer import Sampler
from overgrammar import select
import numpy as np
import uharfbuzz as hb
from fontTools.ttLib import TTFont
def read(path):return json.loads(Path(path).read_bytes())
def write(path,x):path.write_bytes((json.dumps(x,indent=2,ensure_ascii=True)+'\n').encode())
def digest(x):return hashlib.sha256(x).hexdigest()
def sha(path):return digest(path.read_bytes())
from headers import header,actor_fields
import argparse
from cases import prompts
ap=argparse.ArgumentParser(description='Native Ultra vs candidate prompt routing and output comparison')
ap.add_argument('--model',default='varstudent',help='folder, or direct sibling of latent/detail')
ap.add_argument('--out',help='new direct child folder, default trial-MODEL')
ap.add_argument('--focus',action='store_true',help='wizard test only')
ap.add_argument('--reuse-ultra',help='reuse verified Ultra array and trace from a previous run')
args=ap.parse_args()
D=Path(args.model)
if not D.is_dir():D=HERE.parent/'latent/detail'/D
D=D.resolve()
out=(HERE/(args.out or ('trial-'+D.name+('-focus' if args.focus else '')))).resolve()
if out.parent!=HERE or out.name=='reference':ap.error('Use a new local folder')
if not (D/'Latent.ttf').is_file():ap.error('No Latent.ttf in '+str(D))
out.mkdir(exist_ok=True)
suite=read(HERE/'panel.json')
assert sha(HERE/'panel.json')=='28d2aee01b0a7c8a64d3f932706afb7a97b7a5e89b99a9c5c6c3d8cc4c4055c5'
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
assert o.w==96 and o.hgt==64
assert (m.font.W,m.font.H)==(192,128)
def select_ids(t,seed):
    buf=hb.Buffer()
    buf.add_str(t+'|'+m.alphabet[seed%32])
    buf.guess_segment_properties()
    hb.shape(s,buf)
    return header([v.codepoint for v in buf.glyph_infos],p,g)
def old(t,seed):
    line=t+' '+str(seed).zfill(4)
    buf,gids,tr,_=o.shape(line+'|'+o.noise,play=16)
    assert tr==o.projection(o.parse(line))
    o.verify_geometry(buf)
    assert active[gids[:,2]].all()
    rgb=op[gids[:,2]].reshape(64,96,3)
    sem=o.semantic(tr[-1])
    return dict(input=digest((line+'|'+o.noise).encode()),rgb=digest(rgb.tobytes()),raw=o.semantic(tr[0]),route=sem),rgb
def new(t,seed):
    native=select_ids(t,seed)
    try:i,j=m.parse(t)
    except ValueError:
        assert native is None,(t,seed,native)
        return dict(route=None),None
    assert native is not None,(t,seed)
    direct,stamp,hue=native
    assert select(g,i,j,seed%32)==direct[:2],(t,direct)
    w=g['settings'][j%len(g['settings'])]
    attachment=m.parse.flex.attachment(t) if 'stencil' in g else None
    pool=m.parse.flex.pool(t)
    seq=m.text(t,seed)
    pixels=m.font.shape(seq,m.steps)
    assert np.array_equal(pixels,list(m.sample(seq))[-1][1])
    rgb=npal[pixels]
    route=dict(**actor_fields(g,i,attachment,stamp),
        tone=g['subjects'][i].get('color'),dye=g['loose']['colors'][direct[2]] if direct[2] is not None else None,
        place=w['setting'],light=w['light'],view=w['view'],explicit=pool[4]>=0,rows=direct)
    if hue is not None:route['secondaryTone']=g['loose']['colors'][hue]
    handled=str(direct[0]) in g.get('stencil',{}).get('handling',{}).get('masks',{})
    if handled:
        assert attachment and route['secondary'] is not None
        scope=m.parse.flex.scope([v for _,v in m.parse.flex.tokens(t) if v is not None])
        assert (hue if hue is not None else -1)==scope[1],(scope,hue,t)
        route['bindingMask']=True
    return dict(input=digest(seq.encode()),rgb=digest(rgb.tobytes()),paletteIndex=digest(pixels.tobytes()),
        pool=pool,tokens=m.parse.flex.tokens(t),route=route),rgb

def cacheUltra():
    if not args.reuse_ultra:return {}
    path=(HERE/args.reuse_ultra).resolve()
    assert path.parent==HERE and path!=out
    m=read(path/'checks.json')
    assert m['panel']==sha(HERE/'panel.json') and m['records']==sha(path/'records.jsonl')
    assert all(sha(o.source/k)==v for k,v in m['files']['ultra'].items())
    assert m['harfbuzz']==hb.version_string() and m['uharfbuzz']==hb.__version__
    assert m['ultraParity']==m['renderRows']
    rows=[json.loads(x) for x in (path/'records.jsonl').read_bytes().splitlines()]
    with np.load(path/'pixels.npz') as f:low=f['ultra']
    data={}
    for r,img in zip(rows,low,strict=True):
        t,seed=r['text'],r['seed']
        assert digest(img.tobytes())==r['ultra']['rgb']
        assert digest((t+' '+str(seed).zfill(4)+'|'+o.noise).encode())==r['ultra']['input']
        data[t,seed]=(r['ultra'],img)
    return data
def generate():
    reuse=cacheUltra()
    cases=prompts(args.focus);by=[];low=[];high=[]
    print(len(cases),'unique texts',suite['seeds'],'seeds',flush=True)
    for j,t in enumerate(cases):
        for seed in suite['seeds']:
            a,u=reuse[t,seed] if reuse else old(t,seed)
            b,v=new(t,seed)
            assert a['route']['seed']==seed
            by.append(dict(id=len(by),text=t,seed=seed,ultra=a,candidate=b))
            low.append(u)
            high.append(v if v is not None else np.zeros((128,192,3),'u1'))
        if j==len(suite['focus'])-1:
            for k in range(len(suite['seeds'])):
                print('wizard',suite['seeds'][k],'changed RGBs vs apple, omission, no verb, solo',[(int(np.any(r[k]!=r[k+h*3],axis=2).sum())) for r in [low,high] for h in [1,3,4,6]],flush=True)
        if (j+1)%40==0:print('completed',j+1,flush=True)
    hashes={}
    for name,folder,files in [('ultra',o.source,'Neuron.ttf Parser.ttf noise.txt Neuron.json Parser.json vocab.json'),('candidate',D,'Latent.ttf Selector.ttf Selector.json Latent.json prior.json decoder.u8')]:
        hashes[name]={key:sha(folder/key) for key in files.split()}
    if reuse:write(out/'reuse.json',dict(records=sha(HERE/args.reuse_ultra/'records.jsonl'),candidate=read(HERE/args.reuse_ultra/'checks.json')['candidate']))
    (out/'records.jsonl').write_bytes(''.join(json.dumps(z,separators=(',',':'),sort_keys=True)+'\n' for z in by).encode())
    np.savez_compressed(out/'pixels.npz',ultra=np.stack(low),candidate=np.stack(high))
    write(out/'checks.json',dict(candidate=D.name,focus=args.focus,harfbuzz=hb.version_string(),uharfbuzz=hb.__version__,panel=sha(HERE/'panel.json'),files=hashes,
        renderRows=len(by),texts=len(cases),seeds=suite['seeds'],ultraParity=len(by),candidateParity=sum(bool(b['candidate']['route']) for b in by),play=[16,m.steps],records=sha(out/'records.jsonl')))
if __name__=='__main__':generate()
