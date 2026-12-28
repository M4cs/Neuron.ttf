"""Matched in-font action / environment counterfactuals from prompt + a fixed tape."""
from wide_show import *
from numerical import meaning
ROWS=['a sitting fox','a sleeping fox','a walking wolf','a flying pelican','a baby elephant','a sitting frog']
COLUMNS=['beach','city','mountains','autumn','desert']
def compare(a):
    dst=WIDE/verify_name(a.out)
    src=LAB/verify_name(a.model); m=Iris(src,trace=False)
    plan=read(src/'wide-plan.json')
    assert 'combinations' in m.b
    rows=a.rows or ROWS;cols=a.cues or COLUMNS
    rec=[]
    pic=Image.new('RGB',(167+198*len(cols),110+136*len(rows)+56),'#0d1b20')
    d=ImageDraw.Draw(pic)
    d.text((18,7),'Animals   /   Pose and setting in one line of text',font=font(24,True),fill='#fffbef')
    d.text((18,42),'One fixed seed. Each column asks the same font for a different environment. Text is the only input.',font=font(16),fill='#8de6c1')
    for j,cue in enumerate(cols):d.text((153+198*j,77),cue.title(),fill='white',font=font(16,True))
    for i,left in enumerate(rows):
        y=107+136*i
        _,act,k=left.split()
        d.text((17,y+50),left,fill='#fbf4ea',font=font(16,True))
        for j,t in enumerate(cols):
            phrase=left+(' at the 'if t=='beach'else ' in 'if t in ['snow','autumn','fog','rain']else ' in the ')+t
            code=act+'+'+t
            expected=(plan['classes'].index(k),m.b['atmospheres'].index(code)+1)
            assert meaning(m.b,phrase)==expected
            variants=['a '+k+' '+act+' at the '+t,t+' '+k+' '+act]
            assert all(meaning(m.b,z)==expected for z in variants)
            pixels,r=obtain(m,phrase,a.seed)
            r['separateFields']=code in plan['worldCues'].get(k,[])
            r['fallback']=plan['additions'][expected[0]].get('fallbacks',{}).get(code)
            if a.verify:
                for z in variants:
                    assert np.array_equal(obtain(m,z,a.seed)[0],pixels)
            rec.append(r)
            pic.paste(Image.fromarray(pixels),(153+198*j,y))
    dst.mkdir()
    for name in NOTICES:shutil.copyfile(src/name,dst/name)
    g.put(dst/'trials.json',dict(font=sha(src/'Latent.ttf'),inputs=rec))
    scenes=sum(r['separateFields']for r in rec)
    ignored=sum(bool(r['fallback'])for r in rec)
    note=f'192 × 128   /   Seed {a.seed}   /   16 native steps   /   {scenes} recombinations, {len(rec)-scenes-ignored} jointly trained, {ignored} fallback'
    d.text((18,pic.height-45),note,font=font(15),fill='#a1bebc')
    pic.save(dst/'grid.png')
    print(note,'alternative spelling verification',a.verify)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('model');p.add_argument('out')
    p.add_argument('--seed',type=int,default=1)
    p.add_argument('--rows',nargs='+');p.add_argument('--cues',nargs='+')
    p.add_argument('--verify',action='store_true')
    compare(p.parse_args())
