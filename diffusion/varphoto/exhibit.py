"""Typeset the offline Studio specimen. No bitmaps are embedded."""
import base64,html
from numerical import *
PICKS=[
    ('a rose',1), ('a sunflower against the sky',4), ('a white daisy',2),
    ('a garden of tulips',4), ('a dandelion',2), ('a sunflower',1),
    ('a daisy in a garden',4), ('a field of sunflowers',3),
    ('a closeup of a tulip',3), ('a pink rose',3)]
def make(key,extra=None):
    model=Iris(key,False); out=model.d
    name=read(out/'codec.json')['edition'].removeprefix('Neuron ')
    font=(out/'Latent.ttf').read_bytes()
    credits=(out/'TF-FLOWERS-CREDITS.txt').read_bytes()
    info=read(out/'components.json')
    pairs=read(out/'picks.json') if (out/'picks.json').exists() else PICKS
    if extra:pairs=extra
    broad=(out/'controls.json').is_file()
    assert (out/'picks.json').exists() or not broad or extra
    m=model.meta
    spec=dict(name=name,classes=list(model.prior['prompts']),examples=pairs,alphabet=model.alphabet,
       words=model.b['words'],modifiers=model.b['sky'],settings=model.b['atmospheres'],
       prefix=m['prefix'],sites=model.n,steps=model.steps,ttfSHA256=sha(font),
       photoCreditsSHA256=sha(credits))
    if broad:
        control=read(out/'controls.json')
        spec.update(names=model.b['names'],locations=model.b['locations'],labels=control['classes'],available=control['available'])
        spec.update(licenses={k:sha((out/k).read_bytes()) for k in ['COMMONS-CREDITS.txt','LICENSE-Metadata.txt']})
    contact=[]; logs=[]
    code=0
    for i,(phrase,seed) in enumerate(pairs):
        line=model.text(phrase,seed)
        expect=list(model.sample(line))[-1][1]
        assert np.array_equal(model.font.shape(line,m['T']),expect),phrase
        logs.append(dict(text=sha(line.encode()),pixels=sha(expect),choices=model.choices))
        contact.append(f'<button class="example" type="button" data-index="{i}" aria-pressed="{"true" if i==0 else "false"}"><span class="paper"><span class="print" aria-hidden="true" translate="no">{line}</span></span><span class="example-cap"><b>{html.escape(phrase)}</b><span>#{seed:02}</span></span></button>')
    t=ROOT/('gallery.html' if broad else 'exhibit.html')
    fields={'TITLE':name,'PROMPT':pairs[0][0],'SEED':str(pairs[0][1]),'SCRIPT':(ROOT/'exhibit.js').read_text('utf-8'),
        'CASE':model.text(*pairs[0]),'CONTACT':'\n'.join(contact),'CONFIG':json.dumps(spec,separators=(',',':'),ensure_ascii=False),
        'MB':f'{len(font)/1e6:.1f}','FONT':base64.b64encode(font).decode('ascii'),
        'PHOTOGRAPHERS':base64.b64encode(credits).decode('ascii'),
        'W':str(m['width']),'H':str(m['height']),'RESPONSES':f"{info['teacher']['queries']:,}",'MODES':str(info['n']),'VARIANTS':str(info['k']),
        'SHORT':sha(font)[:12]}
    if broad:
        items=[q.split(' ',1)[1] for q in spec['classes']]
        source=info['teacher']['source']
        trained='The original training set includes 7,389 photographs.' if 'refine/' not in source else 'The initial network saw 7,389 photographs. A follow-up fit used 8,737, including many of those same sources.'
        if info['teacher'].get('sources'):
            trained='The first model saw 7,389 photos. A second pass used 8,737, many shared. The pet study aligned 194 training portraits. All of that happened offline.'
        fields.update(SCRIPT=(ROOT/'gallery.js').read_text('utf-8'),COMMONS=base64.b64encode((out/'COMMONS-CREDITS.txt').read_bytes()).decode('ascii'),
           METADATA=base64.b64encode((out/'LICENSE-Metadata.txt').read_bytes()).decode('ascii'),TRAINING=trained,COUNT=str(len(items)),
           VOCAB=''.join(f'<button type="button" data-word="{i}">{html.escape(w)}</button>' for i,w in enumerate(items)),
           LIST=', '.join(items),STYLES=', '.join(spec['settings']))
    page=t.read_text('utf-8')
    if model.b.get('wings'):
        page=page.replace('The first noise character controls most of the layout.', 'The first noise character sets an overall composition. For cats and dogs, the central region also influences both sides of the face. Each of the 32 starting choices was trained around two different pet portraits sampled by the larger model. Try adding 64 to the seed to compare this second choice.')
        fields['SCRIPT']=fields['SCRIPT'].replace('alternate.value=(Number(current[1])+1)>>>0;', "alternate.value=(Number(current[1])+(/^(a cat|a dog)$/.test(current[0])?64:1))>>>0;")
    page=re.sub('@@([A-Z]+)@@',lambda match:fields[match.group(1)],page)
    assert '@@' not in page
    dst=out/'demo.html'
    dst.write_text(page,'utf-8',newline='\n')
    put(out/'demo.json',dict(spec=spec,checks=logs,page=sha(dst.read_bytes())))
    print(dst,dst.stat().st_size,'bytes',sha(font),flush=True)
if __name__=='__main__':make(sys.argv[1])
