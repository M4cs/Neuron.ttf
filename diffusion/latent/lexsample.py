"""Read only compiled native TTFs for the full frozen noun panel."""
from detail import *
from infer import Sampler
from lextransfer import SOURCE,DEFAULTS
from overgrammar import select
from fontTools.ttLib import TTFont
from validate import unambiguous

def run(name):
    d=OUT/name;low=OUT/(name+'96')
    g=get(d/'prior.json')['composition'];print(unambiguous(g),'spelling checks',flush=True)
    m=Sampler(d,d,trace=False);l=Sampler(low,low,trace=False)
    for file in [d/'Latent.ttf',low/'Latent.ttf']:
        with TTFont(file,lazy=True) as f:
            notice=f['name'].getDebugName(13)
            assert all((SOURCE/'notices'/n).read_text(encoding='utf-8-sig') in notice for n in ['Fluent-LICENSE.txt','WordNet-LICENSE.txt'])
    results=[];refs={};fields={k:[] for k in ('scenes','small','empty','small-empty')}
    t=time.monotonic()
    for row in map(json.loads,(SOURCE/'out/rows.jsonl').read_bytes().splitlines()):
        p=row['prompt'];line=m.text(p,0);kind=row['placement']
        i,j=m.parse(p);key=select(g,i,j,0)
        assert g['subjects'][i]['noun']==row['id'] and l.text(p,0)==line
        s=g['settings'][j%len(g['settings'])]
        act,place,light=DEFAULTS[kind];assert s['setting']==place and s['light']==light
        if kind not in refs:
            blank=act+' '+s['phrase'];b=m.text(blank,0)
            k,w=m.parse(blank);a,back=select(g,k,w,0)
            assert g['subjects'][k]['actor']=='scene' and back==key[1]
            refs[kind]=(m.font.shape(b,8),l.font.shape(b,8),back,blank)
        u,v,world,blank=refs[kind];assert world==key[1]
        x=m.font.shape(line,8);y=l.font.shape(line,8)
        z,tx=list(m.sample(line))[-1];zz,ty=list(l.sample(line))[-1]
        assert np.array_equal(z,zz) and np.array_equal(tx,x) and np.array_equal(ty,y)
        for k,data in zip(fields,(x,y,u,v)):fields[k].append(data)
        results.append(dict(id=row['id'],prompt=p,tape=0,setting=place,light=light,empty=blank))
        if len(results)%150==0:print(len(results),round(time.monotonic()-t,1),flush=True)
    path=d/'noun-panel'
    path.mkdir(exist_ok=True)
    for k,data in fields.items():np.stack(data).astype('u1').tofile(path/(k+'.u8'))
    (path/'rows.jsonl').write_bytes(''.join(json.dumps(r,sort_keys=True)+'\n' for r in results).encode())
    put(path/'checks.json',dict(count=len(results),program=digest(d/'Latent.ttf'),low=digest(low/'Latent.ttf'),
        input=digest(SOURCE/'out/rows.jsonl'),panels={p.name:digest(p) for p in sorted(path.iterdir()) if p.suffix in ['.jsonl','.u8']},
        latentSites=len(results)*1536,fullColorCells=len(results)*30720,blankPrograms=len(refs)*2))
    print(get(path/'checks.json'),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('name',nargs='?',default='lextrial')
    run(p.parse_args().name)
