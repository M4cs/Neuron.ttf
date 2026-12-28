"""Exhaustive source-label visibility, contact and split diagnostics."""
import os
for k in ('OPENBLAS','MKL','NUMEXPR','OMP'):os.environ[k+'_NUM_THREADS']='1'
from art import vp,equipment,np,rig
from pathlib import Path
from collections import Counter,defaultdict
from PIL import Image,ImageFilter
import hashlib,json
import varbirds as birds

def sha(blob):return hashlib.sha256(blob).hexdigest()
def freeze(name,report):
    p=vp.ROOT/name
    if p.exists():assert json.loads(p.read_bytes())==report,name+' changed'
    else:p.write_bytes((json.dumps(report,sort_keys=True,indent=2)+'\n').encode())
def describe(values):
    return dict(n=len(values),minimum=round(float(np.min(values)),6),
                average=round(float(np.mean(values)),6),maximum=round(float(np.max(values)),6))

def expected(r,e):
    # Correct equipment pixels before they are covered by a wingtip or foot.
    action=r['action'];a=r['anchors']
    for side in ('far','near'):
        targets=[]
        if action in ('driving','cycling','riding'):
            if action=='cycling':
                t=rig.PARTS['handlebar']
                mask=(e.frameParts==t)|(e.controlsParts==t)
            else:mask=e.controlsParts==rig.PARTS[side+'Grip']
            targets.append(('Grip','Hand',mask))
        if action=='cycling':targets.append(('Pedal','Foot',e.seatParts==rig.PARTS[side+'Pedal']))
        if action=='riding' and side=='near':targets.append(('Peg','Foot',e.bindingParts==rig.PARTS['footpeg']))
        if action in ('snowboarding','skateboarding','surfing'):
            targets.append(('Contact','Foot',np.isin(e.frameParts,[rig.PARTS['board'],rig.PARTS['rail']])))
        for name,part,mask in targets:
            u,v=[round(f*2) for f in a[side+name]]
            z=(slice(v-3,v+4),slice(u-3,u+4))
            yield side+name,vp.PARTS[side+part],z,mask[z]
def clearance(p,q):
    a=np.argwhere(p);b=np.argwhere(q)
    if not len(a) or not len(b):return 20
    return int(np.abs(a[:,None]-b[None,:]).max(2).min())

def run():
    bank=vp.load(verify=True)
    bmeta=birds.verify()
    r,h,_,p,_=birds.load(None,parts=True)
    assert np.array_equal(birds.PALETTE,vp.PALETTE)
    report=dict(heads=bmeta['hashes']['heads.u8'],counts=bank.manifest['counts'],
                sourcePairs=bank.manifest['unique'],geometryGroups=0,perAction={})
    all_source=defaultdict(set);clips=0
    for t in bank.rows:all_source[t['split']].add(t['source'])
    for s,v in all_source.items():
        assert all(v.isdisjoint(w) for u,w in all_source.items() if u!=s)
    grouped=Counter()
    facing=Counter();crown=[];allCrowns=[];overlaps=[];contactMiss=[]
    matching=0;allPairs=0;allEye=[];allBeak=[]
    for act in vp.ACTIONS:
        vals=defaultdict(list)
        contacts=defaultdict(list)
        for i in range(0,len(bank.rows),len(vp.COLORS)):
            t=bank.rows[i]
            if t['action']!=act:continue
            grouped[act]+=1
            back,front,low,high=(getattr(bank,k)[i] for k in vp.KEYS)
            block=slice(i,i+len(vp.COLORS))
            assert np.all(bank.backParts[block]==low) and np.all(bank.frontParts[block]==high)
            assert np.all((bank.front[block]==16)==(high==0)) and np.all((bank.back[block]==16)==(low==0))
            assert all(bank.rows[z]['anchors']==t['anchors'] for z in range(i,i+len(vp.COLORS)))
            x,y=t['face']
            assert x%2==y%2==0 and t['neck']==[x,y+9]
            for side in ('left','right'):
                b,f,anchors=vp.render(dict(t,facing=side))
                assert np.array_equal(b if side=='left' else b[:,::-1],back)
                assert np.array_equal(f if side=='left' else f[:,::-1],front)
                assert anchors['face']==[x if side=='left' else 95-x,y]
                facing[side]+=1
            e=equipment(act,t['gesture'],t['equipmentColor'])
            needed=list(expected(t,e))
            for k,bird in enumerate(r):
                allPairs+=1
                head=birds.place(h[k],x,y)
                parts=birds.place(p[k],x,y)
                ink=head!=16
                clips+=int(ink.sum()!=(h[k]!=16).sum())
                overlap=np.count_nonzero(ink&np.isin(low,[vp.PARTS['chest'],vp.PARTS['torso'],vp.PARTS['belly']]))
                overlaps.append(overlap)
                top=int(np.argmax(ink.any(1)))
                allCrowns.append(top)
                if bird['noun']=='pelican':crown.append(top)
                fractions=[]
                for part in ('eye','beak'):
                    zone=parts==birds.PARTS[part]
                    score=np.count_nonzero(zone&(high==0))/np.count_nonzero(zone)
                    fractions.append(score)
                allEye.append(fractions[0]);allBeak.append(fractions[1])
                if vp.form(bird['noun'])!=t['design']:continue
                matching+=1
                vals['eye'].append(fractions[0]);vals['beak'].append(fractions[1])
                vals['bodyOverlap'].append(overlap)
                packed=np.where(high!=0,high,np.where(ink,0,low))
                for name,part,z,mask in needed:
                    dist=clearance(packed[z]==part,mask)
                    contacts[name].append(dist)
                    if dist>1:contactMiss.append([t['id'],bird['id'],name,dist])
        report['perAction'][act]=dict(metrics={k:describe(v) for k,v in vals.items()},
                    contactPixels={k:describe(v) for k,v in contacts.items()})
    assert clips==0 and min(crown)>0 and min(allCrowns)>0 and min(overlaps)>0
    report.update(geometryGroups=sum(grouped.values()),distinctActionDesignPoses=dict(grouped),
                  checkedDirections=dict(facing),allPairs=allPairs,matchedPairs=matching,
                  allEyes=describe(allEye),allBeaks=describe(allBeak),clippedHeads=clips,
                  allTopMargin=describe(allCrowns),pelicanTopMargin=describe(crown),
                  chestOverlap=describe(overlaps),outsideOnePixel=contactMiss)
    print('All head/body pairings',allPairs,'matched',matching,'clipped',clips,'pelican crown',min(crown))
    print('All eye and bill minima',min(allEye),min(allBeak),'contact misses over one pixel',len(contactMiss),contactMiss[:8])
    for act,x in report['perAction'].items():
        print(act,x['metrics']['beak']['minimum'],x['metrics']['eye']['minimum'],
              {k:r['maximum'] for k,r in x['contactPixels'].items()})
    assert report['perAction']['cycling']['metrics']['eye']['minimum']==1
    assert report['perAction']['cycling']['metrics']['beak']['minimum']==1
    freeze('audit.json',report)
    freeze('freeze.json',bank.manifest)

if __name__=='__main__':run()
