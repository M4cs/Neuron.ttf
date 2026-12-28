"""Private Commons CC0 intake for the broader photographic teacher, never part of a font."""
from pathlib import Path
import sys,os,hashlib,json,collections,re,shutil,argparse
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'varwild'))
import gather as g
STORE=g.ROOT.parent
META=STORE/'pd12'
EXTEND='bear bicycle bridge castle deer elephant fish fox horse lake lighthouse lion motorcycle tiger'.split()
BAD=re.compile(r"\b(person|humans?|people|man|woman|children|human|skin|bathing|naked|portraits?|body parts?|soldiers?|child|hands?|nude|cartoon|porn|nudity|paintings?|artwork|religious|sculptures?|statues?|animation|brand|drawing|art|toy|poster|weapon|display|taxidermy|graphics|signpost|dead|text|artificial|logo|model|taxidermied|advertisement|sculpture|museum|carved|figurines?|painted|handmade|cut out|statues?|emblem|logos?|pattern|exhibition|nightclub|memorial|trophy|stadium|team|festival|fish market|fried|seafood|dinner|grocery|plate|dried|food|catch|caught|cook|bones?|fossil|skeleton|stuffed|necklace|facade of|photograph of|skull|internet|doll|horse drawn|fish tank store|fish and chips|aquarium shop|printed|teddy|zodiac|toy|carousel|sandcastle|sand castle|hot air balloon|chess|fortress wall|dolphin show|gate of|poster|made of|bicycle rack|bike rack|tiger lily|tiger moth|tiger beetle|lion dance|sea lion|elephant seal|fish eye|bear market|fox squirrel|flying fox|tiger swallowtail|lion fish|lionfish|bridge of a|horse race|elephant ear|motorcycle club|ride|riding|nightstand|placards?|masks?|tattoo|bottle|vase)\b")
def base():
    p=META/'commons.jsonl'
    assert g.sha(p.read_bytes())=='034283223688b8ef7c20bd5ac74421bf9ef2d04f90e5e9916db6b578c0692b8e'
    return g.load(p),EXTEND
def curate(rows,tags):
    out={k:[] for k in tags}
    used=set()
    for r in rows:
        k=r['tag']
        if k not in out:continue
        assert r['source']=='Wikimedia Commons' and r['license']==g.LICENSE
        s=r['caption'].lower().replace('-',' ')
        if not g.quality(r) or BAD.search(s) or not 1.04<=r['width']/r['height']<=1.96:continue
        if k=='bridge' and re.search(r'\b(engine|overpass sign|viaduct sign|ship|station|highway sign|plaque)\b',s):continue
        if k in {'fish','bear','elephant','tiger','fox','lion','horse','deer'} and re.search(r'\b(shops?|cooking|coins?|logos?|on a table|stone|golden statue|exhibition|wooden|carving|relief|caged|taxidermy|plaque|plate|museum|tiles?)\b',s):continue
        if r['md5'] in used:continue
        used.add(r['md5'])
        out[k].append(r)
    for k,items in out.items():
        items.sort(key=lambda r:(int(r['width']*r['height']/1.6e6),g.sha((r['record']+'-spread-1').encode())))
    return out
def run(args):
    if args.extra:
        from wide_catalog import extra
        rows,tags=extra()
    else:rows,tags=base()
    c=curate(rows,tags)
    print('Pool', {k:len(v) for k,v in c.items()},flush=True)
    if not args.count:return
    assert 1<=args.count<=480 and 1<=args.workers<=8 and 0<args.gb<=4.5
    suffix='extra' if args.extra else 'base'
    d=STORE/'broad'/suffix
    assert d.resolve()==d and shutil.disk_usage(STORE).free>15*2**30
    d.mkdir(parents=True,exist_ok=True)
    p=d/'selection.jsonl'
    payload=''.join(json.dumps(r,ensure_ascii=False)+'\n' for k in tags for r in c[k][:args.count]).encode('utf8')
    p=d/f'selection-{args.count}.jsonl'
    if p.exists():assert p.read_bytes()==payload
    else:p.write_bytes(payload)
    shutil.copyfile(META/'CDLA-Permissive-2.0.txt',d/'LICENSE-Metadata.txt')
    # Use the project's streaming fetcher. Reject redirects, digest/geometry mismatches,
    # conflicting embedded rights and too-large files. Cache only two RGB grids per record.
    g.ROOT=d;g.LABELS=tags
    tag=f'wide-{args.count}'
    g.run(p.stem,tag,args.count,args.gb,args.workers,1.65,None)
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--count',type=int,default=0)
    cli.add_argument('--extra',action='store_true')
    cli.add_argument('--gb',type=float,default=2.8)
    cli.add_argument('--workers',type=int,default=6)
    run(cli.parse_args())
