"""Inspect source anatomy against actual rendered marks. Reference is an evaluation-only path."""
from varschedule import *
import varplume as plume
import varfur as fur
def check_target(plan,record):
    a,w,n,seed=record;body=plan['people'][a];world=plan['worlds'][w];heads,scenes=corpus()
    assert body['kind']=='feathers'
    row=plume.controls(body)
    assert row['split']=='train'
    back,front,anchors=plume.render_train(row)
    face=birds.place(heads[n][body['slot']%3],*body['anchors']['face'])
    hero=motion.composite(back,face,front)
    bg=scenes[tuple(world[k] for k in ['setting','layout','light','variant'])]
    return np.where(hero!=16,hero,bg),hero!=16,face!=16
def comparison(name,other='varwings',path=None):
    model=Sampler(OUT/name,OUT/name,trace=False);old=Sampler(OUT/other,OUT/other,trace=False)
    plan=get(OUT/(name+'-source')/'plan.json')
    d=ROOT.parent/'vareval'/name;d.mkdir(exist_ok=True,parents=True)
    views=[(CASE,0),(CASE,2),(CASE,21),('a parrot surfing on a beach at sunset',1),('a penguin cycling in a forest',2),('a duck riding a motorcycle in a valley',3)]
    labels=['Earlier font · '+other,'New font · '+name,'Matched artwork · reference']
    out=Image.new('RGB',(1209,74+len(views)*310),'#f7f5ed')
    pen=ImageDraw.Draw(out);pal=np.uint8(model.meta['palette'][:16])
    for j,line in enumerate(labels):pen.text((18+j*396,17),line,font=font(22,True),fill='#b74014' if j==1 else '#1b1c1a')
    report=[]
    for i,(text,seed) in enumerate(views):
        record={};imgs=[];g=model.prior['composition']
        for key,m in [(other,old),(name,model)]:
            inp=m.text(text,seed)
            pix=m.font.shape(inp,m.steps);assert np.array_equal(pix,list(m.sample(inp))[-1][1])
            record[key]=sha256(pix.tobytes()).hexdigest();imgs.append(pix)
        n,_,_=model.parse.flex.attachment(text)
        a,w=select(g,*model.parse(text),seed%32)
        ref,ink,face=check_target(plan,[a,w,n,seed])
        record.update(text=text,seed=seed,actor=a,place=w,noun=n,line=sha256(inp.encode()).hexdigest(),agreement=float((ref==pix).mean()),
                      foregroundAgreement=float((ref[ink]==pix[ink]).mean()),faceAgreement=float((ref[face]==pix[face]).mean()))
        report.append(record)
        pen.text((18,65+i*310),text.capitalize()+'    ·    seed '+str(seed),font=font(18,True),fill='#1b1c1a')
        for j,pic in enumerate(imgs+[ref]):
            im=Image.fromarray(pal[pic]).resize((384,256),Image.Resampling.NEAREST)
            out.paste(im,(18+j*396,96+i*310))
    out.save(d/'anatomy.png');put(d/'anatomy.json',report)
    proofgrid(d,model,[(CASE,i) for i in (0,1,2,3,7,12,15,19,20,21,24,26)],'pelicans')
    print('TTF pair verified',d)
if __name__=='__main__':comparison(sys.argv[1])
