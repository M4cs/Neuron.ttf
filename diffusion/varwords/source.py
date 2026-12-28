"""Read-only vocabulary and noun-sense evidence for Vardrive-era Unified."""
import os,json,re,hashlib,zipfile,collections
from pathlib import Path
HOME=Path(__file__).resolve().parent
DATA=HOME.parent
VOC=Path(os.environ.get('LEGACY_DIFFUSION',Path.home()/'glyphs/Neuron.ttf/diffusion'))/'hd/out/vocab.json'
ROWS=DATA/'legacyteacher/out/rows.jsonl'
LEX=DATA/'legacycoverage/lexical.jsonl'
WN=DATA/'atlas/data/wordnet.zip'
QA=HOME/'qa.json'
def lines(p):return [json.loads(x) for x in p.read_bytes().splitlines()]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):
    (HOME/p).write_bytes((json.dumps(v,ensure_ascii=True,indent=1,allow_nan=False)+'\n').encode())
def line(v):return (json.dumps(v,ensure_ascii=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def stream(p,r):
    with (HOME/p).open('wb') as out:
        for v in r:out.write(line(v))
files={k:digest(v) for k,v in dict(vocab=VOC,rows=ROWS,lexical=LEX,wordnet=WN,qa=QA).items()}
if __name__=='__main__' and not (HOME/'freeze.json').exists():write('freeze.json',files)
assert files==json.loads((HOME/'freeze.json').read_bytes())
rows=lines(ROWS)
old=json.loads(VOC.read_bytes())
approved={w:r['id'] for r in rows for w in r['spellings']}
ids={'o'+str(r['sourceId']-1):r['id'] for r in rows}
byname={r['name']:r['id'] for r in rows}
assert list(range(1091))==[r['id'] for r in rows]
assert len(approved)==1166 and len(ids)==len(byname)==1091
assert all(old['objects'][r['sourceId']-1]==r['name'] for r in rows)
candidates={w:(ids[label],rank) for w,(label,rank) in old['words'].items() if label in ids}
observed=collections.defaultdict(set)
for rec in lines(LEX):
    for item in rec['matched']:
        if item.get('value') in byname:observed[item['text']].add(byname[item['value']])
class Nouns:
    """Preserve synset, primary sense and simple parent edges. Never read glosses."""
    def __init__(self):
        self.first={};self.names={};self.parents={};self.dom={};self.latin=set()
        def normalize(s):return s.replace('_',' ').replace('-',' ').lower()
        with zipfile.ZipFile(WN) as f:
            for row in f.read('wordnet/index.noun').decode('ascii').splitlines():
                if not row or row[0]==' ':continue
                z=row.split()
                name=normalize(z[0])
                self.first.setdefault(name,int(z[-int(z[2])]))
            self.exc={l.split()[0].replace('_',' '):normalize(l.split()[1]) for l in f.read('wordnet/noun.exc').decode('ascii').splitlines() if len(l.split())>1}
            for row in f.read('wordnet/data.noun').decode('ascii').splitlines():
                if not row or row[0]==' ':continue
                z=row.split('|',1)[0].split();n=int(z[0]);lex=int(z[1]);m=int(z[3],16);b=4+2*m
                terms=z[4:b:2];self.names[n]=tuple(normalize(t) for t in terms)
                self.parents[n]=[int(z[k+1]) for k in range(b+1,b+1+4*int(z[b]),4) if z[k]=='@']
                self.dom[n]=lex
                for t in terms:
                    if lex in [5,20] and t[0].isupper() and '_' in t:self.latin.add(normalize(t))
if __name__=='__main__':
    print(files,len(candidates),len(observed),len(Nouns().first))
