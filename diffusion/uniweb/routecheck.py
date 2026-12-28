"""Audit all spellings and the complete 9,568 × 32 routing matrix."""
from pathlib import Path
import hashlib,json,sys,time
import uharfbuzz as hb
from validate import config
from overgrammar import select

def run(out):
 root,results,m,folders=config(out)
 def load(width):return json.loads((folders[width]/'Latent.json').read_bytes())
 meta=load(192);g=meta['composition'];alphabet=meta['alphabet']
 assert g==load(96)['composition']
 selectors={w:json.loads((folder/'Selector.json').read_bytes()) for w,folder in folders.items()}
 assert selectors[192]==selectors[96]
 selector=selectors[192]
 fonts={w:hb.Font(hb.Face((folder/'Selector.ttf').read_bytes())) for w,folder in folders.items()}
 first=selector['first']
 expected={}
 for i,h in enumerate(g['subjects']):
  action=g['actions'].index(h['action'])
  for j,s in enumerate(g['settings']):
   for k in range(32):
    a,b=select(g,i,len(g['settings'])*action+j,k)
    expected[i,j,k]=(first+a,first+selector['a']+b)
 def check(text,i,j,k,width):
  buf=hb.Buffer();buf.add_str(text+'|'+alphabet[k]);buf.guess_segment_properties()
  hb.shape(fonts[width],buf)
  ids=tuple(x.codepoint for x in buf.glyph_infos)
  assert ids==expected[i,j,k],(text,i,j,k,ids,expected[i,j,k])
 start=time.perf_counter()
 for w in (96,192):
  for (i,j,k) in expected:
   check(g['subjects'][i]['phrase']+' '+g['settings'][j]['phrase'],i,j,k,w)
  print(w,len(expected),'routes exact',flush=True)
 suffixes=[(' '+q,j) for j,s in enumerate(g['settings']) for q in s['forms']]
 count=0
 for i,h in enumerate(g['subjects']):
  for phrase in h['forms']:
   for article in g['articles']:
    head=article+phrase[2:]
    check(head,i,g['defaults'][phrase],count%32,192);count+=1
    for suffix,j in suffixes:
     check(head+suffix,i,j,count%32,192);count+=1
  if (i+1)%18==0:print(count,'spellings exact',flush=True)
 assert count==m['spellings']
 rec=dict(programs={w:m['models'][str(w)]['source'] for w in (96,192)},
          selectors={w:hashlib.sha256((p/'Selector.ttf').read_bytes()).hexdigest() for w,p in folders.items()},
          allSpellings192=count,allPairsPerFont=len(expected),
          slots=selector['a'],worlds=selector['w'],seconds=time.perf_counter()-start,harfbuzz=hb.version_string())
 (results/'selectors.json').write_text(json.dumps(rec,indent=2)+'\n',encoding='utf8')
 print(rec)

if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else 'unified')
