"""Compose original supervised labels from training components only."""
import os,sys,json,itertools,hashlib,collections
from pathlib import Path
for k in ('OPENBLAS','MKL','NUMEXPR','OMP'):os.environ[k+'_NUM_THREADS']='1'
sys.dont_write_bytecode=True
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import varmix as mix
import varbirds,varmuzzles,varplume,varfur,varvalley,varweather
from varmix import PLAN,NOUNS,ACTIONS,HELD,SETTINGS,SPLITS
def h(data):return hashlib.sha256(data).hexdigest()
def line(v):return (json.dumps(v,sort_keys=True,ensure_ascii=True,separators=(',',':'))+'\n').encode()
def pretty(v):return (json.dumps(v,sort_keys=True,ensure_ascii=True,indent=2)+'\n').encode()
PALETTE=varfur.PALETTE
modules=[varbirds,varmuzzles,varplume,varfur,varweather,varvalley]
def inputs():
    rec={}
    for src in modules:
        name=src.__name__
        assert np.array_equal(src.PALETTE,PALETTE)
        rec[name]={fn:h((src.ROOT/fn).read_bytes().replace(b'\r\n',b'\n')) for fn in ('plan.json','__init__.py','out2x/manifest.json')}
    return dict(plan=h((ROOT/'plan.json').read_bytes().replace(b'\r\n',b'\n')),sources=rec)
def world_bank():
    out={}
    for module in (varweather,varvalley):
        rows,img=module.load('train')
        for r,x in zip(rows,img):
            assert r['split']=='train' and r['layout'] in PLAN['worldLayouts'] and x.max()<16
            key=(r['setting'],r['layout'],r['light'],r['variant'])
            assert key not in out and r['sha256']==h(x)
            bands=varvalley.bands(r) if r['setting']=='rainbow valley' else None
            out[key]=(module.__name__,r,x,bands)
    assert set(out)==set(itertools.product(SETTINGS,PLAN['worldLayouts'],PLAN['lights'],PLAN['variants']))
    return out
def casting():
    assert NOUNS==varbirds.NOUNS+varmuzzles.NOUNS
    assert ACTIONS==varplume.ACTIONS==varfur.ACTIONS
    for face,frame,kind in [(varbirds,varplume,'feathers'),(varmuzzles,varfur,'mammals')]:
        if face==varbirds:
            names,portraits,_=face.load('train')
            rested,sleepers=names,portraits
        else:
            names,portraits=face.load('train')
            rested,sleepers=face.load('train',sleeping=True)
        b=frame.load(verify=True)
        body={(r['action'],r['design'],r['gesture'],r['color']):r for r in b.rows if r['split']=='train'}
        for row,head,rest,nap in zip(names,portraits,rested,sleepers):
            who=row['noun'];layout=row['layout']
            assert row['split']==rest['split']=='train' and layout in PLAN['faceLayouts']
            assert (who,layout,row['id'])==(rest['noun'],rest['layout'],rest['id'])
            design=frame.form(who) if face==varbirds else row['furDesign']
            color=frame.plumage(who,layout) if face==varbirds else row['furColor']
            assert design in frame.TRAIN_DESIGNS
            for action,gesture in itertools.product(ACTIONS,PLAN['gestures']):
                pose=body[action,design,gesture,color]
                assert pose['split']=='train' and gesture in frame.TRAIN_POSES
                portrait,raw=(rest,nap) if action=='sleeping' else (row,head)
                k=pose['id'];x,y=pose['face'];sleep=portrait.get('sleeping',False)
                assert x%2==0 and y%2==0 and x>=24 and y>=16 and pose['neck']==[x,y+9]
                placed=face.place(raw,x,y)
                hero=frame.composite(b.back[k],placed,b.front[k])
                visible=(placed!=16)&(b.front[k]==16)
                count=int((raw!=16).sum())
                assert count==int((placed!=16).sum()),(who,action,gesture,'clipped')
                eyes=face.anchors(portrait,x,y)
                for key in ('eye','farEye','nearEye'):
                    if key not in eyes:continue
                    u,v=eyes[key]
                    assert b.front[k,round(2*v+.5),round(2*u+.5)]==16,(who,action,gesture,'hidden',key)
                assert hero.min()>=0 and hero.max()==16
                assert not ((hero[0]!=16).any() or (hero[-1]!=16).any() or (hero[:,0]!=16).any() or (hero[:,-1]!=16).any()),(who,action,gesture,'edge')
                visible_fraction=round(int(visible.sum())/count,6)
                art=dict(noun=who,legacyId=row['legacyId'],family=kind,action=action,object=pose['object'],
                         gesture=gesture,pose=pose['pose'],color=color,design=design,layout=layout,face=[x,y],
                         neck=[x,y+9],facing='left',closedEyes=sleep,
                         sourceHead=dict(bank=face.__name__,id=row['id'],design=row['design'],key=row['source'],sha256=h(raw)),
                         sourceBody=dict(bank=frame.__name__,id=k,key=pose['source']),
                         foreground=h(hero),visibleHead=visible_fraction)
                yield art,hero
def choices(a):
    # One daylight and one sunset view per unique design/gesture. Balance
    # layout, lighting and background assignment within every actor-action.
    u=NOUNS.index(a['noun']);l=a['layout'];g=a['gesture'];act=a['action'];j=ACTIONS.index(act)
    slot=(g+2*l+5*u)%6
    for k,place in enumerate(PLAN['settingsByGesture'][act][slot]):
        style=(u+2*g+l+j+k)%3
        light=PLAN['lights'][(u+g+l+k)%2]
        v=int(h(line([PLAN['seed'],u,l,j,g,k]))[:8],16)%8
        yield SETTINGS[place],style,light,v
ACTIVITY=dict(cycling='riding a bicycle',riding='riding a motorcycle',driving='driving a car')
def phrase(a,where,light):
    who=a['noun'];act=a['action']
    article='an' if who in ('elephant','owl','eagle') else 'a'
    text=ACTIVITY.get(act,act)
    site={'meadow':'in a meadow','forest':'in a forest','desert':'in the desert','snowy mountains':'in the snowy mountains',
          'valley':'in a valley','rainbow valley':'in a rainbow valley','beach':'at the beach','workshop':'in a workshop'}[where]
    return f'{article} {who} {text} {site} '+('at sunset' if light=='sunset' else 'in daylight')
def candidate_rows():
    bank=world_bank()
    for a,pix in casting():
        mask=pix!=16
        face=a.pop('sourceHead');body=a.pop('sourceBody')
        for args in choices(a):
            place,layout,light,variant=args
            source,r,bg,bands=bank[args]
            x=np.where(mask,pix,bg)
            world=dict(bank=source,id=r['id'],design=r['design'],key=r['source'],sha256=r['sha256'])
            row=dict(**a,setting=place,worldLayout=layout,light=light,variant=variant,sha256=h(x),
                     caption=phrase(a,place,light),source='/'.join(['varmix',a['noun'],a['action'],str(a['layout']),str(a['gesture']),source,str(r['id'])]),
                     proof=dict(head=face,body=body,world=world))
            if bands is not None:
                row['bandPixels']=np.bincount(bands[~mask],minlength=9)[1:].tolist()
            yield row,x
def main():
    check=mix.OUT.is_dir()
    info=inputs()
    if check:
        assert json.loads((ROOT/'freeze.json').read_bytes())==info
    elif (ROOT/'freeze.json').exists():
        assert json.loads((ROOT/'freeze.json').read_bytes())==info
    else:(ROOT/'freeze.json').write_bytes(pretty(info))
    unique={};dups=[];cross=[];fore={}
    for r,x in candidate_rows():
        signature=r['sha256']
        if signature in unique:
            orig=unique[signature][0]
            dups.append((r['source'],orig['source']))
            if (r['noun'],r['action'])!=(orig['noun'],orig['action']):cross.append(dups[-1])
        else:unique[signature]=(r,x)
    assert not cross,cross[:3]
    assert len(unique)+len(dups)==9360
    filtered={k:[] for k in SPLITS}
    for r,x in unique.values():
        r['split']='test_transfer' if (r['noun'],r['action']) in HELD else 'train'
        assert fore.setdefault(r['foreground'],r['split'])==r['split']
        filtered[r['split']].append((r,x))
    pending=ROOT/'candidate'
    if not check:pending.mkdir(exist_ok=True)
    files={};stats={};ranges={}
    with open(os.devnull if check else pending/'scenes.u8','wb') as samples,open(os.devnull if check else pending/'rows.jsonl','wb') as labels:
        k=0;frames=hashlib.sha256();meta=hashlib.sha256()
        for name,group in filtered.items():
            start=k;rows=[]
            for r,x in group:
                r=dict(r,id=k)
                rows.append(r);k+=1
                data=line(r)
                frames.update(x);samples.write(x);meta.update(data);labels.write(data)
            ranges[name]=[start,k]
            stats[name]=describe(rows)
        files.update({'scenes.u8':frames.hexdigest(),'rows.jsonl':meta.hexdigest()})
    report=dict(**info,shape=[k,128,192],palette=PALETTE.tolist(),hashes=files,duplicates=dups,candidates=k+len(dups),unique=k,
                foregrounds=len(fore),ranges=ranges,summary=stats)
    if not check:
        (pending/'manifest.json').write_bytes(pretty(report))
        pending.rename(mix.OUT)
    else:assert pretty(report)==(mix.OUT/'manifest.json').read_bytes()
    if not (ROOT/'expected.json').exists():(ROOT/'expected.json').write_bytes(pretty(report))
    assert pretty(report)==(ROOT/'expected.json').read_bytes()
    for name,digest in files.items():assert mix.sha(mix.OUT/name)==digest
    for name,values in stats.items():print(name,values['count'],'/',values['pairs'],'pairs',values['settings'],'min head visibility',values['minVisible'])
    print('Candidates',report['candidates'],'unique',k,'foregrounds',len(fore),'repeated',len(dups))
def describe(rows):
    def count(key):return dict(collections.Counter(r[key] for r in rows))
    def sources(tag):return len({(r['proof'][tag]['bank'],r['proof'][tag]['id']) for r in rows})
    bows=[min(r['bandPixels']) for r in rows if 'bandPixels' in r]
    return dict(count=len(rows),pairs=len({(r['noun'],r['action']) for r in rows}),heads=sources('head'),bodies=sources('body'),worlds=sources('world'),
                foregrounds=len({r['foreground'] for r in rows}),nouns=count('noun'),actions=count('action'),settings=count('setting'),
                families=count('family'),layouts=count('layout'),gestures=count('gesture'),worldLayouts=count('worldLayout'),
                variants=count('variant'),lights=count('light'),minVisible=min(r['visibleHead'] for r in rows),
                meanVisible=round(sum(r['visibleHead'] for r in rows)/len(rows),6),rainbows=len(bows),minBandPixels=min(bows))
if __name__=='__main__':main()
