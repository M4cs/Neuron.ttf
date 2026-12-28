"""Independent opt-in CPU verification fixture. Private fits and diagnostics only."""
import argparse, shutil, re, time
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from PIL import Image
import wide_native as w
from wide_shadow import ShadowIris,compile_shadow

ROOT=w.ROOT/'broad/shadow-study'
SRC=w.LAB/'worlds1'

def support(field,R,gentle=False):
    """Simple testing contact band estimated from the silhouette's bottom envelope."""
    h,b=field.shape
    visible=field<R
    y,x=np.indices((h,b))
    floor=np.where(visible,y,-1).max(0)
    edge=floor.max()
    sole=(y==floor[None]+1)&(floor[None]>=edge-5)
    soft=gaussian_filter(sole.astype('f'),(1.35,2.7))
    axis=y-edge
    xx=x-np.median(x[visible])
    radius=max(4,(np.ptp(x[visible])+1)*.52)
    soft+=.095*np.exp(-.5*(xx/radius*1.5)**2-.5*(axis/1.5)**2)
    if gentle:
        weight=np.clip(1-(edge-floor)/5,0,1)
        sole=(y==np.minimum(floor[None]+1,h-1))&(floor[None]>=edge-5)
        heel=gaussian_filter(sole.astype('f')*weight[None],(.73,1.65))
        shade=.082*np.exp(-.5*(xx/radius*1.55)**2-.5*((axis-.45)/1.25)**2)
        soft=heel+shade
    field[~visible&(soft>.052)]=R+1
    field[~visible&(soft>.14)]=R+2
    return [int((field==R+i).sum()) for i in range(3)]

def build(out,stress,gentle):
    p=w.read(SRC/'prior.json')
    plan=w.read(SRC/'wide-plan.json')
    b=p['ring']
    R=p['R'];M=b['M'];K=len(b['even'])
    w.check(w.sha(SRC/'clusters.u16')==plan['spatial'] and
            w.sha(SRC/'world.u16')==plan['worldFit']['checksum'],'Source changed')
    out.mkdir(exist_ok=False,parents=True)
    for key in [*w.COMPONENTS,'codec.json']:
        if key!='world.u16':shutil.copyfile(SRC/key,out/key)
    old=np.memmap(SRC/'clusters.u16',dtype='<u2',mode='r').reshape(-1,4,64,96)
    a=old.copy()
    stats=[]
    for link in plan['worldFit']['links']:
        slot=link['style']
        counts=[support(a[slot,i],R,gentle) for i in (0,3)]
        w.check(all(min(k)>0 for k in counts),('Insufficient contact sites',slot,counts))
        stats.append(dict(style=slot,levels=counts))
    plain=np.fromfile(SRC/'world.u16',dtype='<u2').reshape(M,64,96)
    with (out/'clusters.u16').open('xb') as stream:
        a.tofile(stream)
        if stress:
            (out/'STRESS-ONLY.txt').write_text('Unrelated classes intentionally reused for packing limits.\n')
            plan['provenance']['kind']='fixture only'
            for i in range(K,1000):
                source=plan['worldFit']['links'][i%len(stats)]['style']
                def moved(row):return (np.array(row)+2*(i-source)).tolist()
                b['even'].append(moved(b['even'][source]))
                for key in ('bridge','wings'):
                    b[key].extend(moved(b[key][2*source:2*source+2]))
                x=a[source].copy()
                # Exercise extreme addresses including 0, 6143 and line breaks.
                for t in (0,3):
                    x[t,:,0]=R+np.arange(64)%3
                    x[t,:,-1]=R+2-np.arange(64)%3
                x.tofile(stream)
            plan['total']=K=1000
            b['latents']=2*K
            p['globalCounts']=[1]*(4*K)
            plain=np.concatenate([np.roll(plain,shift,axis=2) for shift in (0,3,-5)])
            b['M']=M=len(plain)
            b['byScene'][0][0]=p['root'][0]=[K-1]*32
            b['background'][0]=[M-1]*32
    centers=np.load(w.LUMEN/'centers.npy')
    w.check(centers.shape==(R,12),'Unknown codebook')
    tree=cKDTree(centers)
    def tone(value):
        table=tree.query(centers*value,workers=1)[1].astype('<u2')
        return table[plain]
    tones=[1,.85,.63] if gentle else [1,.72,.42]
    np.stack([plain,tone(tones[1]),tone(tones[2])]).astype('<u2').tofile(out/'world.u16')
    plan['worldFit'].update(planes=3,worlds=M,checksum=w.sha(out/'world.u16'),probeLevels=stats)
    plan['sharedComponents']['world.u16']=plan['worldFit']['checksum']
    plan['shadowProbe']=dict(stress=stress,source=w.sha(SRC/'wide-plan.json'),tones=tones,gentle=gentle)
    plan['code'].update({k:w.sha(w.HERE/k) for k in ('wide_shadow.mjs','wide_shadow.py','wide_shadow_check.py')})
    w.write(out/'prior.json',p)
    plan.update(prior=w.sha(out/'prior.json'),spatial=w.sha(out/'clusters.u16'))
    w.write(out/'wide-plan.json',plan)
    compile_shadow(out)

def test(out):
    plan=w.read(out/'wide-plan.json')
    stress=plan['shadowProbe']['stress']
    m=ShadowIris(out)
    base=w.Iris(SRC,trace=False)
    b=m.b;R=m.prior['R']
    report=[];imgs=[]
    old=w.read(SRC/'wide-built.json')
    new=w.read(out/'wide-built.json')
    if not stress:
        for key in ('lookups','passes','glyphs'):w.check(old[key]==new[key],key+' changed')
    def verify(prompt,seed,stages,contact=None):
        line=m.text(prompt,seed)
        tokens,ink=m.test(line,stages)
        actual=m.font.shape(line,16)
        w.check(np.array_equal(actual,ink),'Unexpected final stage')
        info=m.choices
        row=dict(prompt=prompt,seed=seed,stages=stages,tokens=w.sha(tokens),ink=w.sha(actual),choices=info)
        if contact is not None:
            w.check(info['style']==contact,('Unexpected style',info,contact))
            a=m.r[info['states'][2]*2+info['states'][2]%2]
            if not stress:
                ref=base.font.shape(line,16)
                before=base.palette[ref];after=m.palette[actual]
                if seed==0:imgs.append(np.hstack([before,after]))
                delta=((before.astype('f')-after)*np.array([.2126,.7152,.0722])).sum(-1)
                levels=[(a==R+j).repeat(2,axis=0).repeat(2,axis=1) for j in range(3)]
                row['lumaDrop']=[round(float(delta[k].mean()),4) for k in levels]
                row['counts']=[int(k.sum()) for k in levels]
        report.append(row)
    for idx,link in enumerate(plan['worldFit']['links']):
        i=plan['classes'].index(link['label'])
        options=link['cues']
        if plan['shadowProbe'].get('gentle'):
            first=['beach','field','autumn','desert','snow','city'][idx%6]
            options=sorted(options,key=lambda cue:cue!=first)
        for cue in options:
            phrase=m.prior['prompts'][i]+' in '+cue
            if w.meaning(b,phrase)==(i,b['atmospheres'].index(cue)+1):break
        else:raise ValueError('No recognized probe cue')
        for seed in (0,64):
            verify(phrase,seed,[0,8,16],link['style'])
    for seed in (0,64):
        verify(m.prior['prompts'][0],seed,[0,8,16],999 if stress else None)
        if stress:w.check(m.choices['background']==59,'Last background was not sampled')
    result=dict(font=new['font'],frames=sum(len(k['stages']) for k in report),
                medianMs=round(float(np.median(m.font.times)),3),cases=report)
    if not stress:
        result['bytesAdded']=new['bytes']-old['bytes']
        result['meanLumaDrop']=np.mean([k['lumaDrop'] for k in report if 'lumaDrop' in k],axis=0).round(4).tolist()
        Image.fromarray(np.vstack(imgs)).save(out/'native-pairs.png')
    w.write(out/'checked-shadow.json',result)
    print({k:v for k,v in result.items() if k!='cases'},flush=True)

def chrome(out):
    """One offline text run per page, no drawing runtime or external assets."""
    from playwright.sync_api import sync_playwright
    from wide_compact_browser import case_html
    import os,io,tempfile
    from pathlib import Path
    receipt=w.read(out/'checked-shadow.json')
    w.check(receipt['font']==w.sha(out/'Latent.ttf'),'Font changed')
    root=out/('browser-'+str(time.time_ns()))
    tmp=root/'temp';tmp.mkdir(parents=True)
    for k in ('TMP','TEMP','TMPDIR'):os.environ[k]=str(tmp)
    tempfile.tempdir=str(tmp)
    exe=Path(os.environ.get('CHROME_EXE','C:/Program Files/Google/Chrome/Application/chrome.exe'))
    m=ShadowIris(out,trace=False)
    cases=[];issues=[]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=str(exe),headless=True,args=[
            '--disable-gpu','--disable-background-networking','--disable-component-update',
            '--disable-default-apps','--disable-sync','--no-first-run','--disable-extensions',
            '--host-resolver-rules=MAP * ~NOTFOUND','--proxy-server=127.0.0.1:9',
            '--force-color-profile=srgb','--renderer-process-limit=1'])
        version=browser.version
        try:
            ctx=browser.new_context(offline=True,java_script_enabled=False,device_scale_factor=1,
                                    service_workers='block',viewport=dict(width=810,height=555))
            page=ctx.new_page()
            page.on('request',lambda r:issues.append(r.url) if not r.url.startswith('file:') else None)
            page.on('pageerror',lambda e:issues.append(str(e)))
            for index,row in enumerate(receipt['cases'][::2]):
                line=m.text(row['prompt'],row['seed'])
                doc=root/f'probe{index}.html'
                doc.write_text(case_html(line),encoding='utf8')
                predicted=[m.palette[a] for _,a in m.sample(line)]
                for stage in (0,8,16):
                    page.goto(doc.as_uri()+f'#p{stage}',wait_until='load')
                    expected=predicted[stage].repeat(4,axis=0).repeat(4,axis=1)
                    for delay in (0,.25,.8):
                        if delay:time.sleep(delay)
                        shot=page.locator('main').screenshot()
                        actual=np.asarray(Image.open(io.BytesIO(shot)).convert('RGB'))
                        if np.array_equal(expected,actual):break
                    else:
                        (root/'failed.png').write_bytes(shot)
                        raise ValueError((index,stage,issues))
                    cases.append(dict(prompt=row['prompt'],seed=row['seed'],stage=stage,hash=w.sha(actual),
                                      choices=m.choices,retried=delay>0))
        finally:browser.close()
    w.check(not issues,issues)
    w.write(root/'passed.json',dict(chrome=version,script=False,external=issues,font=receipt['font'],frames=cases))
    print('Chrome',version,len(cases),'exact script-free frames',root.name,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('key')
    p.add_argument('--stress',action='store_true')
    p.add_argument('--gentle',action='store_true')
    p.add_argument('--browser',action='store_true')
    p.add_argument('--browser-only',action='store_true')
    p.add_argument('--verify-only',action='store_true')
    a=p.parse_args()
    w.check(re.fullmatch('[a-z0-9-]+',a.key),'Use a new local study key')
    with w.threadpool_limits(limits=1):
        folder=ROOT/a.key
        if not a.browser_only:
            if not a.verify_only:build(folder,a.stress,a.gentle)
            test(folder)
        if a.browser_only or a.browser:chrome(folder)
