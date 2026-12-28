"""Preplanned qualitative framing audit of an unweighted train-only photo sample.
No validation/test images. One row per connected group at most. Fixed draw seed.
"""
from metrics import BASE,COMMONS,read,ref,pool,np,sha,dump
from proof import board,render
from gallery import credits,show
from collections import Counter
import re,sys
NAMES=('cat','dog','car','bird')
SIZE=36
SEED=1763201
CODES={'cat':{'f':'Two eyes and nose clearly visible at medium/large scale',
              's':'Head clearly legible but turned/profile or one eye hidden',
              'm':'Small, soft or indistinct face',
              'b':'Face largely hidden, cropped off or subjects compete',
              'x':'Unclear target'},
       'car':{'s':'Side view with whole silhouette readable','t':'Whole or near-whole three-quarter car',
              'f':'Frontal/rear view dominant','b':'Truncated, many competing vehicles or obscured','x':'Unclear target'},
       'bird':{'s':'Whole or near-whole perched profile','t':'Other clear body at rest','f':'Flying',
              'b':'Multiple, truncated or obscured','m':'Tiny bird','x':'Unclear target'}}
CODES['dog']=CODES['cat']
def draw():
    rows,y,x=ref('train')
    out=dict(categories={},seed=SEED,perClass=SIZE,criteria=CODES)
    for i,k in enumerate(NAMES):
        ids=[j for j,row in enumerate(rows) if row['category']==k]
        choose=np.random.default_rng(SEED+i).permutation(ids)
        seen=set();used=[]
        for j in choose:
            if rows[j]['cluster'] in seen:continue
            used.append(int(j));seen.add(rows[j]['cluster'])
            if len(used)>=SIZE:break
        assert len(used)==len(seen)==SIZE
        entry=[rows[j] for j in used]
        cells=[dict(slot=q+1,kind='train',dataset=r['dataset'],index=r['index'],resized=r['resized']) for q,r in enumerate(entry)]
        name='frames-'+k
        credits(name,[('train',r) for r in entry],cells)
        render(board(name,'Vista / training framing / '+k,
             'PRIVATE / TRAIN PHOTOS / ONE PER GROUP / CREDITS IN ADJACENT JSON / 96 X 64 / RANDOM ORDER',
             list('ABCDEF'),list('123456'),show(x[used]),labels=['ID '+str(z['slot']) for z in cells]))
        byCaption=Counter()
        for j in ids:
            cap=rows[j]['caption'].lower()
            for cat,pat in {'portrait':r'portrait|close.up|head of |face of |looking (?:at|into) the camera',
                            'side':r'side view|view of the side|profile','sitting':r'sitting|seated',
                            'lying':r'\blying\b|\blaying\b|lounge|resting','standing':r'standing','running':r'walking|running|jumping',
                            'parked':r'parked','flying':r'flying','perched':r'perched'}.items():
                byCaption[cat]+=int(bool(re.search(pat,cap)))
        out['categories'][k]=dict(rows=len(ids),groups=len({rows[j]['cluster'] for j in ids}),
                     captionHints=dict(byCaption),cells=cells)
    dump(BASE/'framing.json',out)
def evaluate():
    source=read(BASE/'framing.json')
    ratings=read(__import__('pathlib').Path(__file__).with_name('framing.json'))
    assert ratings['frameHash']==sha((BASE/'framing.json').read_bytes())
    summary={}
    for k in NAMES:
        a=source['categories'][k]
        r=''.join(ratings[k])
        assert len(r)==SIZE and set(r)<=set(CODES[k])
        a['counts']=dict(Counter(r))
        a['ratings']=r
        for key in ('cells',):a.pop(key)
        summary[k]=a
    dump(BASE/'framing-review.json',dict(summary=summary,codes=CODES))
    print(summary)
if __name__=='__main__':
    if '--review' in sys.argv:evaluate()
    else:draw()
