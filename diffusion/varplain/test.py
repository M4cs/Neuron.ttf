"""Standard-library integrity test for a portable varplain folder."""
from argparse import ArgumentParser
from html.parser import HTMLParser
from pathlib import Path
from hashlib import sha256
import json,re
from build import ROOT,SAMPLES,CASES,add_cases,digest,line,model_path,targets

class Document(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links=[];self.lines=[];self.prompts=[];self.steps=[];self.toggles=[]
        self.current=False
    def handle_starttag(self,name,attrs):
        assert name not in {'script','img','iframe','video','object','embed','canvas','svg','link','audio'},name
        assert not any(k.startswith('on') or k in ('src','srcset','style') for k,_ in attrs)
        spec=dict(attrs)
        if name=='pre':
            assert not self.current
            self.current=True;self.lines.append('')
        elif name=='a':self.links.append(spec['href'])
        elif name=='input':
            if spec['type']=='checkbox':self.toggles.append(spec['id'])
            elif spec['name']=='scene':self.prompts.append(spec['id'])
            else:self.steps.append(int(spec['value']))
    def handle_data(self,q):
        if self.current:self.lines[-1]+=q
    def handle_endtag(self,tag):
        if tag=='pre':self.current=False

def run(folder,model,samples=SAMPLES):
    html=(folder/'index.html').read_text(encoding='utf8')
    d=Document();d.feed(html);d.close()
    assert re.findall(r'url\((.*?)\)',html)==['"./Neuron.ttf"']
    assert "script-src 'none'" in html and 'data:' not in html and '@@' not in html
    assert d.prompts==['pick-'+q[0] for q in samples] and d.toggles==['raw']
    assert d.links==['./Neuron.ttf']+['./inputs/'+n+'.txt' for n,_,_ in samples]+['./inputs.txt']
    assert (folder/'inputs.txt').read_bytes()==('\n'.join(d.lines)+'\n').encode('ascii')
    if model:
        meta=json.loads((model/'Latent.json').read_bytes())
        assert digest(folder/'Neuron.ttf')==digest(model/'Latent.ttf')
        assert d.steps==list(range(meta['T']+1))
        assert d.lines==[line(meta,t,s) for n,t,s in samples]
    else:
        if samples==SAMPLES:
            known=json.loads((ROOT/'evidence/native.json').read_bytes())
        else:
            checks=json.loads((ROOT/'trailproof/receipts.json').read_bytes())
            ttf=digest(folder/'Neuron.ttf')
            known,=[r['native'] for r in checks['models'].values() if r['native']['ttf']==ttf]
        assert digest(folder/'Neuron.ttf')==known['ttf'] and digest(folder/'index.html')==known['page']
        assert d.steps==list(range(known['steps']+1))
        assert [sha256(s.encode()).hexdigest() for s in d.lines]==[r['inputSHA256'] for r in known['cases']]
    assert len(d.lines)==len(samples)
    for (n,t,_),s in zip(samples,d.lines):
        assert s.startswith(t+'|') and s.endswith('.')
        assert re.fullmatch('[A-Z2-7]+',s.split('|',1)[1][:-1])
        assert (folder/'inputs'/(n+'.txt')).read_bytes()==s.encode('ascii')
    print('PASS',len(d.lines),'full inputs,',len(d.steps),'axis positions, one relative font, no scripts or image tags.')

if __name__=='__main__':
    cli=ArgumentParser(description=__doc__)
    cli.add_argument('--out',type=Path)
    cli.add_argument('--model',help='Provide for a different model. Omit to compare the frozen build.')
    add_cases(cli)
    args=cli.parse_args();targets(args)
    run(args.out,model_path(args.model) if args.model else None,CASES[args.cases])
