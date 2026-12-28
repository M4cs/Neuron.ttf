"""Independent trajectory checks. Compare glyph IDs, positions and every color to a vectorized reference."""
from anticipate import *
from compile import KINDS,output
from check import Font
from skycheck import Cascade
import uharfbuzz as hb
def h(value):return hashlib.sha256(value.tobytes()).hexdigest()
def face(path):return hb.Font(hb.Face(path.read_bytes()))
def proof(name,source,f,lines):
    dest=output(name)
    path=dest/'Sky.ttf'
    font=Font(path)
    m=font.meta
    assert m['prompts']==source.meta['prompts']
    assert np.array_equal(font.book,source.book)
    assert m['bytes']==path.stat().st_size<32000000 and m['glyphs']<65536
    traces=[face(dest/(n+'.ttf')) for n in ['Parents','Children']]
    names=[np.array(m[n]) for n in ['label','symbols']]
    def exact(stage,t,z):
        ids=source.hb(traces[stage],line,t)
        expected=np.append(names[stage][z.ravel()],m['end'])
        if not np.array_equal(ids,expected):
            n=min(len(ids),len(expected))
            dif=np.flatnonzero(ids[:n]!=expected[:n])
            raise AssertionError((name,j,stage,t,len(ids),len(expected),dif[:10]))
    p=f['parents']
    field=expand(p)
    z=dynamic(name,field,f['fine'])
    pixels=image(z)
    preview=original(1)[field,0,8]
    order=f['fine'][...,0]//4
    stepSample=[]
    for j,line in enumerate(lines):
        font.test(line,pixels[j],16)
        exact(1,8,z[j])
        if j%8==(j//8)%8:
            stepSample.append(j)
            font.test(line,pixels[j])
            for t,(parent,_,shown) in enumerate(source.frames(line)):
                if t>8:break
                exact(0,t,parent)
                font.test(line,shown,t)
                if t==8:assert np.array_equal(parent,p[j])
            for t in range(8):
                waiting=order[j]>=t
                cells=np.where(waiting,12288,z[j])
                exact(1,t,cells)
                if t:
                    frame=image(np.where(waiting,preview[j],z[j])[None])[0]
                    font.test(line,frame,8+t)
        if j%128==0:print(name,j,'exact',flush=True)
    assert len(stepSample)==96
    files={k:sha(dest/k) for k in ['Sky.ttf','Sky.json','Parents.ttf','Children.ttf']}
    report=dict(files=files,layout={k:m[k] for k in ['bytes','GSUB','GPOS','glyphs','lookups','passes']},pinnedParent=sha(STYLE/'Sky.ttf'),
        lines=hashlib.sha256(('\n'.join(lines)+'\n').encode()).hexdigest(),outputs=h(pixels),tokens=h(z),allStages=stepSample,
        native=len(lines),defaultChecks=len(stepSample),checkedPixels=len(font.times)*24576,
        parentGlyphs=len(stepSample)*9*384,childGlyphs=(len(lines)+8*len(stepSample))*1536,mismatches=0,
        shaper=hb.version_string(),previewChange=float((pixels!=image(preview)).mean()))
    assert report['lines']==read(ROOT/'style.json')['lines']
    assert abs(report['previewChange']-read(ROOT/'style-forecast.json')['results'][name]['previewDelta'])<1.e-14
    print(name,report['checkedPixels'],'verified',flush=True)
    return report
def run_checks():
    preflight();style_preflight()
    source=Cascade(STYLE,trace=False)
    f=locked(2)
    samples=[source.text(j,s) for j in range(96) for s in range(8)]
    for k in KINDS:
        result=proof(k,source,f,samples)
        save(ROOT/(k+'-native.json'),result)
if __name__=='__main__':run_checks()
