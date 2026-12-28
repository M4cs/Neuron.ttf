"""Local text-only audit of remaining domestic pet candidates from PD12M.
No downloader, network calls, image reads, training, or GPU use. Keep outputs private.
Run with Python 3.13, DuckDB 1.4.4 from the existing E-drive dependencies.
"""
from pathlib import Path
import argparse,collections,hashlib,json,os,re,sys,math,time
STORE=Path('E:/Glyphs/Neuron-Research')
ROOT=STORE/'pd12'
OUT=STORE/'portrait'/'pool'
META=ROOT/'catalog'
WORK=OUT/'tmp'
for env in ('TMP','TEMP'):os.environ[env]=str(WORK)
for lib in ('MKL','OMP','OPENBLAS'):os.environ[lib+'_NUM_THREADS']='1'
sys.dont_write_bytecode=True
sys.path.insert(0,str(STORE/'deps'))
VERSION='867988b01138799b89d3ffdd5b4f7e1455951f32'
LICENSE='https://creativecommons.org/publicdomain/zero/1.0/'
SOURCE='Wikimedia Commons'
PREFIX='https://pd12m.s3.us-west-2.amazonaws.com/images/'
URL=re.compile(re.escape(PREFIX)+r'[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}\.jpeg')
HEX=re.compile('[a-f0-9]{32}')
def read(p):return json.loads(p.read_bytes())
def lines(p):
    with p.open(encoding='utf8') as f:
        for line in f:
            if line.strip():yield json.loads(line)
def sha(data):return hashlib.sha256(data).hexdigest()
def save(name,value,*,array=False):
    p=OUT/name
    assert p.resolve().parent==OUT.resolve()
    f=p.with_suffix(p.suffix+'.part')
    with f.open('w',encoding='utf8',newline='\n') as stream:
        if array:
            for row in value:print(json.dumps(row,ensure_ascii=False,sort_keys=True),file=stream)
        else:print(json.dumps(value,ensure_ascii=False,sort_keys=True,indent=2),file=stream)
    os.replace(f,p)
    return sha(p.read_bytes())
def attempts():
    sources={}
    seen=set()
    for p in sorted((ROOT/'runs').glob('*/progress.jsonl')):
        items=list(lines(p));ids={r[1] for r in items}
        sources[p.parent.name]=dict(occurrences=len(items),unique=len(ids),statuses=dict(collections.Counter(r[0] for r in items)),digest=sha(p.read_bytes()))
        seen.update(ids)
    sm=read(ROOT/'smoke'/'metadata.json')
    sources['smoke']=dict(occurrences=len(sm),unique=len({r['record'] for r in sm}))
    seen.update(r['record'] for r in sm)
    cached={p.stem for p in (ROOT/'frames').glob('*/*.json') if HEX.fullmatch(p.stem)}
    sources['cached']=dict(unique=len(cached),extra=len(cached-seen))
    seen.update(cached)
    # All known train and test identities are in scope, independent of logs.
    for folder in ('ready','expanded','focused'):
        ids={r['record'] for r in read(ROOT/folder/'rows.json')}
        sources[folder]=dict(unique=len(ids),extra=len(ids-seen))
        seen.update(ids)
    assert all(HEX.fullmatch(k) for k in seen)
    return seen,sources
CAT=r'cat|cats|kitten|kittens|kitties|kitty|tabby|tabbies|calico|tuxedo cat|tomcat|maine coon|british shorthair|domestic shorthair|persian cat|ragdoll|bengal cat|siamese|sphynx|feline|kittens?|kitties|kittie|tom cat|housecat|house cat|russian blue cat|ragamuffin cat|devon rex|cornish rex|scottish fold|british longhair|norwegian forest cat|turkish angora|selkirk rex|egyptian mau|abyssinian cat|american shorthair|shorthaired cat|exotic shorthair|british short hair|maine-coon|persian kitten|manx cat|bengal kitten|birman cat|chartreux cat|munchkin cat'
DOG=r'dog|dogs|puppy|puppies|doggy|doggie|pup|pups|canine|retriever|labrador|husky|huskies|poodle|bulldog|beagle|german shepherd|australian shepherd|border collie|collie|spaniel|terrier|rottweiler|samoyed|chihuahua|dachshund|dalmatians?|pug|corgi|boxer dog|malamute|goldendoodle|labradoodle|shiba inu|golden retriever|pomeranian|mastiff|schnauzer|great dane|whippet|greyhound|doberman|bichon|malinois|cocker spaniel|shih tzu|papillon dog|maltese dog|bernese mountain dog|saint bernard|st bernard|akita inu|rottweiler|hound|pooch|doggies|doggy|dobermann|dalmatian|irish setter|english setter|gordon setter|bloodhound|basset|pit ?bull|pitbull|borzoi|boxer puppy|newfoundland dog|afghan hound|cockapoo|shar[ -]?pei|shiba|vizsla|weimaraner|sheepdog|wolfhound|cane corso|pembroke welsh corgi|komondor|belgian shepherd|welsh corgi|bullmastiff|basenji|keeshond|klee kai|westie|yorkie|lhasa apso|chow chow|irish setter|ridgeback|papillon puppy|bolognese dog|cavapoo|pomsky|bull terrier|alaskan malamute|shih[ -]?tzu|pekingese|coonhound|springer spaniel|german pointer|poodle mix|bichon frise|jack russell|yorkshire terrier|shorthaired pointer|great pyrenees|sighthound|lurcher|dalmatian puppy|dingo dog|havanese|bearded collie|beauceron|kelpie|saluki|airedale|doodle dog|cockapoo|bichon|cavalier king charles|foxhound|rottweiler puppy|australian cattle dog|old english sheepdog|chow-chow'
SEARCH=r'(?i)\b('+CAT+'|'+DOG+r')\b'
def scan():
    import _duckdb as duckdb
    seen,sources=attempts()
    info={Path(r['path']).name:r for r in read(ROOT/'index.json')}
    files=sorted(META.glob('pd12m.*.parquet'))
    assert len(files)==125
    start=time.monotonic();metadata=[];resolved=set();candidates=[]
    total=0
    with duckdb.connect(config={'threads':2,'memory_limit':'750MB','temp_directory':str(WORK),'autoinstall_known_extensions':False}) as db:
        db.execute('create temp table tried as select unnest(?) as id',[sorted(seen)])
        for j,path in enumerate(files):
            assert re.fullmatch(r'pd12m\.\d{3}\.parquet',path.name)
            rec=info[path.name]
            assert path.stat().st_size==rec['size'] and sha(path.read_bytes())==rec['lfs']['oid']
            q=db.execute("""select id,hash,url,caption,width,height from read_parquet(?)
                 where source=? and license=? and mime_type='image/jpeg' and starts_with(url,?)
                 and (id in (select id from tried) or regexp_matches(caption,?))""",
                 [str(path),SOURCE,LICENSE,PREFIX,SEARCH]).fetchall()
            for key,md5,url,caption,w,h in q:
                if key in seen:resolved.add(key)
                candidates.append(dict(record=key,md5=md5,url=url,caption=caption or '',width=w,height=h,source=SOURCE,license=LICENSE,metadata=path.name))
            rows=db.execute('select count(*) from read_parquet(?)',[str(path)]).fetchone()[0]
            total+=rows
            metadata.append(dict(file=path.name,sha256=rec['lfs']['oid'],count=rows))
            if (j+1)%25==0:print('Verified',j+1,'of',len(files),'shards / rows selected',len(candidates),flush=True)
    if seen!=resolved:raise RuntimeError(f'Unresolved attempts {len(seen-resolved)}. Refusing to count.')
    candidates.sort(key=lambda r:(r['metadata'],r['record']))
    out=save('source.jsonl',candidates,array=True)
    summary=dict(version=VERSION,source=SOURCE,license=LICENSE,duckdb=duckdb.__version__,threads=2,selection=SEARCH,
          inputCount=total,shards=metadata,sources=sources,records=len(candidates),resolved=len(resolved),
          digest=out,elapsed=time.monotonic()-start)
    save('scan.json',summary)
    print('Pinned rows',total,'previous IDs',len(seen),'selected',len(candidates),'elapsed',summary['elapsed'])

# Local legacy exclusions copied from varwild/labels.py, gather.py and priority.py.
PHOTO=re.compile("\\b(drawing|text|cartoon|painting|picture frame|sign|model|tapestry|poster|cartoon|map|illustration|sculpture|engraving|diagram|terracotta|pottery|ornamental|vase|toy|ceramic|logo|cartoons|embroidery|relief|sculpted|statues|black and white|artwork|woodcut|illustrated|print|graphic|logo|vintage illustration|watermark|cutout|depicts|mural|drawing|stamp|design|sketch|artistic|old photo|statue|screenshot|wooden frame|coin|characters?|figurine|tomb|hand painted|screen|pixel|postcard|toy|toy car|museum|stylized|white background|display|diorama|font|miniature|ornament|street art|exhibit|anime|people|child|children|girls?|boys?|woman|women|man|men|police|crowd|rider|workers?|passengers?|tourists?|pedestrians?|persons?|someone|family|babies|baby|couple|group of people|farmers?|soldiers?|face of|bodies|military|weapons?|nude|naked|blood|corpse|dead|surgery)\\b")
GATHER=re.compile("\\b(stock|puppet|figurine|terracotta|chocolate|stuffed|figurines|statues?|exhibit|map|tombstone|vase|memorial|carved|fictional|displayed|fog of war|hot dog|figurative|headstone|monument|framed|vintage|vessel from|collectible|plush|brand|number plate|license plate|factory|murals?|tapestry|shop|text|plastic|storybook|bench|signs?|satellite|motor racing|machine gun|sacred|diagram|soldier|logo|dolls?|mascot|trophy|mosaic|drawing|art|poster|weapon|studio lighting|document|watermark|army|fighter|military|blurry|black-and-white|army|snowmobile|blurry|bronze|bust|tank|blindfolded|ride|fantasy|cartoon|woodcut|sketch|painting|family)\\b")
DOG_RISK=re.compile("dog food|dog leash|leash|porcelain|figurine|hunting|hotdog|heraldic")
ANIMAL=re.compile("\\b(gravestone|ceramic|textile|display|drawing|doll|cage|shield|coat of arms|gun|profile picture|emblem)\\b")
EXTRA=re.compile("\\b(body part|skeleton|statue|pinned|relic|specimen|ruler|measurement|ornament|toy|doll|dead|textile|sculpture|logo|embroidery|stuffed|sick|artwork|advertisement|museum|video game|graffiti|explosion|mannequin|interior|tombstone|rescue|wreck|abandoned|old photograph|vintage photograph|drawing|billboard|model car|military|air force|warship|exhibit|carriage of a train|windshield|mural)\\b")
PLURAL=re.compile("\\b(cats|puppies|kittens|dogs|prarie|prairie dog|catfish|big cat|bobcat|animals?|several|two|three|four)\\b")
MAIN={k:re.compile(r'\b(?:'+v+r')\b',re.ASCII) for k,v in {'cat':CAT,'dog':DOG}.items()}
CORE={k:re.compile(r'\b(?:'+v+r')\b') for k,v in {'cat':r'cat|kitten|tabby','dog':r'dog|retriever|puppy|poodle|bulldog|husky|shepherd dog'}.items()}
NON_PET=re.compile(r"\b(?:cougar|leopard|lion|tiger|lynx|predator|jaguar|panther|mountain lion|fishing cat|leopard cat|wild ?cat|wild ?dog|bobcat|caracal|serval|ocelot|cheetah|sand cat|pallas|jungle cat|wolf|wolves|prairie|meerkat|seal|hyena|owl|lizard|snakes?|fish|donkey|pigeons?|fox|bear|horse|mouse|mice|rat|cats|dogs|puppies|kittens|pets|animals|rabbit|hamster|parrot|bird|fish|duck|geese|birds|farm animals|goat|cow|pig|rabbit|chicken|lioness|tigers|lions|leopards|cheetahs|monkey|kangaroo|squirrel|rodent|panda|otter|deer|sheep|leash|coyote|puppet|fur seal|hedgehog|mongoose|piglet)\b")
NOT_LIVE=re.compile(r"\b(?:skulls?|skin|skins|fossils?|tusk|bones?|teeth specimen|taxidermy|teeth of|close.up of (?:the )?(?:teeth|tooth)|fossilized|statues?|bronze|bronzes|marble|porcelain|plaster|ceramics?|wooden dog|wooden cat|wooden carving|figurines?|cutlery|painting|portraits? of (?:an? )?(?:man|woman)|fabric|embroidered|drawn|sculptures?|dissection|surgical|anatomical|print of|plaque|relic|museum|manuscript|badge|tapestries|vases?|canister|keepsake|painted|print|engraved|pottery|reproduction|costume|teddy|teddy bear|sticker|illustrations?|cat tower|dog house|doghouse|litter box|wool|wrapping|pillows? (?:featuring|depicting)|medallion|cartoons?|wildlife|cathedral|calico cloth|cat food|dog bed|dog collar|dog park sign|dog tag|dog show|stuffed|dolls?|stone carving|weathervane|badge|paper|papers|mannequin|hairless skin|grave|letter|scratch post|icons?|toy dog|digital art|trademark|dinosaur|ketchup|mustard|hot[ -]?dogs?|dog sled|stinkhorn|fungus|mushrooms?|dogwood|dog(?:[ -])?(?:violet|rose)|dog['’]?s?[ -]tooth|hound['’]?s?[ -]tongue|cat['’]?s?[ -]tail|(?:kitty|cat)[ -]litter|puppy chow|violet flower|dog fight|dogfight|hip hop|pumpkin|playing card|necklace|toys?|puppets?|canine tooth|bottle|ruler|silhouette|display case|foreshortening|reference sheet)\b")
HUMAN=re.compile(r"\b(?:hands?|arms?|legs of a person|gentleman|girls?|boys?|humans?|women|men|man|woman|female owner|male owner|owners?|human face|child|kid|kids|parent|clothed|actors?|lad(?:y|ies)|performer|models?|soldiers?|human|guards?|elders?|babies|infant|husband|mother|father|nude|skin|nudity|naked|breast|war|shotgun|violence|dog bite|injured|wound|scars?|nursing|cruelty|rescue|sad story|death|deceased|kill|killed|distress|bleed|emaciated|fight|fighting|scary|blood|weapon|firearm|hurt|injury|parasite|medical|necropsy|syringe|corpses?|human body|operation|surgery|veterinary|test tube|cadaver|slaughter|attack|attacking|stray pack)\b")
FRAGMENT=re.compile(r"\b(?:image|picture|photo|photograph) (?:is |was )?(?:taken )?(?:done )?(?:in )?black and white\b|\b(?:close[ -]?up|macro|detail) of (?:an? |the )?(?:\w+ ){0,6}(?:(?:cat|dog|puppy|kitten)['’]s (?:eye|nose|teeth|tongue|paw|ear|tail|fur|mouth)|(?:eye|nose|teeth|paw|ear|tail|tongue|fur|mouth) of)\b")
MULTI=re.compile(r"\b(?:couple|several|other (?:animals?|pets?)|both|trio|pack|herd|row of|group of|pair of|multiple|collection|litter of|next to another|accompanied by|another|many|five|six|seven|eight|nine|ten|felines|canines|poodles|labradors|retrievers|collies|huskies|greyhounds|hounds|terriers|bulldogs|pups|kitties|tabbies)\b")
BODY=re.compile(r"\b(?:sitting|standing|looking|seated|lounging|lying|laying|posing|watching|walking|resting|relaxing|perched|running|playful|playing|smiling|barking|staring|gazing|jumping|curled|sleeping|asleep|posing|snout|perking|tongue|ears?|eyes?|fluffy|whiskers?|fur|muzzle|grooming|yawning|paws?|face|head|collar|tail|nose|open mouth|panting|portrait|close[ -]?up)\b")
WEAK=re.compile(r'\b(?:sleeping|asleep|napping|yawning|closed eyes|eyes (?:are |tightly )?(?:closed|shut)|eyes (?:are )?half closed|eyes shut|head down|looking away|runs?|running|jumping|chasing|in the distance|behind (?:a |the )?(?:fence|cage|wall)|facing away|hiding|back of (?:a |the )?(?:cat|dog)|from behind|looking behind|back turned|sprinting|leaping|eating|climbing|in mid[ -]?air|digging|bending over|side view|side profile|blurr(?:y|ed) (?:cat|dog)|out of focus|rear view|grooming|licking|wearing a muzzle|through a metal fence|through the fence|head hidden|face hidden|half of its face|eye closed|than one dog)\b')
TIGHT=re.compile(r'\b(?:close[ -]?up|head[ -]?shot|portrait|face of|head of|face fills|filling the frame|front view|looking (?:right |directly |straight )?(?:at|into|towards?) (?:the )?(?:camera|lens|viewer|us)|facing (?:the )?(?:camera|viewer)|(?:staring|gazing) (?:directly |straight )?(?:into|at|towards?) (?:the )?(?:camera|viewer|lens)|looking straight ahead)\b')
SENSE=[re.compile(r'\b(?:'+expr+r')\b') for expr in ('eyes?|gaze','nose|snout|muzzle','tongue|mouth|lips','whiskers?|mustache','ears?','face|facial','head tilted|tilting its head|head turned|head held')]
VIEW=re.compile(r"\b(?:looking|looking up|gazing|staring|watching|peeking|face|head|smiling|curious|alert|panting|attentive)\b")
PREFIX_SKIP=re.compile(r"\b(?:background|held|holding|displayed|group|painting|backs? of|toy|sign|figurine|drawing|photo frame|statue|bust|ornament|hand|floor|building|car|park|bird|map|carriage|foreground|food|wall|house|yard|with a|with an|featuring|next to|logo|museum|puppet|street|city|box|shaped like|fabric|inscription|collection|paper|riding|sculpture|chair|couch|fence|field|dog house|costume|mural|statue|person|sepia|human|tree|grave)\b")
def norm(s):return re.sub('[^a-z]','',s.lower())
def normalized(s):return ' '.join(s.lower().strip().split())
def primary(s):
    hits={k:m for k,pat in MAIN.items() if (m:=pat.search(s))}
    if len(hits)!=1:return None
    return next(iter(hits))
def filter_text(r,k):
    s=normalized(r['caption'])
    if not s.startswith('the image shows '):return 'caption_format'
    a=s[16:]
    match=MAIN[k].search(a)
    if not match:return 'incidental'
    if match.start()>49 or PREFIX_SKIP.search(a[:match.start()]) or any(p in a[:match.start()] for p in (',',';','.')):return 'incidental'
    if HUMAN.search(s) or NOT_LIVE.search(s):return 'safety_or_art'
    if FRAGMENT.search(s):return 'fragment_or_monochrome'
    if NON_PET.search(s) or PLURAL.search(s) or MULTI.search(s):return 'multiple_or_wild'
    if re.search(r"\b(?:and|with|next to|beside) (?:a |an |another |the )?(?:\w+ ){0,3}(?:kitten|puppy|dog|cat)\b",a[match.end():]):return 'multiple_or_wild'
    if GATHER.search(s) or ANIMAL.search(s) or EXTRA.search(s) or (k=='dog' and DOG_RISK.search(s)):return 'legacy_exclusion'
    if not BODY.search(s):return 'no_live_detail'
    # Legacy gallery discarded all 'face of' and 'black and white' clauses.
    # Only count narrowly qualified live-animal exceptions in a separate stratum.
    reject=PHOTO.search(s)
    if reject:
        clean=s.replace('face of ','head of ')
        if 'black and white' in clean and not re.search(r'black and white (?:setting|scene|blanket|wall|room|striped shirt|background|carpet|sofa|portrait|photograph|picture|photo|image|print|picture of)',clean):
            clean=clean.replace('black and white','bicolor')
        if PHOTO.search(clean):return 'legacy_exclusion'
        return 'portrait_exception'
    return 'strict'
def quality(r):
    s=normalized(r['caption'])
    count=sum(bool(p.search(s)) for p in SENSE)
    if WEAK.search(s):return 'poor'
    if TIGHT.search(s):return 'direct'
    if count>=2:return 'features'
    if count==1 or VIEW.search(s):return 'possible'
    return 'unmarked'
def orient(r):
    w,h=r['width'],r['height']
    if not w or not h or w<=0 or h<=0 or w*h>21000000:return 'bad_area'
    if w>=430 and h>=285 and .94<w/h<2.08:return 'legacy'
    if max(w,h)>=430 and min(w,h)>=285 and 1/2.08<w/h<=.94:return 'portrait'
    if h>w and min(w,h)>=285 and 1/2.08<w/h:return 'square_small'
    if min(w,h)>=260 and max(w,h)>=384 and 1/2.08<w/h<2.08:return 'smaller'
    return 'too_small_or_wide'
def usable(r):
    return bool(HEX.fullmatch(r['record']) and HEX.fullmatch(r['md5']) and URL.fullmatch(r['url'])
              and r['source']==SOURCE and r['license']==LICENSE)


IGNORE=set('the image shows a an in on of and to there are by with it is its has as for at from that this'.split())
def tokens(r):return set(re.findall(r'[a-z]+',r['caption'].lower()))-IGNORE
def size(r):return tuple(sorted((r['width'],r['height'])))
def pair(a,b):
    a,b=a['_words'],b['_words']
    joint=len(a&b)
    return 5*joint>=3*max(1,len(a)+len(b)-joint)
def shortlist_rows(rows):
    selected=[]
    captions=set()
    sizes=collections.defaultdict(list)
    for r in rows:
        r['shortlisted']=False
        if r['policy']!='strict' or r['seenCaption'] or r['testTextSizeFlag'] or r['trainTextSizeFlag']:continue
        cap=norm(r['caption'])
        if cap in captions:continue
        doc=dict(r,_words=tokens(r))
        if any(pair(doc,v) for v in sizes[size(r)]):continue
        captions.add(cap)
        sizes[size(r)].append(doc)
        r['shortlisted']=True
        selected.append(r)
    assert all(r['shortlisted'] and not r['testCaption'] for r in selected)
    return selected
def group_checks(remaining,focused):
    """Low-cost warnings only. Calibration uses previous train group labels.
    No held labels, photos, authors or scores are used to rank new candidates.
    A close caption on a held source is an exclusion warning only.
    """
    def indexed(rs):
        d=collections.defaultdict(list)
        for r in rs:d[size(r)].append(dict(r,_words=tokens(r)))
        return d
    def check(rs,known=False):
        total=sameSize=positive=truePositive=0
        groups=collections.Counter()
        if known:groups.update(r['group'] for r in rs)
        total=sum(v*(v-1)//2 for v in groups.values())
        for same in indexed(rs).values():
            for i,a in enumerate(same):
                for b in same[:i]:
                    sameSize+=1
                    if not pair(a,b):continue
                    positive+=1
                    if known and a['group']==b['group']:truePositive+=1
        out=dict(items=len(rs),sizePairs=sameSize,similarPairs=positive)
        if known:
            out.update(linkedPairs=total,linkedSimilar=truePositive,
                precision=round(truePositive/max(positive,1),4),recall=round(truePositive/max(1,total),4),
                groups=len(groups),ownerReported=sum(bool(r['owner']) for r in rs),sessionReported=sum(bool(r['session']) for r in rs))
        return out
    splits={s:indexed([v for v in focused.values() if v['split']==s]) for s in ('train','test')}
    for r in remaining:
        doc=dict(r,_words=tokens(r))
        for s,d in splits.items():
            r[s+'TextSizeFlag']=any(pair(doc,f) for f in d[size(doc)])
    stats={}
    for k in PETS:
        old=[r for r in focused.values() if r['category']==k and r['split']=='train']
        fresh=typed(remaining,k)
        stats[k]=dict(previousTrain=check(old,True),candidate=check(fresh),
            similarToTrain=sum(v['trainTextSizeFlag'] for v in fresh),
            similarToTest=sum(v['testTextSizeFlag'] for v in fresh))
    return stats


def report(d):
    lines=['# Remaining domestic pet metadata',
        '',
        'Private, offline PD12M audit for eye-alignment planning. No new photographs were read or acquired. No model was fit.',
        '',
        f"Verified {d['inputs']:,} rows in 125 pinned local parquet shards. Only Wikimedia Commons records carrying the literal CC0 1.0 URL, JPEG type, approved PD12M bucket URL and valid metadata IDs enter the screen.",
        f"Previous runs, including failures and over-budget assignments, smoke records, cache names and earlier splits resolved to {d['attempts']:,} earlier IDs. Excluding their IDs, hashes and URLs leaves {d['fresh']:,} distinct records with a pet or breed term.",
        '',
        '| Species | Legacy size | Portrait size | Strict text | Exceptions | Strong cues | Any cues | Total | Shortlist |',
        '|---|---:|---:|---:|---:|---:|---:|---:|---:|']
    for k in PETS:
        z=d['bySpecies'][k]
        lines.append(f"| {k} | {z['geometry'].get('legacy',0)} | {z['geometry'].get('portrait',0)} | {z['policy'].get('strict',0)} | {z['policy'].get('portrait_exception',0)} | {z['strong']} | {z['anySignal']} | {z['total']} | {d['shortlist'][k]['total']} |")
    z=d['candidates']
    lines+=['',
        'Size and text columns overlap. Legacy size means at least 430 × 285 with width/height strictly between 0.94 and 2.08. Portrait mirrors the minimum dimensions and caps width/height at 0.94, strictly above 1/2.08. Both enforce the 21 MP maximum.',
        'Strict text applies legacy photo, safety and pet exclusions plus headline, competing subject, wild animal, artifact, fragment and eye-visibility exclusions. It allows more breed terms. Exceptions reinstate likely fur-color captions containing “black and white” or direct “face of” descriptions. Strong cues require close-up, portrait, direct gaze or two facial details. Any cues also allow one facial or gaze term. A full-body shot can qualify. Sleep, action and obstruction cues are excluded conservatively.',
        'Captions can misdescribe domestic animals and sizes. Dog violets, hound’s-tongue flowers, skulls, dog stinkhorn fungi, puppy chow and isolated eye photographs triggered the broad word search. Explicit filters remove those. Camera-facing pose and two visible eyes require visual confirmation. Search vocabulary is finite.',
        '',
        '## Source overlap',
        '',
        f"There are {z['total']} candidate IDs, {z['distinctCaptions']} normalized captions, {z['newCaps']} new captions and {z['reused']} records with previously attempted caption text. Of these, {z['resizedVsEarlier']} have dimensions unseen with that caption. Of {z['repeatedGroups']} repeated text groups among fresh candidates, {z['dimensionsVary']} contain multiple dimensions. Different dimensions can reflect resizes. IDs and hashes alone cannot establish new sessions.",
        f"Keeping at most two fresh records per caption leaves {z['max2']}. A single record per entirely new caption leaves {z['newCaps']}. The shortlist also requires strict text, excludes near matches to the earlier split and greedily retains a single representative among similar new records.",
        '',
        '| Species | Known train pairs linked / flagged | Recall against linked train pairs | New pairs flagged | Near train | Near test |',
        '|---|---:|---:|---:|---:|---:|']
    for k in PETS:
        n=d['neighbors'][k];v=n['previousTrain']
        lines.append(f"| {k} | {v['linkedSimilar']}/{v['similarPairs']} | {v['linkedSimilar']}/{v['linkedPairs']} | {n['candidate']['similarPairs']} | {n['similarToTrain']} | {n['similarToTest']} |")
    lines+=['',
        'Flags require identical sorted dimensions and ≥0.60 Jaccard similarity between caption word sets after removing common words. Precision and recall use all earlier within-species training pairs with known-author, session and similarity grouping. Low recall means an unflagged candidate provides weak evidence of independence. Test text supplies overlap warnings only. Earlier group counts can overmerge sources.',
        '',
        '## Potential incremental yield',
        '',
        '| Species | Earlier assigned | Eye-aligned | Groups | Matched assigned | Matched aligned | Full pool | With budget blocks removed | Portrait contribution | Shortlist |',
        '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    for k in PETS:
        c=d['calibration'][k]; a=c['attempted']; b=c['matched']; p=c['projections']
        lines.append(f"| {k} | {a['assigned']} | {a['usable']} | {a['groups']} | {b['assigned']} | {b['usable']} | {p['all']['stratifiedEstimate']:.1f} | {p['all']['fundedPooled']:.1f} | {p['portrait']['stratifiedEstimate']:.1f} | {p['shortlist']['stratifiedEstimate']:.1f} |")
    lines+=['',
        'Alignments come only from the manually marked train records with usable eye registration. A partially reviewed or over-budget row contributes no observed selection. For each species and evidence tier, the planning estimate multiplies candidate count by historical marked and usable selections per comparable assignment, with 20 pseudo-observations at the pooled species rate. The funded scenario pools across tiers and excludes budget-only statuses. Neither estimate measures independent source count or gives a confidence interval. Earlier crops, unreviewed rows, test quarantine and selection bias affect these values. Portrait orientation lacks a matched historical reference.',
        '',
        'Use the shortlist for a review pilot. Keep same-caption alternatives because some may come from different sessions. A defensible split needs source-byte and pixel duplicate checks, source license and EXIF conflict review, known photographer/session and visual similarity grouping against the frozen test, then independent visual confirmation of single live pets, face scale, landmarks and eye visibility. Metadata alone cannot establish enough independent examples for a large run.',
        '',
        '## Reproduction',
        '',
        'From varvista, run python -B labelpool.py --scan using Python 3.13 and local DuckDB 1.4.4. Omit --scan to reuse the checksummed index. Changes to earlier attempt logs invalidate the snapshot. All text records stay private under portrait/pool. The scan manifest pins shard digests, selection regex and earlier log digests. The audit JSON pins calibration inputs, code and both output manifests. No web access is required.']
    (OUT/'report.md').write_bytes(('\n'.join(lines)+'\n').encode())


PETS=('cat','dog')
POLICIES=('strict','portrait_exception')
GEOMETRY=('legacy','portrait')
TIERS=('direct','features','possible','unmarked')
def enrich(r):
    s=normalized(r['caption'])
    k=primary(s)
    policy=filter_text(r,k) if k else 'ambiguous_or_missing'
    return dict(r,tag=k,geometry=orient(r),policy=policy,tier=quality(r),
                term=('base' if CORE[k].search(s) else 'breed') if k else 'ambiguous')
def accepted(r):
    return r['policy'] in POLICIES and r['geometry'] in GEOMETRY and r['tier'] in TIERS
def count(rows,key):
    return dict(sorted(collections.Counter(str(r[key]) for r in rows).items()))
def tab(rows,keys):
    return {'/'.join(map(str,k)):v for k,v in sorted(collections.Counter(tuple(str(r[a]) for a in keys) for r in rows).items())}
def typed(rows,k):return [r for r in rows if r['tag']==k]
def take(rows,key,value):return [r for r in rows if r[key]==value]
def compact(rows):
    caps=collections.defaultdict(list)
    for r in rows:caps[norm(r['caption'])].append(r)
    return dict(total=len(rows),geometry=count(rows,'geometry'),policy=count(rows,'policy'),tier=count(rows,'tier'),
          term=count(rows,'term'),byGeometry=tab(rows,['geometry','policy','tier']),
          strong=sum(r['tier'] in TIERS[:2] for r in rows),
          anySignal=sum(r['tier'] in TIERS[:3] for r in rows),
          distinctCaptions=len(caps),repeatedGroups=sum(len(v)>1 for v in caps.values()),
          maxSiblings=max([0]+[len(v) for v in caps.values()]),
          dimensionsVary=sum(len({(r['width'],r['height']) for r in v})>1 for v in caps.values()),
          newCaps=len({norm(r['caption']) for r in rows if not r['seenCaption']}),
          reused=sum(r['seenCaption'] for r in rows),
          resizedVsEarlier=sum(r['seenCaption'] and not r['seenGeometryCaption'] for r in rows),
          reusedTest=sum(r['testCaption'] for r in rows),
          max1=sum(min(1,len(v)) for v in caps.values()),max2=sum(min(2,len(v)) for v in caps.values()))
def work_order(r):
    return (TIERS.index(r['tier']),POLICIES.index(r['policy']),r['seenCaption'],
            -int(r['geometry']=='portrait'),int(r['width']*r['height']/2.5e6),sha((r['record']+'-caption-pool-v1').encode()))
def attempts_by_label():
    candidates=collections.defaultdict(set)
    for p in sorted((ROOT/'runs').glob('*/progress.jsonl')):
        for status,record,tag,*_ in lines(p):
            if tag in PETS:candidates[(tag,record)].add(status)
    assert len({record for tag,record in candidates})==len(candidates)
    return candidates
def calibrate(previous,remaining,focused):
    # Existing TRAIN labels only. Avoid reading any held pictures, judgments or scores.
    tags=attempts_by_label()
    order=read(OUT.parent/'order.json')
    study=read(OUT.parent/'study'/'inputs.json')['inputs']
    assert all(order[t['category']][t['index']]==t['source'] for t in study)
    assert all(focused[i]['split']=='train' and focused[i]['category']==k for k in PETS for i in order[k])
    assert all(focused[t['source']]['group']==t['group'] for t in study)
    keep=set(t['source'] for t in study if t['usable'])
    prior={r['record']:r for r in previous}
    plans={}
    for k in PETS:
        attempted={i for cat,i in tags if cat==k}
        old=[prior[i] for i in sorted(attempted)]
        received={i for i in attempted if tags[k,i].intersection(('ok','cached'))}
        funded={i for i in attempted if tags[k,i]-{'budget'}}
        ordered=set(order[k])
        assert ordered<=received
        def outcomes(rs):
            rr={r['record'] for r in rs}
            held=keep&rr
            return dict(assigned=len(rr),funded=len(rr&funded),received=len(received&rr),train=len(ordered&rr),marked=sum(t['source'] in rr for t in study),
                        usable=len(held),groups=len({focused[i]['group'] for i in held}))
        fresh=typed(remaining,k)
        comparable=[r for r in old if r['tag']==k and accepted(r)]
        # Historical conversion by caption evidence. Manual alignment did not exhaust every
        # untouched row. These are observed selections from a pipeline, not classifiers.
        overall=outcomes(comparable)
        p=overall['usable']/max(1,overall['assigned'])
        pf=overall['usable']/max(1,overall['funded'])
        def estimate(rs):
            tiers={}
            def rate(t):
                ref=outcomes(take(comparable,'tier',t))
                # 20 pseudo-observations at pooled historical rate, temper sparse cells.
                fr=(ref['usable']+20*p)/(ref['assigned']+20)
                n=len(take(rs,'tier',t))
                tiers[t]=dict(reference=ref,candidates=n,rate=round(fr,4),projected=round(fr*n,2))
                return fr*n
            projection=sum(map(rate,TIERS))
            return dict(n=len(rs),fundedPooled=round(len(rs)*pf,2),pooledEstimate=round(len(rs)*p,2),stratifiedEstimate=round(projection,2),detail=tiers)
        plans[k]=dict(attempted=outcomes(old),matched=overall,unmatched=outcomes([r for r in old if r not in comparable]),
            orderSize=len(ordered),lastMarked=max(t['index'] for t in study if t['category']==k),
            projections={name:estimate(rs) for name,rs in [
                ('all',fresh),('shortlist',[r for r in fresh if r['shortlisted']]),('strong',[r for r in fresh if r['tier'] in TIERS[:2]]),
                ('signal',[r for r in fresh if r['tier'] in TIERS[:3]]),
                ('strict',take(fresh,'policy','strict')),('portrait',take(fresh,'geometry','portrait')),
                ('noTestCaption',[r for r in fresh if not r['testCaption']]),('firstNew',[r for r in fresh if r['rank']==1 and not r['seenCaption']])]})
    return plans

def audit():
    scaninfo=read(OUT/'scan.json')
    assert scaninfo['version']==VERSION and scaninfo['selection']==SEARCH
    assert sha((OUT/'source.jsonl').read_bytes())==scaninfo['digest']
    attempted,sources=attempts()
    assert len(attempted)==scaninfo['resolved'] and sources==scaninfo['sources']
    rs=list(lines(OUT/'source.jsonl'))
    older=[r for r in rs if r['record'] in attempted]
    assert {r['record'] for r in older}==attempted
    md5={r['md5'] for r in older}
    urls={r['url'] for r in older}
    oldcaps={norm(r['caption']) for r in older}
    geocaps={(norm(r['caption']),r['width'],r['height']) for r in older}
    focused={r['record']:r for r in read(ROOT/'focused'/'rows.json')}
    testcaps={norm(r['caption']) for r in focused.values() if r['split']=='test'}
    seen_ids=set();seen_md5=set();seen_urls=set()
    exclusions=collections.Counter()
    remaining=[]
    for r in sorted(rs,key=lambda r:(r['metadata'],r['record'])):
        if r['record'] in attempted:exclusions['attemptedId']+=1;continue
        if r['md5'] in md5 or r['url'] in urls:exclusions['repeatedAttempt']+=1;continue
        if not usable(r):exclusions['provenance']+=1;continue
        if r['record'] in seen_ids or r['md5'] in seen_md5 or r['url'] in seen_urls:exclusions['duplicate']+=1;continue
        seen_ids.add(r['record']);seen_md5.add(r['md5']);seen_urls.add(r['url'])
        t=norm(r['caption'])
        remaining.append(dict(enrich(r),seenCaption=t in oldcaps,testCaption=t in testcaps,seenGeometryCaption=(t,r['width'],r['height']) in geocaps))
    rows=sorted((r for r in remaining if accepted(r)),key=work_order)
    caps=collections.Counter()
    for r in rows:
        t=norm(r['caption']);caps[t]+=1;r['rank']=caps[t]
    assert not {r['record'] for r in rows}&attempted and not {r['md5'] for r in rows}&md5 and not {r['url'] for r in rows}&urls
    prior=[enrich(r) for r in older]
    neighbors=group_checks(rows,focused)
    shortlist=shortlist_rows(rows)
    output=dict(inputs=scaninfo['inputCount'],attempts=len(attempted),raw=len(rs),fresh=len(remaining),
        neighbors=neighbors,priorDigests=len(md5),priorUrls=len(urls),excluded=dict(exclusions),byTag=count(remaining,'tag'),byPolicy=count(remaining,'policy'),
        geometry=tab([r for r in remaining if r['policy'] in POLICIES],['tag','geometry','tier']),
        candidates=compact(rows),
        shortlist={k:compact(typed(shortlist,k)) for k in PETS},
        shortlistDigest=save('shortlist.jsonl',shortlist,array=True),bySpecies={k:compact(typed(rows,k)) for k in PETS},
        strict={k:compact(take(typed(rows,k),'policy','strict')) for k in PETS},
        calibration=calibrate(prior,rows,focused),
        evidence={str(p.relative_to(STORE)):sha(p.read_bytes()) for p in [OUT/'scan.json',ROOT/'focused'/'rows.json',OUT.parent/'study'/'inputs.json',OUT.parent/'order.json']},
        code=sha(Path(__file__).read_bytes()),output=save('candidates.jsonl',rows,array=True))
    save('audit.json',output)
    report(output)
    for k in PETS:
        a=output['bySpecies'][k]; b=output['calibration'][k]
        print(k,a['total'],a['geometry'],a['tier'],a['policy'],a['reused'],a['reusedTest'],a['newCaps'])
        print(k,b['attempted'],b['matched'],{s:p['stratifiedEstimate'] for s,p in b['projections'].items()})
    print('Eligible',len(rows),'of',len(remaining),'earlier and duplicate exclusions',dict(exclusions))
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scan',action='store_true',help='verify and re-index all 125 pinned local shards first')
    args=parser.parse_args()
    WORK.mkdir(exist_ok=True,parents=True)
    if args.scan:scan()
    audit()
