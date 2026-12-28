"""Score semantic routes separately from *visible* counterfactual differences."""
import csv,hashlib,json,sys
from pathlib import Path
from collections import Counter
import numpy as np
from cases import *

HERE=P.parent
ENGINES=('ultra','candidate')
def save(path,x):path.write_bytes((json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n').encode())
def table(path,rows):
    with path.open('w',encoding='utf8',newline='') as output:
        w=csv.DictWriter(output,rows[0].keys(),lineterminator='\n')
        w.writeheader();w.writerows(rows)
def sha(x):return hashlib.sha256(x).hexdigest()
aliases={'person-mage':'wizard','red-panda':'red panda','red-apple':'apple','green-apple':'apple','steaming-bowl':'noodles',
    'gem-stone':'crystal','action-umbrella':'umbrella','action-open-book':'book','open-book':'book',
    'action-bicycle':'bicycle','open-motorcycle':'motorcycle','action-horse':'horse','glass-of-milk':'milk',
    'motorbike':'motorcycle','teacup-without-handle':'tea','action-drink':'generic beverage','hot-beverage':'hot beverage',
    'glowing crystal':'crystal','crystal ball':'crystal','crystal-cluster':'crystal','ramen':'noodles','bowl of noodles':'noodles'}
def norm(s):
    root=(s or '').removesuffix('-face')
    return aliases.get(root,root.replace('-',' '))
def unpack(engine,z):
    r=z['route']
    if not r:return ('','','','','','','','','','',[])
    if engine=='ultra':
        items=r['objects']
        return norm(items[0]),r['mode'],norm(items[1]),r['scene'],r['colors'][0] or '',r['colors'][1] or '',items[0],items[1],r['framing'],'layout',list(map(norm,items[1:]))
    sec=r.get('secondary');verb=r.get('relation') or r['action']
    raw=sec
    origin='stamp' if sec and 'stamp' in r else 'explicit' if sec else 'none'
    if not sec:
        phrase=r['foreground']
        if verb in ('cycling','bicycling'):raw='bicycle'
        elif verb in ('riding','motorcycling'):
            if any(word in phrase for word in ['bicycle','motorbike','motorcycle','horse']):
                raw=next(word for word in ['bicycle','motorbike','motorcycle','horse'] if word in phrase)
            elif 'stamp' in r:raw='motorcycle'
        elif verb=='eating' and 'noodles' in phrase:raw='noodles'
        elif verb=='holding' and 'crystal' in phrase:raw='crystal'
        elif verb=='reading' and 'book' in phrase:raw='book'
        if raw:origin='fixed'
    primaryTone=r.get('dye') or r.get('tone','')
    tone='' if primaryTone=='base' else primaryTone
    return norm(r['subject']),verb,norm(raw),r.get('place','') if r['explicit'] else '',tone,r.get('secondaryTone',''),r['subject'],raw,str(r['rows'][0]),origin,[norm(raw)]
def role(engine,z,q):
    a,v,obj,place,ac,oc,aid,oid,pose,origin,items=unpack(engine,z)
    target=q['object'];ask=q['verb'];verb=v==ask
    if ask=='riding' and (v in ('cycling','bicycling','motorcycling') or (v=='sitting' and obj in ('horse','bicycle')) or (v=='driving' and obj=='motorcycle')):verb=True
    if ask=='drinking' and v=='sipping':verb=True
    weak=verb or (ask=='holding' and v in ('sheltering','reading'))
    hit=obj==target
    broad=hit or (obj=='hot beverage' and target in ('tea','coffee')) or (obj=='generic beverage' and target=='water')
    return dict(actorOK=int(a==q['actor']),verbOK=int(verb),propOK=int(hit),triple=int(a==q['actor'] and verb and hit),
             relaxed=int(a==q['actor'] and weak and broad),action=v,selected=a,prop=obj,scene=place,tone=ac,propTone=oc,actorID=aid,propID=oid,style=pose,binding=origin,multiplicity=items.count(target))
def change(p,q):
    if p is None or q is None:return -1
    return int(np.count_nonzero(np.any(p!=q,axis=-1)))
def bbox(p,q):
    if p is None or q is None:return ''
    y,x=np.where(np.any(p!=q,axis=-1))
    if not len(y):return ''
    return '/'.join(str(v) for v in (min(x),min(y),max(x)+1,max(y)+1))
def load(out):
    checks=json.loads((out/'checks.json').read_bytes())
    assert sha(P.read_bytes())==checks['panel'] and sha((out/'records.jsonl').read_bytes())==checks['records']
    records=[json.loads(q) for q in (out/'records.jsonl').read_bytes().splitlines()]
    assert [(r['text'],r['seed']) for r in records]==[(t,s) for t in prompts(checks['focus']) for s in suite['seeds']]
    result={};rgb={}
    with np.load(out/'pixels.npz') as store:
        for k in ENGINES:
            seq=store[k];assert len(seq)==len(records)
            for i,r in enumerate(records):
                key=(r['text'],r['seed'],k)
                assert r['id']==i
                result[key]=r[k]
                if r[k]['route'] is None:rgb[key]=None
                else:
                    assert sha(seq[i])==r[k]['rgb']
                    rgb[key]=seq[i]
    return checks,result,rgb
def count(rows):
    metric='actorOK verbOK propOK triple relaxed'.split()
    stats={k:sum(r[k] for r in rows) for k in metric}
    pixels=['alone','omitObject','omitVerb','swap']
    stats.update({k+'Changed':sum(r[k]>0 for r in rows) for k in pixels})
    stats['n']=len(rows)
    stats['tripleAndSwap']=sum(bool(r['triple']) and r['swap']>0 for r in rows)
    stats['wrongButSwapped']=sum(not r['triple'] and r['swap']>0 for r in rows)
    stats['swapSameMode']=sum(r['swap']>0 and r['sameMode']==1 for r in rows)
    stats['allThreeChanged']=sum(r['alone']>0 and r['omitObject']>0 and r['omitVerb']>0 for r in rows)
    stats['nPrompts']=len({r['text'] for r in rows})
    stats['unsupported']=sum(r['alone']<0 for r in rows)
    return stats
def score(path):
    out=(HERE/path).resolve()
    assert out.parent==HERE
    checks,rows,pix=load(out)
    panel=[];nums=[];clothes=[];propTone=[];focus=[]
    for k in ENGINES:
        for seed in suite['seeds']:
            get=lambda t:rows[t,seed,k]
            image=lambda t:pix[t,seed,k]
            delta=lambda a,b:change(image(a),image(b))
            for t in suite['focus']:
                first=suite['focus'][0]
                a,v,o,place,ac,oc,aid,oid,pose,origin,items=unpack(k,get(t))
                focus.append(dict(engine=k,seed=seed,text=t,actor=aid,verb=v,object=oid,scene=place,view=pose,vsWizardEatingBerry=delta(first,t),bounds=bbox(image(first),image(t)),rgb=get(t).get('rgb')))
            if checks['focus']:continue
            for q in matrix():
                t=q['text']
                base=role(k,get(t),q)
                sub=role(k,get(q['swap']),q)
                d={key:delta(t,q[key]) for key in ('alone','omitObject','omitVerb','swap')}
                fixed=all(base[key]==sub[key] for key in ('actorID','action','scene','tone'))
                panel.append(dict(engine=k,seed=seed,text=t,actor=q['actor'],verb=q['verb'],object=q['object'],**base,**d,swapText=q['swap'],sameMode=int(fixed),swapBox=bbox(image(t),image(q['swap'])),rgb=get(t).get('rgb')))
            for q in quantity():
                t=q['single'];p=q['plural'];d=q['double']
                a,b,c=[role(k,get(x),q) for x in (t,p,d)]
                nums.append(dict(engine=k,seed=seed,single=t,plural=p,double=d,singleCount=a['multiplicity'],pluralCount=b['multiplicity'],doubleCount=c['multiplicity'],pluralChange=delta(t,p),doubleChange=delta(t,d),doubleVsPlural=delta(p,d),doubleAction=c['action'],singleOK=a['triple'],pluralOK=b['triple']))
            for q in colors():
                t=q['text'];a=role(k,get(t),q)
                clothes.append(dict(engine=k,seed=seed,text=t,triple=a['triple'],expected=q['color'],received=a['tone'],colorOK=int(a['tone']==q['color']),target=q['place'],place=a['scene'],placeOK=int(a['scene'].replace(' ','')==q['place'].replace(' ','')),colorChange=delta(t,q['omitColor']),placeChange=delta(t,q['omitPlace'])))
            for q in propColor():
                t=q['text'];a=role(k,get(t),q)
                propTone.append(dict(engine=k,seed=seed,text=t,shifted=q['shift'],triple=a['triple'],target=q['color'],actorColor=a['tone'],propColor=a['propTone'],propColorOK=int(a['propTone']==q['color']),colorShift=delta(t,q['shift']),colorChange=delta(t,q['omitColor'])))
    table(out/'wizard.csv',focus)
    if checks['focus']:return
    table(out/'matrix.csv',panel);table(out/'plural.csv',nums);table(out/'colors.csv',clothes);table(out/'object-color.csv',propTone)
    report={}
    for k in ENGINES:
        subset=lambda items:[r for r in items if r['engine']==k]
        qs=subset(panel);num=subset(nums);color=subset(clothes);props=subset(propTone)
        s=dict(all=count(qs),groups={v:count([r for r in qs if r['verb']==v]) for v in suite['actions']},
               actors={a:count([r for r in qs if r['actor']==a]) for a in suite['actors']},
               seeds={i:count([r for r in qs if r['seed']==i]) for i in suite['seeds']})
        s['quantity']=dict(n=len(num),pluralChanges=sum(r['pluralChange']>0 for r in num),doubleChanges=sum(r['doubleChange']>0 for r in num),
                           pluralOne=sum(r['pluralCount']==1 for r in num),pluralTwo=sum(r['pluralCount']==2 for r in num),
                           doubleTwo=sum(r['doubleCount']==2 for r in num),doubleAndVisible=sum(r['doubleCount']==2 and r['doubleChange']>0 for r in num))
        s['color']=dict(n=len(color),actorMatches=sum(r['colorOK'] for r in color),placeMatches=sum(r['placeOK'] for r in color),
            colorAndPixel=sum(r['colorOK'] and r['colorChange']>0 for r in color),placeAndPixel=sum(r['placeOK'] and r['placeChange']>0 for r in color),
            allAndPixel=sum(bool(r['triple'] and r['colorOK'] and r['placeOK'] and r['colorChange']>0 and r['placeChange']>0) for r in color))
        s['objectColor']=dict(n=len(props),matches=sum(r['propColorOK'] for r in props),divertedToActor=sum(r['actorColor']==r['target'] for r in props),
            movedEquivalent=sum(r['colorShift']==0 for r in props),movedAndVisible=sum(r['colorShift']>0 for r in props))
        s['distinct']=[]
        for verb,targets in suite['actions'].items():
            for actor in suite['actors']:
                sub=[r for r in qs if r['verb']==verb and r['actor']==actor]
                for seed in suite['seeds']:
                    one=[r for r in sub if r['seed']==seed]
                    s['distinct'].append(dict(verb=verb,actor=actor,seed=seed,requested=len(targets),
                        outputs=len({r['rgb'] for r in one if r['rgb']}),props=sorted({r['prop'] for r in one if r['prop']})))
        s['sameSeedOutputsByAction']={v:dict(Counter(r['outputs'] for r in s['distinct'] if r['verb']==v)) for v in suite['actions']}
        s['varyingSeed']=dict(n=len(list(matrix())),allDifferent=sum(len({r['rgb'] for r in qs if r['text']==q['text']})==len(suite['seeds']) for q in matrix()))
        report[k]=s
        print(k,s['all'],s['sameSeedOutputsByAction'],flush=True)
    save(out/'summary.json',report)
if __name__=='__main__':score(sys.argv[1] if len(sys.argv)>1 else 'trial-varstudent')
