"""Paired native ordinary seeds. Show first and largest visual differences."""
from candidates import *
def analyze(case,names):
    configure();init()
    d=PH.parent/'comparisons'/case
    enc=semantics.Encoder()
    data=[];reports={};docs=[]
    for name in names:
        v=read(d/(name+'.json'))
        x=np.load(d/(name+'.npy'))
        assert sha(x)==v['digest'] and x.shape==(2,32,4,128,192,3)
        docs.append(v);data.append(x)
        summary={}
        for j,k in enumerate(['cat','dog']):
            _,s=batch_embed(enc,x[j].reshape(-1,128,192,3))
            col=enc.groups.index(k)
            margin=(s[:,col]-np.delete(s,col,axis=1).max(1)).reshape(32,4)
            diff=np.abs(np.diff(x[j].astype('f'),axis=-2))
            # Crude periodic seam check, sited at the learned row selector boundaries.
            targets=np.array([16,48,80,112,144,176])-1
            seam=diff[:,:,:,targets].mean()
            outside=diff[:,:,:,np.stack([targets-4,targets+4]).ravel()].mean()
            rec=v['summary']['a '+k]
            res=dict(top=int((margin>0).sum()),mean=float(margin.mean()),allFour=int((margin>0).all(1).sum()),borderRatio=float(seam/outside),
                margins=margin.tolist(),coarse=rec['coarse'],distance=rec['changes']['distance']['median'],pairs=int(rec['changes']['distanceAbove05']),
                above12=int(rec['changes']['coarseAbove12']),RMS=rec['changes']['coarse']['median'])
            summary[k]=res
            print(name,k,{a:b for a,b in res.items() if a!='margins'},flush=True)
        reports[name]=summary
    assert [r['text'] for r in docs[0]['rows']]==[r['text'] for r in docs[1]['rows']]
    put(d/('-'.join(names)+'.json'),dict(checks=reports,similarity='SigLIP2 top class out of 31 used for proposal screening, descriptive only',inputs=[m['digest'] for m in docs]))
    for condition in ('first','largest','median'):
        picks=[]
        for j,k in enumerate(['cat','dog']):
            order=np.argsort(docs[-1]['summary']['a '+k]['byMode'])
            idx={'first':[0,1],'largest':order[-2:][::-1],'median':order[15:17]}[condition]
            picks.extend((j,k,int(i)) for i in idx)
        page=Image.new('RGB',(935,68+len(picks)*304+26),'#162027')
        draw=ImageDraw.Draw(page)
        def text(x,y,t,size=14,c='#f2f5f8'):draw.text((x,y),t,fill=c,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',size))
        text(12,8,'Same global mode    /    Four ordinary seeds    /    Final TTFs at 192 × 128',22)
        text(12,38,{'first':'First two modes','largest':'Two largest median color changes, selected on the second row','median':'Two central modes by median color change in the second row'}[condition]+'    ·    Regional choices and fine detail vary together',14,'#8fdfca')
        for t,(j,k,g) in enumerate(picks):
            y=64+304*t
            for b in range(4):text(128+200*b,y,'seed '+str(g+32*b))
            for i,name in enumerate(names):
                pos=y+22+i*133
                text(12,pos+40,'a '+k,15);text(12,pos+62,name.capitalize(),16,'#98ddd4')
                for b,arr in enumerate(data[i][j,g]):page.paste(Image.fromarray(arr),(128+200*b,pos))
        text(10,page.height-24,'Private diagnostic   /   Native HarfBuzz    ·    TF Flowers CC BY 2.0    ·    PD12M Commons CC0    ·    Adjacent credits',13)
        page.save(d/('-'.join(names)+'-'+condition+'.png'))
if __name__=='__main__':analyze(sys.argv[1],sys.argv[2:])
