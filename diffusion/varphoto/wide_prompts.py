"""Observable shared conditioning from training captions. No masks or target images at inference."""
from collections import Counter
import re
HUES=('red','orange','yellow','green','blue','purple','pink','brown','black','white','gray')
SCENES=('night','snow','sunset','mountains','street','forest','beach','water','flowers','grass','rock','sky','building')
TOKENS=(r'night|moonlight|dusk|nighttime|dark sky', r'snow|snowy|snow-covered|winter|frost',
    r'sunset|sunrise|twilight|setting sun|golden hour',r'mountain(?:s|ous)?|hill(?:s|y)?|alpine|peaks?',
    r'streets?|roads?|asphalt|sidewalk|highway|city|town|urban|cars?',r'forest|woods?|woodland|jungle|trees|tree branch',
    r'beach|sand|sandy shore|coast|ocean|sea|waves',r'water|stream|river|lakes?|pond|pool|canal|surface of the water',
    r'flowers?|blossoms?|petals?|garden',r'grass(?:y)?|field|meadow|lawn|pasture',r'rocks?|rocky|boulder|cliff',
    r'sky|clouds?|cloudy|sunny',r'building(?:s)?|house(?:s)?|roof|barn')
CUES=tuple(re.compile(r'\b(?:'+s+r')\b')for s in TOKENS)
COLOR=re.compile(r'\b('+'|'.join(HUES)+r'|grey|golden|crimson|scarlet|violet|azure|silver)\b')
FIX={'grey':'gray','crimson':'red','scarlet':'red','golden':'yellow','violet':'purple','azure':'blue','silver':'gray'}
def cues(r):
    s=r['caption'].lower().replace('the image shows ','').replace('red panda','panda').replace('black and white photo','photo')
    head=re.split(r'[,.;]|\b(?:in|on|at|with|against|surrounded|sitting|under|over|next to|flying|near|by|above|parked|behind)\b',s,1)[0][:55]
    c=COLOR.search(head)
    col=FIX.get(c[1],c[1]) if c else ''
    # Prevent a scene class from labeling itself as the setting.
    a=s.replace(r['category'],' ')
    scene=next((name for name,rule in zip(SCENES,CUES) if rule.search(a)),'')
    return col,scene
# Hold out recognized caption combinations from newly introduced families only.
# Images without explicit metadata may still depict those combinations.
WITHHELD={('bus','red'),('house','snow'),('bridge','night'),('castle','snow'),('bicycle','blue')}
def describe(rows):
    pairs=[cues(r) for r in rows]
    n=Counter((r['category'],v) for r,vals in zip(rows,pairs) for v in vals if v)
    totals=Counter(r['category'] for r in rows)
    eligible={(k,v) for k,v in WITHHELD if 3<=n[k,v]<.25*totals[k]}
    skip=[i for i,(r,vals) in enumerate(zip(rows,pairs)) if any((r['category'],v) in eligible for v in vals)]
    hold={rows[i]['group'] for i in skip}
    return pairs,[i for i,r in enumerate(rows) if r['group'] in hold],{k+'/'+v:n[k,v] for k,v in sorted(eligible)}
