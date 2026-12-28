"""Show certified fixed cells and legal-tape witnesses separately."""
from charts import *
from extremes import patterns

def build():
    w=1620;stride=321;ground=(26,36,52);plum=(132,110,177)
    im=Image.new('RGB',(w,177+3*stride+50),GROUND)
    pen=ImageDraw.Draw(im)
    def text(x,y,label,size=17,c=WHITE,bold=False):pen.text((x,y),label,font=font(size,bold),fill=c)
    text(24,12,'Which pixels can the noise ever change?',31,WHITE,True)
    text(25,61,'The caption and layout stay fixed. The map combines 16 ordinary tapes, 64 stress patterns and a bound over all legal tapes.',20,MUTED)
    heads=[('Original','Header A  /  tape 0'),('Where color can vary','See key below'),('Stress test','Largest departure from the local mode'),('Changed pixels','Original vs stress test')]
    for k,(title,subtitle) in enumerate(heads):
        text(24+396*k,98,title,20,MINT if k in (0,2) else GOLD,True)
        text(24+396*k,129,subtitle,17,MUTED)
    base=get(HERE/'native-varpantry.json')
    results=get(HERE/'extremes.json')
    m=model();t,u=patterns()
    for k,p in enumerate(ALL[:3]):
        q=raw_cache(k)
        data=packed(CACHE/f'bounds-{k}.npz')
        extreme=list(replay(m,q['r'][0],t,u))[-1]
        z=results['cases'][k]['extremeSlot']
        a=decode(q['full'][0,0],BOOK);b=decode(extreme[z],BOOK)
        assert sha(a.tobytes()) in [r['pixels'] for r in base['cases'][k]['records']]
        assert sha(b.tobytes()) in [r['pixels'] for r in results['native'] if r['prompt']==p and r.get('pattern')==z]
        possible=data['variable'];seen=data['witness'];other=(decode(extreme,BOOK)!=a).any(axis=0)&~seen
        assert not (other&~possible).any()
        field=np.empty((128,192,3),dtype='u1');field[:]=ground
        field[possible]=plum;field[other]=MINT;field[seen]=GOLD
        y=159+k*stride
        pen.line((24,y,w-24,y),fill=RULE)
        text(24,y+10,p.capitalize(),20,WHITE,True)
        text(425,y+12,f"Locked  {100*(1-possible.mean()):.2f}%    /    changed at least once  {100*(other|seen).mean():.2f}%")
        text(1212,y+12,f"Pair difference  {100*(a!=b).mean():.2f}%")
        for j,img in enumerate([sample(a),field,sample(b),diff(a,b)]):
            im.paste(Image.fromarray(img.repeat(2,0).repeat(2,1)),(24+j*396,y+45))
    for i,(c,label) in enumerate([(ground,'Provably fixed'),(plum,'Unresolved by the bound'),(MINT,'Witnessed in stress tests only'),(GOLD,'Witnessed in ordinary tapes')]):
        x=24+396*i;y=159+3*stride+11
        pen.rectangle((x,y,x+18,y+18),fill=c,outline=RULE)
        text(x+28,y-3,label,17,MUTED)
    im.save(HERE/'reachability.png')
if __name__=='__main__':build()
