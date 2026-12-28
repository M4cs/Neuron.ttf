"""Evaluate native selection and visible transfer. No visual readout is inferred from words."""
from detail import *
import sys
sys.path.extend([str(ROOT.parent),str(ROOT.parent/'vareval')])
from infer import Sampler
from varfree import normal
from overgrammar import select
from PIL import Image,ImageDraw,ImageFont
import uharfbuzz as hb
import subprocess,statistics
from collections import Counter
from itertools import product
DEMO=[
('a red panda eating noodles',1),('a robot pouring coffee into a cup',1),('a wizard holding a glowing crystal',0),
('a robot painting a wizard',2),('a purple whale in space',4),('a yellow submarine under the sea',13),
('a blue toad riding a motorcycle through tokyo',1),('a floating medieval castle',4),('an autumn village',2),
('an owl in flight above a rainy harbor',3),('a kitten reading a book by the canal at dawn',5),('a fox pouring coffee at night',1)]
PROP={'riding':'motorcycle','driving':'car','reading':'open book','playing keys':'piano','playing guitar':'guitar','fishing':None,
'eating':'steaming bowl','painting wizard':'wizard','holding':'crystal','pouring':'coffee','painting':None}
def font(size,bold=False):
    try:return ImageFont.truetype(('segoeuib' if bold else 'segoeui')+'.ttf',size)
    except OSError:return ImageFont.load_default(size=size)
def proofgrid(d,model,items=DEMO,filename='controls',scale=2):
    pal=np.array(get(model.font.path.parent/'codec.json')['palette'],'u1') if hasattr(model.font,'path') else np.uint8(model.meta['palette'][:16])
    xstep=scale*192+12;ystep=scale*128+52
    sheet=Image.new('RGB',(xstep*3+32,ystep*((len(items)+2)//3)+94),'#f7f5ed')
    ui=ImageDraw.Draw(sheet);ui.text((22,15),'Neuron.ttf   /   Native text',font=font(32 if scale>=2 else 21,True),fill='#1a1b22')
    ui.text((sheet.width-22,29),d.name+'     192 × 128      step '+str(model.steps)+'',anchor='ra',font=font(17 if scale>=2 else 12,True),fill='#bd421c')
    refs=[]
    for j,(txt,seed) in enumerate(items):
        t=normal(txt);line=model.text(t,seed);pix=model.font.shape(line,model.steps)
        target=list(model.sample(line))[-1][1]
        assert np.array_equal(pix,target),txt
        x=j%3*xstep+22;y=j//3*ystep+78
        sheet.paste(Image.fromarray(pal[pix]).resize((scale*192,scale*128),Image.Resampling.NEAREST),(x,y))
        u=y+scale*128+4
        title=t[0].upper()+t[1:]
        face=font(16,True)
        while ui.textlength(title,font=face)>xstep-15:face=font(face.size-1,True)
        ui.text((x,u),title,font=face,fill='#1a1b22')
        ui.text((x,u+21),'seed '+str(seed),font=font(13),fill='#555751')
        refs.append(dict(text=t,seed=seed,hash=sha256(line.encode()).hexdigest(),output=sha256(pix.tobytes()).hexdigest()))
    sheet.save(d/(filename+'.png'));put(d/(filename+'.json'),refs)
def selector(d):
    f=hb.Font(hb.Face((d/'Selector.ttf').read_bytes()));p=get(d/'Selector.json')
    g=get(d/'prior.json')['composition'];marks=g.get('stencil')
    if marks:
        from varfree import Reader
        reader=Reader(g)
    def see(text,seed):
        b=hb.Buffer();b.add_str(text+'|'+'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567'[seed%32]);b.guess_segment_properties();hb.shape(f,b)
        ids=[g.codepoint-p['first'] for g in b.glyph_infos]
        if marks:
            expected=reader.attachment(text) if any(v and v[0]>=0 for _,v in reader.tokens(text)) else None
            start=p['a']+p['w']+1+len(g['dyes'])
            if expected:
                x,y,_=expected
                assert ids[-4:-2]==[start+y,start+marks['count']+x],(text,ids,expected)
                ids=ids[:-4]+ids[-2:]
            else:assert len(ids)<=3,(text,ids)
        if len(ids)==3:
            assert p['a']+p['w']+1<=ids[0]<=p['a']+p['w']+8,ids
            ids=ids[1:]
        return (ids[0],ids[1]-p['a']) if len(ids)==2 else None
    return see
def evidence(name,held=False):
    folder=OUT/name;report=ROOT.parent/'vareval'/name
    report.mkdir(parents=True,exist_ok=True)
    model=Sampler(folder,folder,trace=False)
    g=model.prior['composition'];n=len(g['settings'])
    see=selector(folder)
    def bind(t,s):
        try:i,j=model.parse(t)
        except ValueError:
            assert see(t,s) is None,('unexpected route',t,see(t,s));return None
        route=select(g,i,j,s)
        assert see(t,s)==route,('unexpected native selection',t,i,j,route,see(t,s))
        return i,j
    for text,s in DEMO:bind(text,s)
    proofgrid(report,model)
    frozen=ROOT.parent/'varfreeqa'
    for key in ['calibration','held'] if held else ['calibration']:
        predictions=[];checks=[]
        for pos,original in enumerate(get(frozen/(key+'.json'))):
            txt=original['text'];t=normal(txt);s=pos%16
            st=bind(t,s)
            if not st:
                predictions.append(dict(text=txt,subjects=[],verb=None,place=None,abstain=True));continue
            i,j=st;r=g['subjects'][i];w=g['settings'][j%n]
            actor=r['actor']
            if 'noun' in r:actor=r['phrase'][2:]
            a=None if 'noun' in r or actor=='scene' else r['action']
            who=([actor] if actor!='scene' else [])+([PROP[a]] if PROP.get(a) else [])
            if 'secondary' in r:who=[actor,r['secondary']]
            stamp=model.parse.flex.attachment(t)
            if stamp:
                x,y,_=stamp
                def noun(k):return g['subjects'][k+g['loose']['first']]['phrase'][2:]
                role=next((q['name'] for q in g['loose']['relations'] if q['index']==i),None)
                if role:a=role;who=[noun(x),noun(y)]
                else:
                    a=r['action'];obj={'cycling':'bicycle','snowboarding':'snowboard','surfing':'surfboard','skateboarding':'skateboard','riding':'motorcycle','driving':'car'}.get(a)
                    who=[noun(x)]+([obj] if obj else [])
            if a=='painting wizard':a='painting'
            # Count a requested setting only when an explicit token matched.
            active=model.parse.flex.pool(t)[4]>=0
            predictions.append(dict(text=txt,subjects=who,verb=a,place=w['setting'] if active else None,
                abstain=False,detail=[r['phrase'],w['phrase']]))
            line=model.text(t,s);p=model.font.shape(line,model.steps);assert np.array_equal(p,list(model.sample(line))[-1][1]),t
            checks.append(sha256(p.tobytes()).hexdigest())
        path=report/(key+'-output.json')
        put(path,predictions)
        print(key,'nonempty',len(checks),'of',len(predictions),'distinct',len(set(checks)),flush=True)
        if key=='held':
            subprocess.run([sys.executable,'-B',str(frozen/'score.py'),str(path),str(report/'quantitative.json')],cwd=frozen,check=True)
    exact=0;changed=[]
    original=get(OUT/'varreach/prior.json')['composition']
    for i,r in enumerate(original['subjects']):
        for j,w in enumerate(original['settings']):
            t=r['phrase']+' '+w['phrase']
            a,b=bind(t,0)
            if i!=a or j!=b%n:changed.append([t,a,b%n,i,j])
            else:exact+=1
    types=Counter()
    for d in g['loose']['lex'].keys():
        label=bind(d,1);types[g['loose']['tags'][d]]+=1
    print('Native controls',exact,len(changed),'changed',types,flush=True)
    put(report/'native-reader.json',dict(retained=exact,changed=changed,lexicon=types,selector=digest(folder/'Selector.ttf')))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('name');p.add_argument('--held',action='store_true')
    evidence(**vars(p.parse_args()))
