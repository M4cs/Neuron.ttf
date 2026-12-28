"""Run the interactive editor in disposable, offline Windows Firefox with scripting enabled."""
import sys,json,base64,re
from vista import HERE,root,get,digest,sha256,np,CREDITS
sys.path.insert(0,str(HERE.parent/'irisproof'))
from interactive import Editor,text_for,wait_for
from check import Font

def archives(d,page):
    """Check original license hashes against both inline and linked relative credits."""
    receipts={}
    source=page.read_text(encoding='utf-8')
    for name in CREDITS:
        p=d/name
        expected=digest(p)
        payload=base64.b64encode(p.read_bytes()).decode()
        if payload in source:how='inline'
        elif re.search(r'''href=["'](?:\./)?'''+re.escape(name)+r'''["']''',source):how='relative'
        elif re.search(r'''href=["'](?:\./)?plain/'''+re.escape(name)+r'''["']''',source) and digest(d/'plain'/name)==expected:how='plain'
        else:how='absent'
        receipts[name]=dict(sha256=expected,source=how)
    return receipts
class OfflineEditor(Editor):
    def __init__(self,key):
        self.dir=root(key);self.file=self.dir/'demo.html'
        self.out=self.dir/'plain'/'checks'/'interactive-firefox'
        manifest=get(self.dir/'demo.json')
        self.spec=s=manifest['spec']
        assert manifest['page']==digest(self.file)
        assert s['ttfSHA256']==digest(self.dir/'Latent.ttf')
        self.font=Font(self.dir/'Latent.ttf')
        assert self.font.meta['inkBits']==16
        self.pal=np.asarray(self.font.meta['palette'],np.uint8)
        self.size=(self.font.W,self.font.H);self.n=s['steps']
        assert self.size==(192,128) and self.n==16 and self.pal.shape==(4096,3)
        self.examples=s['examples'];self.rgb={}
        self.report=dict(model=key,pageSHA256=manifest['page'],ttfSHA256=s['ttfSHA256'],tests=[],images=[],bleed=[],
                         layouts=[],credits=archives(self.dir,self.file),uint16=True)
        for (prompt,seed),receipt in zip(self.examples,manifest['checks'],strict=True):
            line=text_for(s,prompt,seed)
            assert receipt['text']==sha256(line.encode()).hexdigest()
            frame=self.font.shape(line,self.n)
            assert frame.dtype==np.uint16
            assert receipt['pixels']==sha256(frame).hexdigest()
            self.rgb[prompt,seed,self.n]=self.pal[frame]
        self.out.mkdir(parents=True,exist_ok=True)
        print('Verified static editor, 16-bit palette, n =',len(self.examples),self.report['credits'],flush=True)
    def editor(self):
        super().editor()
        probes=[('a red panda',5),('a dog',43),('an aircraft',107),('a waterfall',28),('a sunset',1)]
        if self.spec.get('locations'):
            probes.extend([('a red panda in a forest',7),('a dog on a beach',3),('a train at sunset',2),
                           ('an airplane above the mountains',31),('a forest at sunset',8),('a red car',3)])
        self.report['phrases']=[]
        for n,(p,s) in enumerate(probes):
            if not any(w in self.spec['words'] for w in p.split()):continue
            self.fill(p,s);st=self.check('custom '+p,p,s)
            self.report['phrases'].append(dict(prompt=p,seed=s,hint=st['hint']))
            self.scroll_art();self.image_check('custom-%02d'%n)
        if self.d.js("!!document.querySelector('#inspect #apply')"):
            self.browse()
            self.raw()
        self.click('.example[data-index="0"]')
        self.check('restore first example',*self.examples[0])
    def browse(self):
        seed=self.status()['seed']
        labels=self.spec['classes'];seen=[]
        for i,prompt in enumerate(labels):
            self.click('#browse')
            assert self.d.js("document.querySelector('#browse').getAttribute('aria-expanded')")=='true'
            assert self.d.js("document.querySelectorAll('#words [data-word]').length")==len(labels)
            self.click('#words [data-word="'+str(i)+'"]')
            state=self.check('browse subject '+str(i),prompt,seed)
            assert self.d.js("document.getElementById('words').hidden")
            seen.append(dict(prompt=prompt,seed=seed,hint=state['hint']))
        self.report['browse']=seen
        print('Browse subjects verified',len(seen),flush=True)
    def raw(self):
        # WebDriver sets the value as a paste fixture to avoid writing the OS clipboard.
        # Browser clicks exercise the real acceptance path. Noise and expected RGB stay in Python.
        def value(id,prop='textContent'):
            return self.d.js("document.getElementById('"+id+"')."+prop)
        def paste(text):
            self.d.js("document.getElementById('line').value="+json.dumps(text))
            assert value('line','value')==text
            self.click('#apply')
        p='a red panda in a forest'
        seed=107
        self.fill(p,seed);self.check('before full input',p,seed)
        previous=text_for(self.spec,p,seed)
        self.click('#inspect > summary')
        wait_for(lambda:value('left')==previous)
        assert value('line','value')==previous and value('right')==text_for(self.spec,p,seed+1)
        self.click('#alternate');self.keys('4294967295',True)
        assert value('right')==text_for(self.spec,p,4294967295)
        self.shot('compare')
        phrase='an airplane above the mountains'
        line=text_for(self.spec,phrase,17)
        line=line[:-121]+text_for(self.spec,phrase,34)[-121:]
        assert len(line)==len(text_for(self.spec,phrase,0)) and line!=text_for(self.spec,phrase,17)
        rejected={}
        for reason,trial in [('truncated',line[:-1]),('bad symbol',line[:-2]+'0.'),('unknown noun','a cello|'+line.split('|')[1])]:
            paste(trial)
            rejected[reason]=value('report')
            assert rejected[reason] and value('art')==previous and self.node==self.d.node('#art')
        self.click('#reload')
        assert value('line','value')==previous
        paste(line)
        assert value('art')==line and self.node==self.d.node('#art')
        assert value('left')==line and value('original')=='Pasted line'
        st=self.status()
        assert st['prompt']==phrase and st['seed']==0 and st['step']==16 and not st['error']
        assert value('right')==text_for(self.spec,phrase,int(value('alternate','value')))
        self.report['customLine']=dict(length=len(line),inputSHA256=sha256(line.encode()).hexdigest(),
                rejected=rejected,accepted=value('report'),sameNode=True,alternate=True,reload=True)
        self.scroll_art()
        token=phrase,0,16
        self.rgb[token]=self.pal[self.font.shape(line,16)]
        self.image_check('pasted-line');del self.rgb[token]
        self.click('#toggle')
        assert value('art')==line and self.status()['raw'] and self.node==self.d.node('#art')
        self.click('#toggle')
        self.click('#go');self.check('generate after paste',phrase,0)
        assert value('line','value')==text_for(self.spec,phrase,0)
        self.click('#inspect > summary')
        print('Custom line, 3 rejections, reload, compare, regenerate passed',flush=True)
    def run(self):
        super().run()
        assert not self.report['geometryAlerts'],self.report['geometryAlerts']
        assert self.report['changedInteriorPixels']==0,self.report['bleed']
        assert not [k for k,v in self.report['credits'].items() if v['source']=='absent'],self.report['credits']
        print('Verified editor at',self.file,'receipt',self.out/'report.json')
if __name__=='__main__':
    OfflineEditor(sys.argv[1]).run()

