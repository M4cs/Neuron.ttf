"""Verified training-only reader. Hash known public CC0 photos while streaming;
only store small, EXIF-stripped training data and a reproducible source manifest.
"""
from pathlib import Path
import hashlib,json,io,time,sys,os,threading,re,requests,collections,shutil,argparse
from PIL import Image,ImageOps,ImageFile
from concurrent.futures import ThreadPoolExecutor
ImageFile.LOAD_TRUNCATED_IMAGES=False
ROOT=Path(os.environ.get('NEURON_STORE','E:/Glyphs/Neuron-Research'))/'pd12'
VERSION='867988b01138799b89d3ffdd5b4f7e1455951f32'
LICENSE='https://creativecommons.org/publicdomain/zero/1.0/'
LABELS='panda cat dog bird butterfly train car airplane ship waterfall mountain forest beach sunset'.split()
ALLOWED='https://pd12m.s3.us-west-2.amazonaws.com/images/'
sha=lambda v:hashlib.sha256(v).hexdigest()
def read(p):return json.loads(p.read_bytes())
def put(p,o):p.write_text(json.dumps(o,ensure_ascii=False,indent=1)+'\n','utf8',newline='\n')
def load(p):
    if not p.exists():return []
    return [json.loads(s) for s in p.read_text('utf8').splitlines() if s]
def quality(r):
    # Large enough for a 384-wide crop, prefer medium resolutions to conserve bandwidth.
    w,h=r['width'],r['height']
    if w<430 or h<285 or not .94<w/h<2.08:return False
    a=r['caption'].lower()
    k=r['tag']
    if re.search(r'\b(stock|puppet|figurine|terracotta|chocolate|stuffed|figurines|statues?|exhibit|map|tombstone|vase|memorial|carved|fictional|displayed|fog of war|hot dog|figurative|headstone|monument|framed|vintage|vessel from|collectible|plush|brand|number plate|license plate|factory|murals?|tapestry|shop|text|plastic|storybook|bench|signs?|satellite|motor racing|machine gun|sacred|diagram|soldier|logo|dolls?|mascot|trophy|mosaic|drawing|art|poster|weapon|studio lighting|document|watermark|army|fighter|military|blurry|black-and-white|army|snowmobile|blurry|bronze|bust|tank|blindfolded|ride|fantasy|cartoon|woodcut|sketch|painting|family)\b',a):return False
    if k=='panda' and not re.search(r'red pandas?',a):return False
    if k=='plane' and 'plane' not in a:return False
    if k=='dog' and re.search('dog food|dog leash|leash|porcelain|figurine|hunting|hotdog|heraldic',a):return False
    if k=='bird' and re.search('eye view|aerial|birds eye|sculpt|motif|carv',a):return False
    if k=='butterfly' and re.search('bush|orchid|magnet|valve|diagram',a):return False
    if k=='car' and re.search(r'cars\b|cable|traffic|crash|rear end|dashboard|interior|showroom|wreck|van\b',a):return False
    if k=='mountain' and re.search('cable car|signpost|highway|railway|building|hut|hotel|church|monastery',a):return False
    if k=='forest' and re.search('lodge|house|building|waterfall|monument|truck|bridge|parking lot',a):return False
    if k=='airplane' and re.search('exhaust|wreck|museum|airshow|drawing|air combat|jet engine|wing of|pilot|inside|cockpit|plane window|plane crash',a):return False
    if k=='ship' and re.search('grave|rocket|model|space|submarine|wreck|canoe|kayak|statue',a):return False
    if k=='sunset' and re.search('sunset colors|plant|close up|flowers|sculpture',a):return False
    if k in ('cat','dog','bird','panda') and re.search(r'\b(gravestone|ceramic|textile|display|drawing|doll|cage|shield|coat of arms|gun|profile picture|emblem)\b',a):return False
    return True
def plan(source):
    rows=load(ROOT/(source+'.jsonl'))
    classes={k:[] for k in LABELS}
    seen=set()
    for r in rows:
        if r['tag'] not in classes or r['record'] in seen or not quality(r):continue
        assert r['source']=='Wikimedia Commons' and r['license']==LICENSE and re.fullmatch(r'[0-9a-f]{32}',r['record'])
        seen.add(r['record']);classes[r['tag']].append(r)
    # Ties are reproducibly scrambled before priority. Do not cherry-pick evaluation.
    for k,items in classes.items():
        items.sort(key=lambda r:(int(r['width']*r['height']/2.5e6),sha((r['record']+'-batch-A').encode())))
    return classes
def clean(s):
    return ' '.join(str(s or '').lower().strip().split())
def source_flags(im):
    try:
        d=im.getexif()
        a=clean(d.get(315))
        if a in {'','unknown','anonymous','unavailable','none','n/a','creator','artist','camera','author','unspecified','digital camera','copyright','photo'}:a=''
        copy=clean(d.get(33432))
        conflict=bool(re.search(r'all rights reserved|no derivatives|non.commercial|cc.by.sa|used with permission|not for publication',copy))
        date=clean(d.get(306))[:10]
        if 34665 in d:date=clean(d.get_ifd(34665).get(36867,date))[:10]
        camera=clean(d.get(272))
        source=sha(('source-v1/'+a).encode()) if a else None
        session=sha(('session-v1/'+camera+'/'+date).encode()) if camera and re.fullmatch(r'(?:19|20)\d\d[:\-]\d\d[:\-]\d\d',date) else None
        return source,session,conflict
    except (ValueError,TypeError,KeyError,OSError,IndexError):
        return None,None,False
def prefix(r):return ROOT/'frames'/r['tag']/r['record']
thread=threading.local()
class Budget:
    def __init__(self,limit):
        self.bytes=0;self.limit=int(limit);self.lock=threading.Lock()
    def reserve(self,amt):
        with self.lock:
            if self.bytes+amt>self.limit:return False
            self.bytes+=amt;return True
def fetch(r,budget,limit):
    assert r['source']=='Wikimedia Commons' and r['license']==LICENSE
    url=r['url']
    assert url.startswith(ALLOWED) and re.fullmatch(r'[a-f0-9-]{36}\.jpeg?',url[len(ALLOWED):])
    assert re.fullmatch('[a-f0-9]{32}',r['record']) and r['tag'] in LABELS
    p=prefix(r)
    if p.with_suffix('.json').exists() and p.with_suffix('.rgb').exists():
        info=read(p.with_suffix('.json'))
        if sha(p.with_suffix('.rgb').read_bytes())==info['resized']:return 'cached',info
    if not hasattr(thread,'s'):
        thread.s=requests.Session()
        thread.s.headers.update({'User-Agent':'NeuronResearch/1.0 (small CC0 machine-learning sample via PD12M)'})
    try:
        with thread.s.get(url,stream=True,timeout=(12,35),allow_redirects=False) as f:
            if f.status_code!=200:return 'http'+str(f.status_code),r
            size=int(f.headers.get('content-length',0))
            if size<=0 or size>limit:return 'size',r
            if not budget.reserve(size):return 'budget',r
            b=f.raw.read(size)
        if len(b)!=size:return 'truncated',r
        if hashlib.md5(b,usedforsecurity=False).hexdigest()!=r['md5']:return 'hash',r
        with Image.open(io.BytesIO(b)) as im:
            if im.format!='JPEG' or im.size!=(r['width'],r['height']):return 'geometry',r
            owner,session,conflict=source_flags(im)
            if conflict:return 'rights',r
            im.draft('RGB',(650,490))
            view=ImageOps.exif_transpose(im).convert('RGB')
            low=ImageOps.fit(view,(192,128),method=Image.Resampling.LANCZOS)
            mid=ImageOps.fit(view,(384,256),method=Image.Resampling.LANCZOS)
            raw=low.tobytes();fine=mid.tobytes()
            p.with_suffix('.rgb').write_bytes(raw);p.with_suffix('.hi').write_bytes(fine)
            row={**r,'bytes':len(b),'sha256':sha(b),'resized':sha(raw),'large':sha(fine),'owner':owner,'session':session}
            put(p.with_suffix('.json'),row)
            return 'ok',row
    except (OSError,ValueError,requests.RequestException,Image.DecompressionBombError) as e:return type(e).__name__,r
def run(source,trial,goal,gb,workers,cap,selection):
    c=plan(source)
    print('Candidates',{k:len(v) for k,v in c.items()},flush=True)
    if goal<=0:return
    assert re.fullmatch('[a-z0-9-]+',trial)
    if selection:
        custom=json.loads(selection)
        assert set(custom)<=set(LABELS)
        limits={k:custom.get(k,0) for k in LABELS}
    else:limits={k:goal for k in LABELS}
    assigned=[]
    for i in range(max(limits.values())):
        for k in LABELS:
            if i<limits[k] and i<len(c[k]):assigned.append(c[k][i])
    d=ROOT/'runs'/trial;d.mkdir(parents=True,exist_ok=True)
    for k in LABELS:(ROOT/'frames'/k).mkdir(parents=True,exist_ok=True)
    cfg=dict(sourceVersion=VERSION,metadata=source,goals=limits,trial=trial,items=len(assigned),cap=cap,totalBudgetGB=gb,ids=sha(' '.join(r['record'] for r in assigned).encode()))
    if (d/'config.json').exists():assert read(d/'config.json')==cfg
    put(d/'config.json',cfg)
    start=time.perf_counter()
    budget=Budget(gb*1e9)
    counts=collections.Counter()
    accepted=collections.Counter()
    with ThreadPoolExecutor(workers) as pool,(d/'progress.jsonl').open('a',encoding='utf8') as f:
        def job(r):return fetch(r,budget,int(cap*1e6))
        for index,(result,r) in enumerate(pool.map(job,assigned)):
            counts[result]+=1
            if result in ('ok','cached'):accepted[r['tag']]+=1
            f.write(json.dumps([result,r['record'],r['tag']])+'\n')
            if (index+1)%50==0 or index+1==len(assigned):
                f.flush()
                stats=dict(processed=index+1,total=len(assigned),accepted=dict(accepted),status=dict(counts),download=budget.bytes,elapsed=round(time.perf_counter()-start,2))
                put(d/'report.json',stats)
                print(index+1,'/',len(assigned),counts,'MB',round(budget.bytes/1.e6),stats['elapsed'],'s',flush=True)
                if shutil.disk_usage(ROOT).free<30*1024**3:budget.limit=0
    print('Total accepted',dict(accepted),flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('source');ap.add_argument('trial');ap.add_argument('--goal',type=int,default=0);ap.add_argument('--workers',type=int,default=5)
    ap.add_argument('--cap',type=float,default=13.5);ap.add_argument('--gb',type=float,default=.9);ap.add_argument('--selection',default=None)
    run(**vars(ap.parse_args()))
