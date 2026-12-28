"""Only raw words and noise enter both programs. Freeze outputs before label access."""
from settings import *
from infer import Sampler
from overgrammar import select
import uharfbuzz as hb
import argparse,time

def selector(folder,g):
    font=hb.Font(hb.Face((folder/'Selector.ttf').read_bytes()))
    p=get(folder/'Selector.json')
    def read(t,token):
        buf=hb.Buffer();buf.add_str(t+'|'+token);buf.guess_segment_properties();hb.shape(font,buf)
        raw=[z.codepoint for z in buf.glyph_infos]
        ids=[k-p['first'] for k in raw]
        assert len(ids) in (2,3,4,5),(t,ids)
        assert 0<=ids[-2]<p['a']<=ids[-1]<p['a']+p['w']
        front=ids[:-2];dye=None;pair=None
        base=p['a']+p['w']+1
        if len(front)%2:
            dye=front.pop(0)-base
            assert 0<=dye<len(g['dyes'])
        if front:
            first=base+len(g['dyes']);count=g['stencil']['count']
            pair=(front[1]-first-count,front[0]-first)
            assert all(0<=k<count for k in pair),(raw,pair)
        return (ids[-2],ids[-1]-p['a']),pair,dye,raw
    return read
def build(name,out):
    folder=D/name
    source=D/(name+'-source')/'plan.json'
    model=Sampler(folder,folder,trace=False)
    g=model.prior['composition']
    plan=get(source)
    reader=selector(folder,g)
    rows=[];frames=[];tape=[];inputs=[];runtime=[]
    files=hashes(folder)
    files['controlsPlan']=digest(source)
    model.font.shape(model.text(PANEL['prompts'][0][-1],3999),model.steps)
    for tag,(who,act,where,light,t) in tasks():
        i,j=model.parse(t);spec=model.parse.flex.attachment(t)
        channel=g['subjects'][i]
        codes=model.parse.flex.pool(t)
        assert g['settings'][j%len(g['settings'])]['setting'] in {r['setting'] for r in plan['worlds']}
        for seed in PANEL['seeds']:
            line=model.text(t,seed)
            token=line[len(t)+1]
            (a,w),pair,dye,glyphs=reader(t,token)
            assert (a,w)==select(g,i,j,seed%32)
            assert pair==(spec[:2] if spec else None),(t,pair,spec)
            assert dye is None,(t,dye)
            body,world=plan['people'][a],plan['worlds'][w]
            nameSelected=g['subjects'][g['stencil']['first']+pair[0]]['actor'] if pair else channel['actor']
            start=time.perf_counter();pix=model.font.shape(line,model.steps)
            runtime.append((time.perf_counter()-start)*1e3)
            assert np.array_equal(pix,list(model.sample(line))[-1][1]),(name,t,seed)
            r=model.select(t,seed%32).astype('<u2')
            head=int(pair[0]) if pair else None
            slot=int(body['slot']) if 'slot' in body else None
            taps=line.split('|')[1][:-1]
            rows.append(dict(subset=tag,prompt=t,seed=seed,input=sha(line.encode()),noise=sha(taps.encode()),
                noun=who,action=act,setting=where,light=light,actor=a,world=w,head=head,slot=slot,stamp=pair,dye=dye,
                selected=nameSelected,receivedAction=body['action'],receivedPlace=world['setting'],
                receivedLight=world['light'],bodyKind=body['kind'],worldKind=world['kind'],placeMatched=codes[4]>=0,
                accepted=nameSelected==who and body['action']==act and world['setting']==where and codes[4]>=0 and (not light or world['light']==light),
                visual=sha(pix),field=sha(r),selector=glyphs))
            frames.append(pix);inputs.append(r);tape.append(np.asarray([model.alphabet.index(k) for k in taps],dtype='u1'))
        if len(rows)%128==0:print(name,len(rows),'checked',flush=True)
    assert len(rows)==464 and len(runtime)==len(rows)
    v=dict(count=len(rows),versions=dict(harfbuzz=hb.version_string(),uharfbuzz=hb.__version__),files=files,
           panel=digest(ROOT/'panel.json'),steps=model.steps,fontBytes=(folder/'Latent.ttf').stat().st_size,
           independentFile=(folder/'independent.u16').exists(),tape=sha(np.stack(tape)),conditions=sha(np.stack(inputs)),
           pixels=sha(np.stack(frames)),selectorChecks=len(rows),nativeParity=len(rows))
    np.savez_compressed(out/(name+'.npz'),frames=np.stack(frames),r=np.stack(inputs),tape=np.stack(tape))
    put(out/(name+'-checks.json'),v)
    (out/(name+'.jsonl')).write_bytes(''.join(json.dumps(q,separators=(',',':'),sort_keys=True)+'\n' for q in rows).encode())
    put(out/(name+'-timing.json'),dict(frames=len(rows),medianMs=round(float(np.median(runtime)),3),p95Ms=round(float(np.percentile(runtime,95)),3),ms=np.round(runtime,3).tolist()))
    print(name,'primary accepted',sum(r['accepted'] for r in rows if r['subset']=='primary'),'/416 median',np.median(runtime),flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--models',nargs='+',default=MODELS)
    ap.add_argument('--out',default='run')
    args=ap.parse_args()
    for name in args.models:build(name,directory(args.out))
