"""Audit source and native retention from a full Harbor font to two specialists.

No GPU, image files or network. Requires a verified build for each named program.
Run from varphoto with the photo environment and the local Python dependencies.
"""
from collections import Counter, defaultdict
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import time

import numpy as np
from threadpoolctl import threadpool_limits
from numerical import Iris, meaning, hb

ROOT=Path(os.environ.get('NEURON_STORE','E:/Glyphs/Neuron-Research')).resolve()/'broad'
LAB=ROOT/'native-test'
EXTRA={
    'animals':[
        'a fox in snow','a fox in the forest','forest fox','a sleeping fox','a red panda',
        'a wolf at sunrise','a wolf at sunset','a cat in the garden','an owl in a tree',
        'a dog on the beach','a fox by a lake','a pelican riding a bicycle in a rainbow valley',
        'a pelican flying over water','a bear near the river','a shark underwater','a deer in the forest',
        'a tiger at night','forest','castle in snow','a blue toad driving a car',
    ],
    'scenes':[
        'night forest','a forest at night','a dark forest','castle in snow','a castle in winter',
        'a city in the rain','mountain peak at sunset','a foggy lighthouse','a city bus',
        'a mountain bike','an apple tree','a wolf in a forest','a city skyline at dawn',
        'a balloon in the mountains','an erupting volcano','a lake under the aurora',
        'a fox in snow','a red panda','a bicycle on the beach','forest fox',
    ],
}


def sha(x):
    if isinstance(x,Path):
        with x.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
    return hashlib.sha256(x).hexdigest()


def encode(x):
    return json.dumps(x,separators=(',',':'),sort_keys=True,allow_nan=False).encode('utf8')


def digest(x):return sha(encode(x))
def read(path):return json.loads(path.read_bytes())


def key(name):
    if not re.fullmatch('[A-Za-z0-9][A-Za-z0-9_-]*',name):raise ValueError(name)
    return name


def verify(ok,why):
    if not ok:raise ValueError(why)


def delta(a,b):
    return {k:[a.get(k),b.get(k)] for k in sorted(set(a)|set(b)) if a.get(k)!=b.get(k)}


def unique(items,which):
    items=list(items)
    verify(len(items)==len(set(items)), 'Duplicate '+which)
    return items


class Build:
    def __init__(self,name):
        self.name=name
        self.d=d=LAB/key(name)
        verify(d.resolve()==d,name+' redirected artifact directory')
        self.plan=p=read(d/'wide-plan.json')
        self.built=b=read(d/'wide-built.json')
        files={'Latent.ttf':b['font'],'LatentTrace.ttf':b['trace'],'prior.json':p['prior'],
               'clusters.u16':p['spatial'],**p['sharedComponents']}
        for fn,expected in files.items():
            verify(Path(fn).name==fn and sha(d/fn)==expected,name+' artifact mismatch '+fn)
        verify((d/'Latent.ttf').stat().st_size==b['bytes'],name+' size')
        proof=next((d/f'verified-{depth}.json' for depth in ('deep','standard')
                    if (d/f'verified-{depth}.json').is_file()),None)
        verify(proof is not None,name+' missing verified-standard or verified-deep')
        self.v=v=read(proof)
        verify(v['font']==b['font'] and v['depth'] in {'standard','deep'} and
               v['frames']==sum(len(x['stages'])for x in v['rows'])>0,name+' proof')
        self.prior=q=read(d/'prior.json')
        self.r=r=q['ring']
        self.labels=unique(p['classes'],'subject label')
        self.index={k:i for i,k in enumerate(self.labels)}
        self.cues=unique(r['atmospheres'],'cue')
        self.forms={t:self.labels[i]for t,i in r['words'].items()}
        self.flags={t:self.cues[i]for t,i in r['sky'].items()}
        self.loc={self.labels[i]:self.cues[c] for i,c in r['locations']}
        self.prompts=dict(zip(self.labels,q['prompts'],strict=True))
        verify(len(self.loc)==len(r['locations']) and not set(self.flags)&set(self.forms),name+' lexicon')
        self.compounds={}
        for j,(a,c,i) in enumerate(r['names']):
            attr=r.get('phraseCues',{}).get(str(j))
            self.compounds[a+' '+c]=[self.labels[i],None if attr is None else self.cues[attr]]
        verify(len(self.compounds)==len(r['names']),name+' duplicated phrase')
        self.rows={v['name']:v for v in p['additions']}
        verify(len(self.rows)==len(p['additions']) and set(self.rows)==set(self.labels),name+' unmatched subject metadata')
        self.records={(v['label'],v['slot']):v for v in p['records']}
        self.total=t=p['total']
        verify(len(self.records)==len(p['records'])==t,name+' record keys')
        self.meta=read(d/'Latent.json')
        self.codec=read(d/'codec.json')
        verify(self.meta['G']==4*t and self.meta['mask']==self.meta['symbols'][-1],name+' state dimensions')
        for axis,length in [('xs',q['w']),('ys',q['h'])]:
            ref=self.meta[axis]
            verify(len(ref)==length and list(range(ref[0],ref[0]+length))==ref,name+' position index')
        self.components={k:v for k,v in files.items() if k.endswith('.u16') and k!='clusters.u16' or k=='sampler.json'}
        self.grid=np.memmap(d/'clusters.u16',dtype='<u2',mode='r').reshape(t,4,q['h'],q['w'])
        verify((r['V'],r['S'],r['M'])==(2,6,1),name+' requires binary six-node Harbor')
        verify(len(r['even'])==t and len(r['wings'])==len(r['bridge'])==2*t==r['latents'],name+' node count')
        verify(len(q['globalCounts'])==4*t and len(r['byScene'])==len(q['root'])==len(self.labels),name+' field count')
        self.routes={};self.hashes={};self.active={}
        self.new=set()
        for k in self.labels:self._normalize(k)
        verify(self.new==set(range(t)),name+' unreachable style index')
        self.summary=dict(name=name,bytes=b['bytes'],font=b['font'],glyphs=b['glyphs'],passes=b['passes'],
                lookups=b['lookups'],styles=t,classes=self.labels,wordForms=len(self.forms),
                cueForms=len(self.flags),compounds=len(self.compounds),cues=len(self.cues),
                proof=proof.name,proofSHA=sha(proof),verifiedFrames=v['frames'],trace=b['trace'],
                planSHA=sha(d/'wide-plan.json'),sharedFiles=self.components,fit=p.get('fit'),deframe=p.get('deframe'),
                siteSymbols=2*self.meta['N'],prefix=self.meta['prefix'],activeRows=sum(map(len,self.active.values())),
                worldReads=int(np.count_nonzero(self.grid==q['R'])),globalPlaneCapacity=self.meta['G'],
                positionGlyphBases=[self.meta['xs'][0],self.meta['ys'][0]])

    def _normalize(self,k):
        """Strip only each subject's numeric offset. Assert all transitions stay in bounds."""
        i=self.index[k];row=self.rows[k]
        start=row['start'];stop=start+row['slots'];q=self.prior;r=self.r
        slots=set(range(start,stop))
        verify(not self.new&slots and slots,self.name+' overlapping indices '+k)
        self.new.update(slots)
        routes=r['byScene'][i]
        verify(len(routes)==len(self.cues)+1 and routes[0]==q['root'][i],self.name+' root '+k)
        local={}
        for cue,values in zip(['']+self.cues,routes,strict=True):
            verify(len(values)==32 and set(values)<=slots,self.name+' crossed subject '+k)
            local[cue]=tuple(a-start for a in values)
        self.routes[k]=local
        self.active[k]=sorted(c for c,v in local.items()if v!=local[''])
        result={}
        for tag,mult in [('even',1),('wings',2),('bridge',2)]:
            arr=np.asarray(r[tag][start*mult:stop*mult],dtype='i4')-2*start
            verify(arr.min()>=0 and arr.max()<2*row['slots'],self.name+' escaped region '+k)
            result[tag]=sha(arr)
        result['fields']=sha(self.grid[start:stop])
        result['globalCounts']=digest(q['globalCounts'][4*start:4*stop])
        result['routing']=digest(local)
        result['source']=digest([self.records[k,j]['source'] for j in range(row['slots'])])
        for j in range(row['slots']):
            verify(self.records[k,j]['spatial']==sha(self.grid[start+j]),self.name+' incorrect field hash '+k)
        self.hashes[k]=result

    def parse(self,phrase):
        try:i,j=meaning(self.r,phrase)
        except ValueError:return None
        label=self.labels[i]
        cue=self.cues[j-1] if j else ''
        return label,cue,bool(cue in self.active[label])

    def row(self,result):
        if result is None:return None
        return result[0],self.routes[result[0]][result[1]]


def common_parts(a,b):
    def subset(obj,keys):return {k:obj.get(k) for k in keys.split()}
    shared={k:a.components.get(k)==b.components.get(k) for k in sorted(set(a.components)|set(b.components))}
    shared.update(
        pointClasses=a.prior['classes']==b.prior['classes'],
        priorConfig=subset(a.prior,'R w h K decoder structural expertBank folded aliases')==
                    subset(b.prior,'R w h K decoder structural expertBank folded aliases'),
        # xs/ys are font-local glyph IDs. The model validates both full ranges
        # and native checking compares actual positioned coordinates. G counts
        # all subject planes, so compare the four planes per aligned slot.
        geometry=subset(a.meta,'width height block em inkBits paired')==subset(b.meta,'width height block em inkBits paired'),
        sampler=subset(a.meta,'T Q K R w h N independent structural sharedTransitions')==
                subset(b.meta,'T Q K R w h N independent structural sharedTransitions'),
        tape=subset(a.meta,'N alphabet prefix')==subset(b.meta,'N alphabet prefix'),
        colorTable=a.meta['palette']==b.meta['palette'] and a.codec['palette']==b.codec['palette'],
        graph=subset(a.r,'S M V pack compactFlat')==subset(b.r,'S M V pack compactFlat'),
        cueOrder=a.cues==b.cues,
        background=dict(zip(['']+a.cues,a.r['background'],strict=True))==dict(zip(['']+b.cues,b.r['background'],strict=True)))
    return shared


def tables(a,b):
    labels=[k for k in b.labels if k in a.index]
    rows={}
    for k in labels:
        x,y=a.rows[k],b.rows[k]
        hashes=a.hashes[k],b.hashes[k]
        diff=delta(*hashes)
        common=min(x['slots'],y['slots'])
        forms=[sorted(t for t,v in m.forms.items() if v==k) for m in (a,b)]
        changedSlots=[j for j in range(common) if not np.array_equal(a.grid[x['start']+j],b.grid[y['start']+j])]
        changedRoutes=delta(a.routes[k],b.routes[k])
        rows[k]=dict(slots=[x['slots'],y['slots']],sharedSlots=common,changedSlots=changedSlots,
                     hashes=hashes[0],changedHashes=diff,changedRoutes=changedRoutes,
                     forms=forms[0],specialistForms=forms[1],prompts=[a.prompts[k],b.prompts[k]],
                     activeRows=[a.active[k],b.active[k]],declared=[x.get('cues',[]),y.get('cues',[])],
                     cueStatus=[dict(listedButInactive=sorted(set(m.rows[k].get('cues',[]))-set(m.active[k])),
                                      activeButUnlisted=sorted(set(m.active[k])-set(m.rows[k].get('cues',[])))) for m in (a,b)])
    same=common_parts(a,b)
    count=lambda key:sum(len(row[key]) for row in rows.values())
    common=sum(r['sharedSlots']for r in rows.values())
    counts={k:sum(k in r['changedHashes'] for r in rows.values())for k in
            ['source','fields','routing','globalCounts','even','wings','bridge']}
    internals=all(same.values()) and not any(v for k,v in counts.items() if k!='source')
    summary=dict(sharedSubjects=len(labels),generalOnly=sorted(set(a.labels)-set(b.labels)),
        specialistOnly=sorted(set(b.labels)-set(a.labels)),matchedSlots=common,
        identicalSlots=common-count('changedSlots'),planeCount=4*common,
        cueAndDefaultRows=sum(len(a.routes[k]) for k in labels),changedRows=count('changedRoutes'),
        changedSubjectsByPart=counts,commonParts=same,identicalSamplingOnSharedLabels=internals,
        unchangedSharedForms=sum(1 for k,v in a.forms.items() if v in labels and b.forms.get(k)==v),
        totalSharedForms=sum(1 for k,v in a.forms.items() if v in labels),
        byteSaving=a.built['bytes']-b.built['bytes'],byteSavingPct=round(100*(1-b.built['bytes']/a.built['bytes']),3))
    return summary,rows

def word_audit(a,b,domain,labels):
    def classes(m):
        return {**{s:['subject',k]for s,k in m.forms.items()},**{s:['cue',k]for s,k in m.flags.items()}}
    roles=delta(classes(a),classes(b))
    retyped={k:v for k,v in roles.items()if all(v)}
    compounds=delta(a.compounds,b.compounds)
    names=sorted(set(a.flags)|set(b.flags)|{s for m in (a,b) for s,k in m.forms.items()if k in m.loc})
    forms={q:[] for q in sorted(set(a.cues)|set(b.cues))}
    for text in names:
        for m in (a,b):
            cue=m.flags.get(text) or m.loc.get(m.forms.get(text))
            if cue and text not in forms[cue]:forms[cue].append(text)
    checks=[];matched={};inactive={};unreachable={};issues=[];conflicts=[]
    phrase_counts=Counter()
    for label in labels:
        base=a.prompts[label]
        verify(a.parse(base)==(label,'',False),a.name+' invalid default '+base)
        checks.append(('noun',base))
        candidates={}
        for direction in ['suffix','prefix']:
            for word in names:
                phrase=base+' in '+word if direction=='suffix' else word+' '+base
                left,right=a.parse(phrase),b.parse(phrase)
                phrase_counts[direction+'Checks']+=1
                if left!=right:
                    phrase_counts[direction+'ParseChanges']+=1
                    if a.row(left)!=b.row(right):phrase_counts[direction+'RouteChanges']+=1
                    conflicts.append([direction,phrase,left,right,a.row(left)!=b.row(right)])
                if left==right and left and left[0]==label and left[1]:
                    cue=left[1]
                    # Prefer the literal cue, then a suffix and a short unambiguous spelling.
                    score=(word!=cue,direction=='prefix',len(word),word)
                    if cue not in candidates or score<candidates[cue][0]:candidates[cue]=score,phrase
        matched[label]={c:v[1] for c,v in candidates.items() if c in a.active[label] and c in b.active[label]}
        inactive[label]=[c for c in sorted(candidates) if c not in matched[label]]
        unreachable[label]=sorted((set(a.active[label])&set(b.active[label]))-set(matched[label]))
        if matched[label]:
            keys=sorted(matched[label])
            c=keys[int(sha(label.encode())[:8],16)%len(keys)]
            checks.append(('active',matched[label][c]))
        for term in sorted({s for m in (a,b)for s,k in m.forms.items()if k==label}):
            if a.parse(term)!=b.parse(term):issues.append([term,a.parse(term),b.parse(term)])
    checks.extend(('probe',q)for q in EXTRA[domain])
    details=dict(tokenChanges=roles,compoundChanges=compounds,retyped=retyped,
        locationChanges=delta(a.loc,b.loc),sharedFormFailures=issues,
        activeExamples=matched,inactiveByLabel=inactive,unreachedActive=unreachable,
        slotSemantics=conflicts,criteria='Compare canonical subject with every cue or location spelling in both positions. Counts are synthetic grammar probes.')
    summary=dict(roleChanges=len(retyped),wordFormsOnlyGeneral=sum(not v[1]for v in roles.values()),
        wordFormsOnlySpecialist=sum(not v[0]for v in roles.values()),compoundChanges=len(compounds),
        sharedNounTokenChanges=len(issues),activeCuePairs=sum(map(len,matched.values())),
        inactiveCuePairs=sum(map(len,inactive.values())),unreachedActivePairs=sum(map(len,unreachable.values())),
        notation='Active means a draw table differs from the plain noun. It does not confirm visual accuracy.',
        **{tag:phrase_counts[tag]for tag in ['prefixChecks','prefixParseChanges','prefixRouteChanges',
                                            'suffixChecks','suffixParseChanges','suffixRouteChanges']})
    return summary,details,checks


def sample_jobs(a,b,checks):
    jobs=[];unavailable=[];seen=set()
    for bucket,phrase in checks:
        if phrase in seen:continue
        seen.add(phrase)
        lf,rt=a.parse(phrase),b.parse(phrase)
        record=dict(group=bucket,phrase=phrase,general=lf,specialist=rt)
        if lf is None or rt is None:
            unavailable.append(record)
            continue
        seed=int(sha(('retention-v1/'+phrase).encode())[:8],16)&0x7fffffff
        if bucket=='active':
            verify(lf==rt and lf[2],'Inactive control '+phrase)
            root=a.routes[lf[0]]['']
            changed=[j for j,x in enumerate(a.row(lf)[1]) if x!=root[j]]
            # Deliberately exercise a routing change for the supported-cue panel.
            seed=(seed&~31)|changed[(seed>>5)%len(changed)]
        record.update(seed=seed,matchedParse=lf==rt,matchedRoute=a.row(lf)==b.row(rt),
                      nativeMs=[[],[]],info=[])
        jobs.append(record)
    return jobs,unavailable


def ms(values):
    return dict(n=len(values),median=round(float(np.median(values)),4),
                p95=round(float(np.percentile(values,95)),4)) if values else None


def native_tests(a,b,checks,repeats,domain):
    jobs,skipped=sample_jobs(a,b,checks)
    verify(jobs,domain+' no shared valid phrases')
    models=[a.m,b.m]
    # Build each text independently. Leave all samples outside the timed section.
    lines={}
    for job in jobs:
        phrase=job['phrase']
        both=[m.text(phrase,job['seed'])for m in models]
        job['inputSHA']=[sha(x.encode('ascii')) for x in both]
        job['sameFullInput']=both[0]==both[1]
        lines[phrase]=both
    for m in (a,b):
        for j in range(3):
            example=jobs[j%len(jobs)]
            m.m.font.shape(m.m.text(example['phrase'],example['seed']),m.m.steps)
    for rep in range(repeats):
        for ordinal,job in enumerate(jobs):
            phrase=job['phrase']
            order=[0,1]if (ordinal+rep)%2==0 else [1,0]
            checksums=[None,None]
            for side in order:
                m=models[side];entry=(a,b)[side]
                line=lines[phrase][side]
                actual=m.font.shape(line,m.steps)
                job['nativeMs'][side].append(round(float(m.font.times[-1]),5))
                rgb=sha(m.palette[actual])
                checksums[side]=rgb
                if rep==0:
                    tokens,expected=list(m.sample(line))[-1]
                    verify(np.array_equal(actual,expected),entry.name+' native/reference mismatch '+phrase)
                    c=m.choices
                    label=entry.labels[c['label']]
                    mode=c['style']-entry.rows[label]['start']
                    states=[x-2*c['style']for x in c['states']]
                    job['info'].append((side,dict(subject=label,localSlot=mode,states=states,
                                                tokens=sha(tokens),pixels=rgb)))
                else:verify(job['info'][side]['pixels']==rgb,entry.name+' nondeterministic '+phrase)
            if rep==0:
                job['info']=[data for _,data in sorted(job['info'])]
                job['sameOutput']=checksums[0]==checksums[1]
                job['sameTokens']=job['info'][0]['tokens']==job['info'][1]['tokens']
        print(domain,'pass',rep+1,'/',repeats,'checked',len(jobs),'paired inputs',flush=True)
    def subset(rows):
        durations=[[v for j in rows for v in j['nativeMs'][side]] for side in (0,1)]
        return dict(pairs=len(rows),sameInput=sum(j['sameFullInput']for j in rows),
                    sameMeaning=sum(j['matchedParse']for j in rows),
                    sameRoute=sum(j['matchedRoute']for j in rows),
                    sameTokens=sum(j['sameTokens']for j in rows),samePixels=sum(j['sameOutput']for j in rows),
                    generalMs=ms(durations[0]),specialistMs=ms(durations[1]))
    summary={tag:subset([j for j in jobs if j['group']==tag])for tag in ('noun','active','probe')}
    summary['all']=subset(jobs)
    summary['sameParse']=subset([j for j in jobs if j['matchedParse']])
    summary['sameRoute']=subset([j for j in jobs if j['matchedRoute']])
    summary['unavailable']=skipped
    summary['changedOutputs']=[j['phrase']for j in jobs if not j['sameOutput']]
    summary['unexpectedDifferences']=[j['phrase']for j in jobs if j['matchedRoute'] and not j['sameOutput']]
    return summary,jobs


def run(args):
    out=ROOT/key(args.out)
    verify(out.parent==ROOT and not out.exists() and out.resolve()==out,'Use a fresh output name inside broad')
    verify(1<=args.repeats<=4,'Use 1–4 repetitions')
    begin=time.monotonic()
    entries={tag:Build(getattr(args,tag)) for tag in ('general','animals','scenes')}
    general=entries['general']
    summary=dict(builds={k:v.summary for k,v in entries.items()},domains={},repeats=args.repeats,
        methodology='HarfBuzz shaping only at final step, three warmups, alternating font order, same input per pair. Independent numerical reference checked on the first repetition. Timings exclude font loading, line construction, and pixel decoding.',
        hb=hb.version_string(),code=sha(Path(__file__)),reference=sha(Path(__file__).with_name('numerical.py')))
    union=set(entries['animals'].labels)|set(entries['scenes'].labels)
    summary['joint']=dict(specialistBytes=entries['animals'].built['bytes']+entries['scenes'].built['bytes'],
       labels=len(union),missingFromSpecialists=sorted(set(general.labels)-union),
       specialistExclusive=sorted(union-set(general.labels)),
       sharedBetweenSpecialists=sorted(set(entries['animals'].labels)&set(entries['scenes'].labels)))
    docs={};inputs={}
    for domain in ('animals','scenes'):
        b=entries[domain]
        table,rows=tables(general,b)
        spelling,grammar,checks=word_audit(general,b,domain,list(rows))
        print(domain,table['matchedSlots'],'common slots,',table['identicalSlots'],'equal,',
              table['changedRows'],'changed routes,',spelling['activeCuePairs'],'shared active cues',flush=True)
        summary['domains'][domain]=dict(table=table,parser=spelling)
        docs[domain]=dict(labels=rows,grammar=grammar)
        inputs[domain]=checks
    for b in entries.values():b.m=Iris(b.d,trace=False)
    for domain in ('animals','scenes'):
        result,jobs=native_tests(general,entries[domain],inputs[domain],args.repeats,domain)
        summary['domains'][domain]['native']=result
        docs[domain]['native']=jobs
        print(domain,result['all'],result['changedOutputs'],flush=True)
    for b in entries.values():
        verify(sha(b.d/'Latent.ttf')==b.built['font'] and sha(b.d/'wide-plan.json')==b.summary['planSHA'],
               'Model changed during run '+b.name)
    summary['elapsedSeconds']=round(time.monotonic()-begin,2)
    out.mkdir()
    summary['files']={}
    for name,obj in docs.items():
        f=out/(name+'.json')
        with f.open('xb')as dest:dest.write(encode(obj)+b'\n')
        summary['files'][name]=sha(f)
    with (out/'summary.json').open('x',encoding='utf8') as dest:json.dump(summary,dest,indent=1,allow_nan=False)
    print('Wrote',out,summary['elapsedSeconds'],'s',flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--general',default='harbor85-8')
    p.add_argument('--animals',default='animals8')
    p.add_argument('--scenes',default='scenes8b')
    p.add_argument('--out',default='retention8')
    p.add_argument('--repeats',type=int,default=2)
    with threadpool_limits(limits=1):run(p.parse_args())
