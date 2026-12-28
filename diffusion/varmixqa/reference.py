"""Post-inference matching teacher references, with separate title/text and control tracks."""
from settings import *
import varbirds,varmuzzles,varplume,varfur,varweather,varvalley,varworld,varmix
import argparse
from functools import lru_cache
from collections import Counter

class Reference:
    def __init__(self):
        self.sky={};self.bodies={};self.heads={}
        for lib in (varweather,varvalley):
            for row,img in zip(*lib.load('train')):
                key=tuple(row[k] for k in ('setting','layout','light','variant'))
                assert key not in self.sky
                self.sky[key]=img
        for kind,pose,portrait in [('feathers',varplume,varbirds),('mammals',varfur,varmuzzles)]:
            bank=pose.load(verify=True)
            for row in bank.rows:
                if row['split']=='train':
                    key=tuple(row[k] for k in ('action','gesture','color','design'))
                    self.bodies[kind,key]=(row,bank)
            for sleep in (False,True):
                recs,heads=portrait.load('train',sleeping=sleep) if portrait==varmuzzles else portrait.load('train')[:2]
                for row,head in zip(recs,heads):self.heads[row['legacyId'],row['layout'],sleep]=portrait,row,head
    @lru_cache(640)
    def hero(self,kind,action,gesture,color,design,n,layout):
        row,bank=self.bodies[kind,(action,gesture,color,design)]
        face,record,head=self.heads[n,layout,action=='sleeping']
        x,y=row['face'];placed=face.place(head,x,y);i=row['id']
        assert x%2==y%2==0
        hero=varfur.composite(bank.back[i],placed,bank.front[i])
        visible=(placed!=16)&(bank.front[i]==16)
        eyeMask=np.zeros_like(visible);pawMask=np.zeros_like(visible)
        for keys,anchors,part in [(('nearEye','farEye','eye'),face.anchors(record,x,y),eyeMask),(('nearGrip','farGrip','nearContact','farContact'),row['anchors'],pawMask)]:
            for key in keys:
                if key in anchors:
                    u,v=[int(round(2*t)) for t in anchors[key]]
                    part[max(0,v-4):v+5,max(0,u-4):u+5]=True
        # Bits distinguish all foreground (including gear), visible portrait, unmasked portrait,
        # visible eye patches and authored paw/prop anchor windows.
        region=((hero!=16).astype('u1')+2*visible+4*(placed!=16)+8*(eyeMask&visible)+16*(pawMask&(hero!=16))).astype('u1')
        meta=dict(noun=record['noun'],headId=record['id'],bodyId=i,face=[x,y],gesture=gesture,color=color,design=design,layout=layout,foreground=sha(hero),family=kind)
        return hero,region,meta
    def free(self,entry,people,worlds):
        a,w=people[entry['actor']],worlds[entry['world']]
        if a['kind']=='cast':
            assert entry['noun']=='owl' and entry['head'] is None
            return None
        assert a['kind'] in ('feathers','mammals')
        hero,reg,rec=self.hero(a['kind'],a['action'],a['gesture'],a['color'],a['design'],entry['head'],a['slot']%3)
        assert rec['noun']==entry['noun'] and a['anchors']['face']==rec['face']
        if w['kind']=='varworld':
            assert w['design'] in varworld.DESIGNS[w['setting']]['train']
            bg=varworld.render(w,w['style'],w['design'])
            if w.get('atmosphere'):
                from varworld.atmosphere import grade
                bg=grade(bg,w,w['atmosphere'])
        else:
            assert w['kind'] in ('seasons','valleys')
            bg=self.sky[tuple(w[k] for k in ('setting','layout','light','variant'))]
        pix=np.where(hero!=16,hero,bg)
        return pix,reg,dict(rec,background=sha(bg),target=sha(pix),worldLayout=w.get('layout'),variant=w.get('variant'))

def generate(models,out):
    check=get(out/'numerical.json')
    existing=None
    for name in models:
        assert name in check['samplers']
        rows=[json.loads(s) for s in (out/(name+'.jsonl')).read_bytes().splitlines()]
        routing=[{k:v for k,v in r.items() if k!='visual'} for r in rows]
        if existing is not None:assert routing==existing
        else:existing=routing
        plan=D/(name+'-source')/'plan.json'
        assert get(out/(name+'-checks.json'))['files']['controlsPlan']==digest(plan)
    plan=get(plan)
    held,y=varmix.load('test_transfer')
    info=check['conditionFile']
    assert info['sourceSplits']==digest(varmix.OUT/'manifest.json')
    fields=[{k:r[k] for k in info['controlFields']} for r in held]
    assert sha(json.dumps(fields,sort_keys=True,separators=(',',':')).encode())==info['controlHash']
    assert {tuple(p[:2]) for p in PANEL['prompts']}==varmix.HELD
    bank=Reference()
    outInfo={}
    for split,records in [('native',existing),('control',held)]:
        meta=[];targets=[];masks=[];verified=0
        for i,e in enumerate(records):
            if split=='native':
                values=bank.free(e,plan['people'],plan['worlds'])
                if values is None:
                    meta.append(dict(index=i,available=False,noun=e['noun'],action=e['action'],subset=e['subset'],seed=e['seed'],accepted=e['accepted'],family=e['bodyKind']))
                    targets.append(np.full((128,192),255,'u1'));masks.append(np.zeros((128,192),'u1'))
                    continue
                pix,mask,extra=values
                row=dict(extra,index=i,available=True,action=e['action'],setting=e['receivedPlace'],light=e['receivedLight'],subset=e['subset'],accepted=e['accepted'],seed=e['seed'])
            else:
                hero,mask,extra=bank.hero(e['family'],e['action'],e['gesture'],e['color'],e['design'],e['legacyId'],e['layout'])
                bg=bank.sky[tuple(e[k] for k in ('setting','worldLayout','light','variant'))]
                pix=np.where(hero!=16,hero,bg)
                assert e['face']==extra['face'] and e['foreground']==extra['foreground'] and e['noun']==extra['noun']
                assert sha(pix)==e['sha256'] and np.array_equal(pix,y[i])
                row=dict(extra,index=i,sourceId=e['id'],seed=6400+i,target=sha(pix),background=sha(bg),available=True,action=e['action'],setting=e['setting'],light=e['light'],worldLayout=e['worldLayout'],variant=e['variant'])
            verified+=1
            targets.append(pix);masks.append(mask);meta.append(row)
        t=np.stack(targets);u=np.stack(masks)
        np.savez_compressed(out/(split+'-reference.npz'),pixels=t,mask=u)
        (out/(split+'-reference.jsonl')).write_bytes(''.join(json.dumps(r,sort_keys=True,separators=(',',':'))+'\n' for r in meta).encode())
        outInfo[split]=dict(count=len(records),available=verified,targets=sha(t),masks=sha(u),unique=len({m['target'] for m in meta if m['available']}),families=dict(Counter(m['family'] for m in meta)))
        print(split,outInfo[split],flush=True)
    put(out/'reference.json',outInfo)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--models',nargs='+',default=MODELS)
    ap.add_argument('--out',default='run')
    args=ap.parse_args()
    generate(args.models,directory(args.out))
