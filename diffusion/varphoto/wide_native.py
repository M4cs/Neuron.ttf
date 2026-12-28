"""Fit a wider Harbor student on teacher neighborhoods without altering Harbor.

This is an offline compiler. The TTF accepts words followed by ordinary seeded
noise. No teacher, lookup service, image file or JS inference runs at display.
See WIDE-NATIVE.md for the private bank layout and release boundaries.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
from threadpoolctl import threadpool_limits

from numerical import Iris, meaning
import wide_terms as terms

HERE = Path(__file__).resolve().parent
ROOT = Path(os.environ.get('NEURON_STORE', 'E:/Glyphs/Neuron-Research')).resolve()
LUMEN = ROOT / 'camera/lumen'
SRC = LUMEN / 'harbor'
LAB = ROOT / 'broad/native-test'
PARENT = '674a652ccf9e766bdfe66b0328d7ed2bf2133d007e337fc07d35c92da6fb78b6'
COMPONENTS = ['direction.u16', 'world.u16', 'decoder.u16', 'sampler.json',
              'transition.u16', 'independent.u16', 'TF-FLOWERS-CREDITS.txt',
              'COMMONS-CREDITS.txt', 'LICENSE-Metadata.txt']
NOTICES = COMPONENTS[-3:]


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def read(path):
    return json.loads(path.read_bytes())


def write(path, obj):
    with path.open('x', encoding='utf8', newline='\n') as stream:
        json.dump(obj, stream, indent=1, ensure_ascii=False, allow_nan=False)
        stream.write('\n')


def sha(value):
    if isinstance(value, Path):
        with value.open('rb') as stream:
            return hashlib.file_digest(stream, 'sha256').hexdigest()
    return hashlib.sha256(value).hexdigest()


def labels():
    return read(SRC/'controls.json')['classes']


def article(name):
    return ('an ' if name[:1] in 'aeiou' else 'a ') + name


def probe_bank(n, slots):
    """Re-use old teacher neighborhoods as stress inputs. No new classes here."""
    keys = [k for k in terms.NOUNS if k not in labels()]
    keys += ['trial' + chr(97+i//26) + chr(97+i%26) for i in range(90)]
    rows = [dict(name=k, slots=slots) for k in keys[:n]]
    check(len(rows) == n, 'Fixture count too large')
    bank = [np.load(LUMEN/'ambient56'/f'latent{i:03}.npy', mmap_mode='r')
            for i in range(min(max(slots*2, 1), 32))]
    def batch(i, j):
        k = i % 19
        a, b = [bank[(j*2+r) % len(bank)][k, :8] for r in (0, 1)]
        return np.stack([a, b])
    return rows, batch, dict(kind='fixture only', source='ambient56',
                              note='Names index the stress inputs only. No new visual concepts.')


def full_notice(name, data):
    # Full teacher notices already include the parent records. Preserve
    # their actual bytes and reject a replacement that drops those credits.
    check(name in NOTICES and b'\0' not in data,'Invalid notice '+name)
    inherited = (SRC/name).read_text(encoding='utf-8-sig').strip()
    full = data.decode('utf-8-sig').replace('\r\n','\n')
    check(inherited in full, 'Expected complete prior credits in '+name)
    return sha(data)


def bank(path, cap=None):
    meta = read(path/'classes.json')
    if isinstance(meta, dict):
        meta = meta['classes']
    samples = np.load(path/'samples.npy', mmap_mode='r', allow_pickle=False)
    check(samples.dtype == np.uint8 and samples.ndim == 7
          and samples.shape[2:4] == (2, 8)
          and samples.shape[4:] in [(64,96,3), (128,192,3)]
          and samples.shape[0] == len(meta), 'Expected uint8 [classes,slots,2,8,H,W,3]')
    rows = []
    for item in meta:
        row = {'name':item} if isinstance(item,str) else dict(item)
        n = row.get('slots', samples.shape[1])
        check(isinstance(n,int) and 1 <= n <= samples.shape[1], 'Invalid slot count')
        row['slots'] = min(n, cap or n)
        name = row['name'].strip().lower()
        check(re.fullmatch('[a-z]+(?: [a-z]+)*', name), 'Unsupported label '+name)
        row['name'] = name
        rows.append(row)
    provenance = dict(kind='fixture only' if (path/'STRESS-ONLY.txt').is_file() else 'teacher responses',
                      samples=sha(path/'samples.npy'),
                      labels=sha(path/'classes.json'), shape=list(samples.shape),
                      notices={k:full_notice(k,(path/k).read_bytes()) for k in NOTICES
                               if (path/k).is_file()})
    def get(i,j):
        n=rows[i]['counts'][j] if 'counts' in rows[i] else 8
        check(n in (4,8) and not np.any(samples[i,j,:,n:]), 'Invalid group count or padding')
        return np.ascontiguousarray(samples[i,j,:,:n])
    return rows,get,provenance


def finite(weights):
    """Inverse CDF for 32 equiprobable tape symbols."""
    w = np.asarray(weights, dtype=np.float64)
    check(np.all(w >= 0) and np.all(w.sum(-1) > 0), 'Invalid mass')
    cdf = (w / w.sum(-1,keepdims=True)).cumsum(-1)
    return (cdf[...,None] < ((np.arange(32)+.5)/32)).sum(-2)


def upscaler(threads):
    """Use the existing offline detailer on CPU for 96 by 64 teacher samples."""
    import torch
    from detailer import Enhance
    torch.set_num_threads(threads)
    store = ROOT / 'camera/magnify'
    weights = store / 'up.pt'
    check(sha(weights) == read(store/'receipt.json')['weights'], 'Detailer checksum')
    net = Enhance().to('cpu', memory_format=torch.channels_last)
    net.load_state_dict(torch.load(weights, map_location='cpu', weights_only=True)['weights'])
    net.eval()

    @torch.inference_mode()
    def upscale(x):
        v = torch.as_tensor(x, dtype=torch.float32).permute(0,3,1,2) / 255
        return net(v).clamp(0,1).permute(0,2,3,1).contiguous().numpy()*255
    return upscale


def affinity(images):
    # These explicit photometric statistics rank already learned styles.
    # They cannot introduce a requested object, scene or camera angle.
    x = images.astype('f') / 255
    r,g,b = x.mean((1,2)).T
    lum = x @ np.array([.299,.587,.114],dtype='f')
    return {'bright':lum.mean((1,2)), 'dark':-lum.mean((1,2)),
            'red':r-(g+b)/2, 'green':g-(r+b)/2, 'blue':b-(r+g)/2,
            'yellow':(r+g)/2-b, 'pink':(r+b)/2-g-.2*b,
            'orange':r-.25*g-.75*b, 'purple':(r+b)/2-g-.15*r,
            'white':x.min(-1).mean((1,2)), 'black':-x.max(-1).mean((1,2))}


def cue_table(first, row, images, atmospheres):
    slots = len(images)
    default = first + np.arange(32) % slots
    explicit = row.get('cues',{})
    check(not (set(explicit)-set(atmospheres)), 'Unrecognized cue '+str(set(explicit)-set(atmospheres)))
    if row.get('equivalences'):
        explicit = dict(explicit)
        for cue,similar in row['equivalences'].items():
            if cue not in explicit and similar in explicit:explicit[cue]=explicit[similar]
    scores = explicit if row.get('captions_only') else {**affinity(images), **explicit}
    table = [default.tolist()]
    used = []
    for cue in atmospheres:
        if cue not in scores or (not row.get('captions_only') and not terms.compatible(row['name'],cue)):
            table.append(default.tolist())
            continue
        score = np.asarray(scores[cue], dtype='d')[:slots]
        check(score.shape == (slots,) and np.isfinite(score).all(), 'Invalid cue scores '+cue)
        if np.ptp(score) <= 1e-5:
            table.append(default.tolist())
            continue
        # If the ordinary choice already ranks in the top third, retain it.
        best = np.argsort(-score, kind='stable')[:max(1,(slots+2)//3)] + first
        if row.get('captions_only'):
            # Only allow positive labels. A single rare caption must not
            # donate unrelated modes solely to fill a fixed shortlist.
            best = first + np.flatnonzero(score>0)
            check(len(best)>0,'No marked caption for '+cue)
        choice = np.where(np.isin(default,best),default,best[np.arange(32)%len(best)])
        # Avoid modulo coupling when ranks and the number of modes share factors.
        if len(best)>1:
            out = ~np.isin(default,best)
            choice[out] = best[np.arange(int(out.sum()))%len(best)]
        table.append(choice.tolist())
        used.append(cue)
    return table, used


class Fitter:
    """Binary local density fit with the identities of the two teacher groups known."""
    def __init__(self, threads):
        self.threads = threads
        self.up = None
        self.book = cKDTree(np.load(LUMEN/'centers.npy'))
        x = ((np.arange(192)+.5)*6/192-.5).clip(0,5-.00001)
        self.region = np.floor(x).astype(int)
        self.mix = (.5-.5*np.cos((x-self.region)*np.pi))[None,None,:,None].astype('f')
        self.edges = np.flatnonzero(np.diff(self.region))+1
        self.a, self.b = np.indices((2,2)).reshape(2,4)
        direction = np.fromfile(SRC/'direction.u16','<u2').reshape(64,96)
        check(np.all(direction == self.region[::2]), 'Region alignment')

    def local_model(self, raw):
        # The two groups each have eight local responses from the same
        # independently sampled prototype. Their IDs align the regional
        # clusters. Soft membership also depends on observed RGB similarity.
        n = raw.shape[1]
        x = raw.reshape(-1,*raw.shape[2:]).astype('f')
        h,w = x.shape[1:3]
        group = np.repeat([0,1],n)
        columns = (np.arange(w)+.5)*6/w-.5
        center = raw.mean(1,dtype='f')
        delta = ((x[:,None]-center[None])**2).mean((2,4))
        sq = ((center[0]-center[1])**2).mean((0,2))
        window = (.05+np.exp(-((columns[None]-np.arange(6)[:,None])/.7)**2)).astype('f')
        energy = (delta @ window.T).transpose(0,2,1)
        span = np.maximum(1., window @ sq)
        logit = -energy / (.5*span[None,:,None])
        logit += np.where(group[:,None,None] == np.arange(2), 3.5, 0.)
        q = np.exp((logit-logit.max(-1,keepdims=True)).clip(-18,0)).astype('d')
        q /= q.sum(-1,keepdims=True)
        z = q / q.sum(0,keepdims=True)
        effective = float((1/(z*z).sum(0)).min())
        check(effective >= 4 and z.max() < .26, 'Insufficient effective support')
        proj = (z.transpose(1,2,0).reshape(12,2*n).astype('f') @ x.reshape(2*n,-1))
        proj = proj.reshape(12,h,w,3)
        if h == 64:
            if self.up is None:
                self.up = upscaler(self.threads)
            proj = self.up(proj)
        even = q[:,::2].mean(0)
        bridge = np.full((2,2,2), .05)
        for j in range(1,6,2):
            bridge += np.einsum('na,nb,nc->abc', q[:,j-1], q[:,(j+1)%6], q[:,j])
        wings = np.stack([q[:,2].T @ q[:,j] + .2 for j in (0,4)],axis=1)
        return proj.reshape(6,2,128,192,3), finite(even), finite(bridge), finite(wings), effective

    def spatial(self, proj):
        # Equivalent to the Harbor 3x3 feature and endpoint repair. The
        # right and left conditional tables can share a boundary state
        # while disagreeing about each nonlocal state across the seam.
        x = np.arange(192)
        left = proj[self.region,:,:,x].transpose(1,2,0,3)
        right = proj[self.region+1,:,:,x].transpose(1,2,0,3)
        pair = left[self.a]*(1-self.mix)+right[self.b]*self.mix
        vertical = pair.copy()
        vertical[:,1:] += pair[:,:-1]
        vertical[:,:-1] += pair[:,1:]
        vertical[:,[0,-1]] /= 2
        vertical[:,1:-1] /= 3
        mean = vertical.copy()
        mean[:,:,1:] += vertical[:,:,:-1]
        mean[:,:,:-1] += vertical[:,:,1:]
        for edge in self.edges:
            mean[:,:,edge-1] += vertical[self.b*3,:,edge] - vertical[:,:,edge]
            mean[:,:,edge] += vertical[self.a*3,:,edge-1] - vertical[:,:,edge-1]
        mean[:,:,[0,-1]] /= 2
        mean[:,:,1:-1] /= 3
        a = (.33*pair+.67*mean).reshape(4,64,2,96,2,3).transpose(0,1,3,2,4,5)
        a = a.reshape(-1,4,3)
        mu = a.mean(1,keepdims=True)
        features = (mu+(a-mu)*1.68).reshape(-1,12)
        ids = self.book.query(features,k=1,workers=self.threads)[1]
        return ids.reshape(4,64,96).astype('<u2')


def build(out, rows, batch, provenance, threads, packing=None, bank_dir=None, fit='legacy', retrained=False, edition='Wide', compact=False, deframe=False):
    t0 = time.monotonic()
    check(sha(SRC/'Latent.ttf') == PARENT, 'Source Harbor mismatch')
    prior = read(SRC/'prior.json')
    ring = prior['ring']
    old = labels()
    count = len(old)
    check(count == len(prior['prompts']) == 19 and len(ring['even']) == 608, 'Wrong parent')
    check(ring['V'] == 2 and ring['M'] == 1 and ring['S'] == 6 and ring['pack'] == 3, 'Wrong grammar')
    if retrained:
        old=[];count=0
        for key in ['even','wings','bridge','byScene']:ring[key]=[]
        for key in ['prompts','root']:prior[key]=[]
    if retrained and (edition in ('Scenes','Animals') or len(rows)>70):
        extras=list(terms.EXTRA)
        ring['atmospheres']+=extras
        ring['background']+=[[0]*32 for _ in extras]
    names = old+[terms.canonical(row['name']) for row in rows]
    aliases = {i+count:r['aliases'] for i,r in enumerate(rows) if r.get('aliases')}
    words = terms.lexicon(names, ring['atmospheres'], aliases=aliases)
    changed = {k:[v,words[table].get(k)] for table in ('words','sky')
               for k,v in ring[table].items() if words[table].get(k)!=v}
    ring.update(words)
    if compact and retrained and 'bicycle' in names:
        ring['phraseCues']={str(j):ring['atmospheres'].index('mountains') for j,(a,b,i) in enumerate(ring['names']) if (a,b)==('mountain','bike')}
    if retrained and deframe:
        from wide_roster import ANIMALS
        # Species take priority when a place word appears before the animal.
        ring['actorFirst']=[i for i,k in enumerate(names)if k in ANIMALS]
        for row in rows:
            row['equivalences']={k:v for k,v in {'night':'dark','dark':'night','winter':'snow','snow':'winter','sunrise':'sunset','storm':'clouds'}.items() if k in ring['atmospheres']}
    grammar = terms.verify(names,ring['atmospheres'],ring)
    total = len(ring['even'])+sum(r['slots'] for r in rows)
    check(all(1<=r['slots']<=32 for r in rows), 'Each class has 1 to 32 slots')
    check(total<=(2056 if compact else 1172) and len(names)<=(200 if compact else 96),
          f'{total} total styles above current limit. Lower --slots, or specify per-class slot counts.')
    pack = 4 if compact else packing or (4 if 26282+35*total+34*len(names)>65000 else 3)
    glyphs = 26282+(15 if pack == 4 else 35)*total+34*len(names)
    check(glyphs<=65535,'Glyph capacity exceeded. Use --pack 4.')
    ring['pack'] = pack
    print('Planning', len(names), 'classes,', total, 'modes, packing', pack,
          'estimated glyphs', glyphs, flush=True)

    # Preserve all existing class rows, the 12,288-patch decoder, the local
    # denoiser, world, color dictionary, and 32 atmosphere interpretations.
    out.mkdir(parents=True,exist_ok=False)
    for name in COMPONENTS:
        if name in provenance.get('notices',{}):
            check(bank_dir is not None,'Pass bank_dir to copy the full teacher notices')
            notice=(bank_dir/name).read_bytes()
            check(full_notice(name,notice) == provenance['notices'][name],'Teacher notice changed '+name)
            (out/name).write_bytes(notice)
        else:
            shutil.copyfile(SRC/name,out/name)
    codec = read(SRC/'codec.json')
    fixture = provenance['kind'].startswith('fixture')
    codec['edition'] = 'Neuron Wide Fixture' if fixture else 'Neuron '+edition
    write(out/'codec.json', codec)
    notes = []
    if fit=='legacy':
        fitter=Fitter(threads)
    else:
        from wide_fidelity import FidelityFitter
        check(fit in ['calibrated','regional'],fit)
        fitter=FidelityFitter(threads,risk=1.35,contrast=1.35,luma=.75,sharpen=1.12,locked=fit=='calibrated')
        for row in rows: row['captions_only']=True
    records = []
    with (out/'clusters.u16').open('xb') as target:
        if not retrained:
            with (SRC/'clusters.u16').open('rb') as parent:
                shutil.copyfileobj(parent,target)
        for i,row in enumerate(rows):
            start = len(ring['even'])
            photos = []
            for j in range(row['slots']):
                raw = batch(i,j)
                digest=sha(raw);boxes=None
                if retrained:
                    from wide_frame import prepare
                    raw,boxes=prepare(raw,detect=deframe)
                if raw.shape[1]==4:
                    from wide_fidelity import controls
                    check(fit=='calibrated','Short training groups require the calibrated model')
                    proj,even,bridge,wings,support=raw.mean(1,dtype='f'),*controls(locked=True),4.
                else:proj,even,bridge,wings,support = fitter.local_model(raw)
                spatial = fitter.spatial(proj)
                spatial.tofile(target)
                identity = 2*len(ring['even'])
                ring['even'].append((even+identity).tolist())
                ring['bridge'].extend((bridge+identity).tolist())
                ring['wings'].extend((wings+identity).tolist())
                photos.append(raw.mean((0,1),dtype='f'))
                mean = raw.mean(1,dtype='f')
                distinct = [len({sha(x) for x in g}) for g in raw]
                difference = float(np.mean((mean[0]-mean[1])**2)**.5)
                records.append(dict(label=row['name'],slot=j,source=digest,crops=boxes,
                    effective=support,distinct=distinct,difference=difference,spatial=sha(spatial)))
            table,used = cue_table(start,row,np.stack(photos),ring['atmospheres'])
            name = names[count+i]
            display = row.get('display',terms.DISPLAY.get(name,name))
            prompt = row.get('prompt',article(display))
            check(meaning(ring,prompt)==(count+i,0),'Canonical prompt collision '+prompt)
            prior['prompts'].append(prompt)
            prior['root'].append(table[0])
            ring['byScene'].append(table)
            fallbacks={k:v for k,v in row.get('equivalences',{}).items()if k in used and k not in row.get('cues',{})}
            notes.append(dict(name=name,start=start,slots=row['slots'],cues=used,fallbacks=fallbacks))
            if i%10==0 or i==len(rows)-1:print(f"{i+1}/{len(rows)} {name} {row['slots']} slots at {start}",
                  round(time.monotonic()-t0,1),'s',flush=True)

    if compact and retrained and fit=='calibrated':ring['compactFlat']=True
    ring['latents'] = total*2
    prior['globalCounts'] = [1]*(total*4)
    check(len(ring['even'])==total and len(ring['bridge'])==len(ring['wings'])==2*total, 'Ragged node shapes')
    check((out/'clusters.u16').stat().st_size == total*4*6144*2, 'Ragged cluster rows')
    check(len(prior['prompts'])==len(prior['root'])==len(ring['byScene'])==len(names), 'Missing subjects')
    write(out/'prior.json',prior)
    meta = dict(parent=PARENT, provenance=provenance, classes=names, additions=notes, fit=fit, retrained=retrained, deframe=deframe, edition=edition,compact=compact,
                changedWords=changed, controls=grammar, total=total, pack=pack, threads=threads,
                sharedComponents={k:sha(out/k) for k in COMPONENTS}, centers=sha(LUMEN/'centers.npy'),
                spatial=sha(out/'clusters.u16'), prior=sha(out/'prior.json'),
                code={k:sha(HERE/k) for k in ['wide_terms.py','wide_native.py','wide_native.mjs',
                        '../latent/photography.mjs','../latent/build.mjs']},
                records=records, fittingSeconds=round(time.monotonic()-t0,2))
    if retrained:meta['code']['wide_frame.py']=sha(HERE/'wide_frame.py')
    if fit!='legacy':meta['code']['wide_fidelity.py']=sha(HERE/'wide_fidelity.py')
    if compact:
        for key in ('wide_compact.py','wide_compact.mjs'):meta['code'][key]=sha(HERE/key)
    write(out/'wide-plan.json',meta)
    if compact:
        from wide_compact import compile_compact
        compile_compact(out)
    else:compile_model(out)


def compile_model(out):
    before = time.monotonic()
    with (out/'compile.log').open('xb') as f:
        cmd = ['node','--max-old-space-size=6144',str(HERE/'wide_native.mjs'),str(out)]
        status = subprocess.run(cmd, cwd=HERE, stdout=f,stderr=subprocess.STDOUT,check=False)
    if status.returncode:
        raise RuntimeError((out/'compile.log').read_text('utf8')[-2100:])
    meta = read(out/'Latent.json')
    info = {k:meta[k] for k in ('width','height','codes','bytes','GSUB','glyphs','lookups','passes','T')}
    info.update(seconds=round(time.monotonic()-before,2),font=sha(out/'Latent.ttf'),
                trace=sha(out/'LatentTrace.ttf'))
    write(out/'wide-built.json',info)
    print(info,flush=True)


def validate(out, depth):
    start = time.monotonic()
    plan = read(out/'wide-plan.json')
    manifest = read(out/'wide-built.json')
    for name,key in [('Latent.ttf','font'),('LatentTrace.ttf','trace')]:
        check(sha(out/name) == manifest[key], 'Binary drift')
    check(sha(out/'prior.json')==plan['prior'] and sha(out/'clusters.u16')==plan['spatial'],'Field drift')
    for k,digest in plan['sharedComponents'].items():
        if k in plan['provenance'].get('notices',{}):
            check(full_notice(k,(out/k).read_bytes())==digest==plan['provenance']['notices'][k],
                  'Wrong teacher notice '+k)
        elif k=='world.u16' and plan.get('worldFit'):
            model=plan['worldFit']
            check(sha(out/k)==digest==model['checksum'],'World field changed')
            v=np.fromfile(out/k,'<u2');p=read(out/'prior.json')
            check(len(v)==model.get('planes',1)*model['worlds']*6144 and v.max()<p['R'] and p['ring']['M']==model['worlds'],'World shape')
        else:
            check(sha(out/k)==digest==sha(SRC/k),'Changed shared '+k)
    if plan.get('worldFit',{}).get('planes')==3:
        from wide_shadow import ShadowIris
        m=ShadowIris(out)
    else:m=Iris(out)
    old=SRC/'plain/checks'
    baseline=read(old/'native.json')['cases']
    reference=np.load(old/'expected.npy',mmap_mode='r')
    head=read(SRC/'prior.json')
    if plan.get('retrained'):baseline=[]
    for key in (('even','wings','bridge','byScene') if baseline else ()):
        before=head['ring'][key]
        check(m.b[key][:len(before)]==before,key+' changed in original modes')
    with (out/'clusters.u16').open('rb') as f:
        if baseline:check(sha(f.read((SRC/'clusters.u16').stat().st_size))==sha(SRC/'clusters.u16'),'Legacy conditions changed')
    results=[]
    controls=[]
    steps=list(range(m.steps+1))
    def test(prompt,seed,stages,compare=None,slot=None):
        text=m.text(prompt,seed)
        row=dict(prompt=prompt,seed=seed,tape=sha(text.encode('ascii')),stages=stages)
        if compare is not None:
            check(baseline[compare]['sha256']==row['tape'],'Changed input')
        # Compare every sampled token via the trace font and every color
        # and position via the final TTF. Retain compact diagnostic hashes.
        tokens,ink=m.test(text,stages)
        if compare is not None:
            for k,(_,a) in enumerate(m.sample(text)):
                if k in stages:
                    check(np.array_equal(m.palette[a],reference[compare,k]),('Harbor drift',prompt,k))
        if slot is not None:check(m.choices['style']==slot,'Incorrect style table')
        row.update(choices=m.choices,pixels=sha(ink),tokens=sha(tokens))
        results.append(row)
        return m.palette[ink]
    original_steps=steps if depth=='deep' else [16]
    for i,row in enumerate(baseline):
        test(row['prompt'],row['seed'],original_steps,compare=i)
    print('Retained',len(baseline)*len(original_steps),'parent frames',flush=True)
    for j,row in enumerate(plan['additions']):
        pick=m.prior['prompts'][(0 if plan.get('retrained') else 19)+j]
        stages=steps if j<2 and depth!='smoke' else [16]
        a=test(pick,0,stages,slot=row['start'])
        b=test(pick,64,[16],slot=row['start'])
        def pool(x):
            return x.reshape(8,16,12,16,3).mean((1,3))
        delta=float(np.mean((pool(a)-pool(b))**2)**.5)
        controls.append([pick,round(delta,3)])
        if depth=='deep':
            for k in range(1,row['slots']):
                test(pick,k,[16],slot=row['start']+k)
        if j%10==9:print('Verified',j+1,'new classes',flush=True)
    for row in plan.get('worldFit',{}).get('links',[]):
        k=plan['classes'].index(row['label'])
        wanted=row['cues']
        if depth=='smoke':wanted=wanted[:1]
        for cue in wanted:
            cue_id=m.b['atmospheres'].index(cue)
            word=cue.replace('+',' ') if '+' in cue else next(w for w,j in m.b['sky'].items() if j==cue_id)
            prompt=m.prior['prompts'][k]+' '+word
            check(meaning(m.b,prompt)==(k,cue_id+1),'Invalid world cue')
            test(prompt,1,[16],slot=row['style'])
    parser=terms.verify(plan['classes'],m.b['atmospheres'],m.b)
    if depth!='smoke':
        for text,i,c in terms.cases(plan['classes'],m.b['atmospheres'],m.b):
            if i is not None:
                check(meaning(m.b,text)==(i,0 if c is None else c+1),text)
                test(text,13,[16])
    if m.b.get('actorFirst'):
        for phrase in ['forest fox','a fox in the woods','the fox in a forest','a wolf on the coast','a dog by the creek','a bear on a peak','a fox at sunrise','a mountain bike']:
            if 'bike' in phrase and 'bicycle' not in plan['classes']:continue
            i,j=meaning(m.b,phrase)
            actor=next(w for w in phrase.split()if w in ('fox','wolf','dog','bear','bike'))
            check(plan['classes'][i]==('bicycle'if actor=='bike'else actor)and j>0,'Missing actor or location '+phrase)
            test(phrase,130,[16])
    evidence=dict(what=plan['provenance']['kind'],font=manifest['font'],depth=depth,
                  parser=parser,parentFrames=len(baseline)*len(original_steps),
                  frames=sum(len(r['stages'])for r in results),seeds0and64CoarseRMSE=controls,
                  shapeMedianMs=round(float(np.median(m.font.times)),3),
                  seconds=round(time.monotonic()-start,2),rows=results)
    write(out/('verified-'+depth+'.json'),evidence)
    print('Native verified',evidence['frames'],'TTF frames and traces, refs matched,',
          evidence['shapeMedianMs'],'ms median final-font shaping',flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--fixture',type=int,help='Stress only. Number of additional placeholder classes.')
    group.add_argument('--bank',type=Path,help='Directory with samples.npy and classes.json')
    group.add_argument('--verify-only',action='store_true')
    parser.add_argument('--slots',type=int,help='Cap the number of slots per added class')
    parser.add_argument('--out',required=True,type=Path,help='Fresh directory inside the broad study root')
    parser.add_argument('--threads',type=int,default=2)
    parser.add_argument('--fit',choices=['legacy','calibrated','regional'],default='legacy')
    parser.add_argument('--retrain',action='store_true')
    parser.add_argument('--compact',action='store_true')
    parser.add_argument('--deframe',action='store_true')
    parser.add_argument('--edition',choices=['Wide','Harbor','Animals','Scenes'],default='Wide')
    parser.add_argument('--pack',type=int,choices=[3,4])
    parser.add_argument('--test',choices=['smoke','standard','deep','none'],default='standard')
    a=parser.parse_args()
    out=(a.out if a.out.is_absolute() else LAB/a.out).resolve()
    check(out.is_relative_to((ROOT/'broad').resolve()) and out!=(ROOT/'broad').resolve(), 'Use a new broad study subfolder')
    if a.fixture is not None:check(out.is_relative_to(LAB.resolve()),'Fixtures belong in broad/native-test')
    check(1<=a.threads<=16 and (a.slots is None or 1<=a.slots<=32),'Thread or slot count outside range')
    if not a.verify_only:
        check(not out.exists(), 'Choose a fresh output folder')
        if a.bank:
            dataset=bank(a.bank.resolve(), a.slots)
        else:
            dataset=probe_bank(a.fixture,a.slots or 4)
        build(out,*dataset,threads=a.threads,packing=a.pack,bank_dir=a.bank,fit=a.fit,retrained=a.retrain,compact=a.compact,edition=a.edition,deframe=a.deframe)
    if a.test!='none':
        validate(out,a.test)


if __name__=='__main__':
    with threadpool_limits(limits=1):
        main()
