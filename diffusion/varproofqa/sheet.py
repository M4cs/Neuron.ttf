"""Compact review sheet. Match every pictured native case with an actual HarfBuzz capture."""
from native import *
from PIL import Image,ImageDraw,ImageFont
from io import StringIO
import csv
def font(px,bold=False):
    paths=['C:/Windows/Fonts/'+('segoeuib' if bold else 'segoeui')+'.ttf','DejaVuSans'+('-Bold' if bold else '')+'.ttf']
    for p in paths:
        try:return ImageFont.truetype(p,px)
        except OSError:pass
    return ImageFont.load_default()
def layers(name,j,e):
    path=OUT/name
    with np.load(ROOT/(name+str(j)+'.npz')) as file:q=dict(file)
    book=np.fromfile(path/'decoder.u8','u1').reshape(-1,16)
    pal=np.uint8(get(path/'codec.json')['palette'][:16])
    assert e['prompt']==PROMPTS[j]
    same=decode(q['full'][0],book)
    auto=decode(q['full'][np.arange(N),np.arange(N)],book)
    for i,x in enumerate(np.concatenate([auto,same])):
        assert sha(x.tobytes())==e['samples'][i]['final']
    return dict(pal=pal,auto=auto,same=same,mode=decode(q['mode'][0],book),empty=decode(q['masked'][0,-1],book),r=q['r'])
def build():
    out=Image.new('RGB',(1450,1196),'#111620')
    pen=ImageDraw.Draw(out)
    gold='#ffdc95';mint='#72e2cd';smoke='#c0cddb';paper='#fcfcf4'
    def text(x,y,k,px,fill=paper,bold=False):pen.text((x,y),k,font=font(px,bold),fill=fill)
    text(19,10,'What changes when only the noise tape changes?',29,paper,True)
    text(20,54,'Same pose = selector 0. Only the last column changes the selector. Native columns were checked against the shaped fonts.',17,smoke)
    cols=[('Varbeasts','native · tape 15'),('Varstudent','prior mode'),('Varstudent','no neighbors · 15'),('Varstudent','native · tape 0'),('Varstudent','native · tape 15'),('Changed pixels','0 vs 15 · same pose'),('Varstudent','native · seed 15')]
    for j,(a,b) in enumerate(cols):
        text(19+202*j,93,a,17,gold if j in [1,2,5] else mint,True)
        text(19+202*j,116,b,15,smoke)
    stats=get(ROOT/'stats.json')
    e=[get(ROOT/(name+'.json'))['evidence'] for name in FONTS]
    pair=[]
    for j,p in enumerate(PROMPTS):
        y=150+166*j
        a,b=[layers(name,j,r[j]) for name,r in zip(FONTS,e)]
        assert np.array_equal(a['r'],b['r']) and np.array_equal(a['pal'],b['pal'])
        pal=b['pal']
        pair.append(dict(prompt=p,natural=float(np.mean(a['auto']!=b['auto'])*100),fixed=float(np.mean(a['same']!=b['same'])*100)))
        x=stats['varstudent']['prompts'][j]['spread']
        text(20,y,p[0].upper()+p[1:],17,paper,True)
        text(704,y,f"Varstudent   /   16 seeds   /   average changed pixels     {x['fixed']['pixels']:.1f}%  same pose       {x['natural']['pixels']:.1f}%  full seeds",15,smoke)
        delta=b['same'][0]!=b['same'][-1]
        diff=np.where(delta[...,None],np.uint8([253,190,86]),np.uint8([30,39,55]))
        shots=[pal[a['same'][-1]],pal[b['mode']],pal[b['empty']],pal[b['same'][0]],pal[b['same'][-1]],diff,pal[b['auto'][-1]]]
        for c,z in enumerate(shots):out.paste(Image.fromarray(z),(19+c*202,y+27))
    text(19,1150,'Gold headings mark numerical controls and differences. Percentages average all 120 pairs per prompt. The images show one preselected pair.',16,gold)
    out.save(ROOT/'selector-vs-tape.png')
    save('paired.json',dict(prompts=pair,mean={k:float(np.mean([v[k] for v in pair])) for k in ['natural','fixed']}))
    buf=StringIO();writer=csv.writer(buf,lineterminator='\n')
    writer.writerow(['font','prompt','uniqueControls','natural_px','fixed_px','selectorOnly_px','priorModeVsFull_px','maskedModeVsFull_px','noNeighborVsFull_px','priorSampleVsFull_px','timingOnly_px','rollOnly_px','natural_8x8','fixed_8x8','headerLabelVariance','headerCoarseVariance','nearestModeAccuracy'])
    for name in FONTS:
        v=stats[name]
        for s in [*v['prompts'],v['average']]:
            spread=s['spread'];pair=s['paired'];var=s['variance']
            writer.writerow([name,s.get('prompt','Prompt mean'),s['scope']['uniqueConditions'],
                            *[spread[k]['pixels'] for k in ['natural','fixed','headerOnly']],
                            *[pair[k]['pixels'] for k in ['fixedMode','fixedMaskedMode','noNeighbor','hist']],
                            *[spread[k]['pixels'] for k in ['timingOnly','rollOnly']],
                            *[spread[k]['strongCells'] for k in ['natural','fixed']],
                            var['labels']['header'],var['rgb8']['header'],s['classification']['accuracy']])
    (ROOT/'comparison.csv').write_bytes(buf.getvalue().encode())
if __name__=='__main__':build()

