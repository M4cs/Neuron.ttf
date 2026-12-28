"""Inventory one literal per object/scene in the original TTF and sweep lexical entries."""
from actual import *
from collections import defaultdict,Counter
import csv,subprocess
def labels(m):
    v=m.v;preferred=defaultdict(list)
    for word,(code,rank) in v['words'].items():
        if code[0] in 'os':preferred[code].append((rank,len(word),word))
    for kind,terms in [('o',v['objects']),('s',v['scenes'])]:
        for i,q in enumerate(terms):
            key=kind+str(i);rank,_,word=min(preferred[key])
            yield key,i+1,q,word,rank,len(preferred[key])
def stage(m,word):
    b=text_buffer(index(word,0)+'|');hold=[]
    def capture(msg):
        if msg.startswith('end lookup 1065 '):
            hold.append(m.numbers([g.codepoint for g in b.glyph_infos[:15]]))
        return True
    b.set_message_func(capture)
    hb.shape(m.font,b)
    assert len(hold)==1
    return hold[0]
def catalog(tier):
    m=Release(tier)
    rr=[]
    for key,i,q,word,rank,count in labels(m):
        z=stage(m,word)
        col=3 if key[0]=='o' else 11
        rr.append(dict(code=key,index=i,name=q,literal=word,rank=rank,spelling_count=count,
               selected=z[col],match=z[col]==i,tagged=word.startswith(('icon ','scene '))))
    dest=target(tier)
    with (dest/'catalog.csv').open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rr[0],lineterminator='\n');w.writeheader();w.writerows(rr)
    print(tier,len(rr),sum(q['match'] for q in rr),[q for q in rr if not q['match']][:2])
def sweep(source):
    # All standalone English object and scene entries, distinct from the
    # joined-caption tests in capture.py. An alias is not a new concept.
    m=Release('xl',False)
    counts=defaultdict(Counter);fail=[]
    for word,(code,rank) in m.v[source].items():
        kind=code[0]
        if kind not in 'os':continue
        idx=int(code[1:])+1
        rule=m.parse(word)
        selected=rule[3 if kind=='o' else 11]
        bucket='matched' if idx==selected else 'empty' if selected==0 else 'other'
        counts[kind][bucket]+=1;counts[kind+'_'+str(rank)][bucket]+=1
        if bucket!='matched':fail.append(dict(word=word,code=code,selected=selected,rank=rank))
    save(ROOT/(source+'-sweep.json'),dict(source=source,counts=dict(counts),exceptions=len(fail),examples=fail[:40],
          all_exceptions=digest(b''.join(line(z) for z in fail))))
    print(source,dict(counts),flush=True)
def main():
    scripts=[]
    for k in [*TIER,'words','fallback']:
        with (ROOT/'out'/('catalog-'+k+'.log')).open('wb') as f:
            scripts.append(subprocess.Popen([sys.executable,'-B',str(ROOT/'catalog.py'),k],stdout=f,stderr=f,
                creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0)))
    assert [p.wait() for p in scripts]==[0]*len(scripts)
    assert len({sha(target(k)/'catalog.csv') for k in TIER})==1
    print('All catalogs agree')
if __name__=='__main__':
    if len(sys.argv)==1:main()
    elif sys.argv[1] in TIER:catalog(sys.argv[1])
    else:sweep(sys.argv[1])
