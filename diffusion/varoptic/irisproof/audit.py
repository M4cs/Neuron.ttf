"""Read-only, standard-library verification of Iris, Studio or Lens and full browser receipts."""
import argparse,json,re,sys
from collections import Counter
from hashlib import sha256
from pathlib import Path
from html.parser import HTMLParser
read=lambda p:json.loads(p.read_bytes())
digest=lambda p:sha256(p.read_bytes()).hexdigest()
class Inspector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.pre=False;self.text=[];self.links=[];self.names=[];self.steps=[];self.raw=[]
    def handle_starttag(self,tag,attributes):
        assert tag not in ('script','canvas','image','img','video','audio','svg','object','embed','iframe','link','picture','source')
        assert not any(k.startswith('on') or k in ('src','srcset') for k,_ in attributes)
        attrs=dict(attributes)
        if tag=='pre':
            assert not self.pre
            self.text.append('')
            self.pre=True
        if tag=='a':self.links.append(attrs['href'])
        if tag=='input':
            if attrs['type']=='checkbox':self.raw.append(attrs['id'])
            elif attrs['name']=='scene':self.names.append(attrs['id'])
            elif attrs['name']=='step':self.steps.append(int(attrs['value']))
            else:raise AssertionError(attrs)
    def handle_data(self,chunk):
        if self.pre:self.text[-1]+=chunk
    def handle_endtag(self,tag):
        if tag=='pre':self.pre=False
def audit(folder):
    checks=folder/'checks';full=checks/'full'
    m=read(checks/'package.json')
    native=read(checks/'native.json')
    fields=['ttf','input','meta','credits','cases','steps','matchedNativeSites','traceTTF','matchedLatents']
    assert all(native[q]==m[q] for q in fields)
    summary=read(full/'summary.json')
    name=m.get('family','Iris')
    assert name in ('Iris','Studio','Lens')
    face=name+'.ttf'
    for name,file in [('page','index.html'),('ttf',face),('input','inputs.txt'),('credits','TF-FLOWERS-CREDITS.txt')]:
        assert m[name]==summary[name]==digest(folder/file)
    html=(folder/'index.html').read_text(encoding='utf-8')
    doc=Inspector();doc.feed(html);doc.close()
    assert re.findall(r'url\((.*?)\)',html)==['"./'+face+'"'] and "script-src 'none'" in html
    assert not re.search(r'@import|https?://|data:',html,re.I)
    cases=m['cases'];n=len(cases);stages=m['steps']+1
    assert doc.raw==['raw'] and doc.names==['pick-'+r['scene'] for r in cases]
    assert doc.links==['./'+face]+['./inputs/'+r['scene']+'.txt' for r in cases]+['./TF-FLOWERS-CREDITS.txt','./inputs.txt']
    assert doc.steps==list(range(stages))
    assert len(doc.text)==n and n in (3,6) and len(set(doc.text))==n
    assert len(set(r['steps'][-1] for r in cases))==n
    assert (folder/'inputs.txt').read_bytes()==('\n'.join(doc.text)+'\n').encode('ascii')
    for case,text in zip(cases,doc.text):
        raw=(folder/'inputs'/(case['scene']+'.txt')).read_bytes()
        assert raw==text.encode('ascii') and len(raw)==case['chars'] and sha256(raw).hexdigest()==case['inputSHA256']
        assert text.startswith(case['caption']+'|') and len(text.split('|')[1][:-1])==m['noiseCharacters']
        assert len(set(case['steps']))==len(case['steps'])==stages
    assert summary['nativeFrames']==m['samplerFrames']==n*stages
    assert summary['nativePixels']==m['matchedNativeSites']==n*stages*m['width']*m['height']
    assert summary['traceTokens']==m['matchedLatents']
    if m['traceTTF']:
        assert m['matchedLatents']==n*stages*(m['noiseCharacters']-m['prefix'])//2
    hashes={}
    labels=Counter((w,r['scene'],step) for w in (1440,408) for r in cases for step in range(stages))
    lines=Counter((w,r['scene'],r['chars']) for w in (1440,408) for r in cases)
    for engine in ('chrome','firefox'):
        src=full/(engine+'.json')
        result=read(src)
        assert digest(src)==summary['browsers'][engine]['receiptSHA256']
        assert result['fileURL'] and result['scriptingDisabled'] and result['mode']=='complete'
        assert result['scriptTags']==result['pixelMismatch']==result['centerMismatch']==0
        assert result['fontSHA256']==m['ttf'] and result['pageSHA256']==m['page']
        assert Counter((r['width'],r['scene'],r['step']) for r in result['frames'])==labels
        assert Counter((r['width'],r['scene'],r['selectedCharacters']) for r in result['selections'])==lines
        assert all(r['identicalNode'] and r['restored'] for r in result['selections'])
        assert all(r['mismatch']==r['peak']==r['centers']==0 for r in result['frames'])
        assert all(r['pixels']==(768*512 if r['width']==1440 else 384*256) for r in result['frames'])
        hashes[engine]={(r['width'],r['scene'],r['step']):r['sha'] for r in result['frames']}
    assert hashes['chrome']==hashes['firefox'] and summary['equalBrowserHashes']
    assert summary['browserPixels']==2*n*stages*(768*512+384*256)
    assert summary['browserFrames']==4*n*stages and summary['selectionsAndRestores']==4*n
    print(m['model'],'verified offline signatures,',summary['browserFrames'],'full frames and',summary['browserPixels'],'exact display pixels')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    audit(p.parse_args().folder)

