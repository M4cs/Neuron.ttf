"""Compare prompt-only outputs against fitted *training* means to see how
much variation local quantization adds. This is not a held-out accuracy test.
"""
from compare import *
import shutil
def compare_native(report,source,models,tally=8):
    out=PH/'comparisons'/report;out.mkdir(exist_ok=True,parents=True)
    d=PH/'lumen'/source
    meta=read(d/'result.json')
    n=meta['n'];labels=meta['classes']
    count=min(n,tally)
    targets=np.stack([np.load(d/f'latent{j:03}.npy').mean(1).astype('f') for j in range(count)],axis=1).reshape(-1,64,96,3)
    probes=[('a sunset',0),('a waterfall',1),('a daisy',2),('a forest',0),('a red panda',3),('a rose',0),('an airplane',1),('a beach',1)]
    canvas=Image.new('RGB',(15+396*len(models),136+296*len(probes)),'#121b21')
    p=ImageDraw.Draw(canvas)
    def write(x,y,q,size=18,c='#f5f7f7'):p.text((x,y),q,font=typography(size,True),fill=c)
    write(15,11,'Neuron.ttf    /    Local sampling only',28)
    write(15,54,'Same native text and seed, same spatial model and decoder',17,'#94dfca')
    values=[]
    for idx,key in enumerate(models):
        model=Iris('lumen/'+key,False)
        labelsIn=model.prior['prompts']
        stamps=[sha((model.d/t).read_bytes()) for t in ['prior.json','clusters.u16','decoder.u16','direction.u16']]
        if idx==0:original=stamps
        else:assert stamps==original
        conf=read(model.d/'sampler.json')
        x=15+idx*396
        label='Reference posterior' if not conf.get('scale') else 'Color drift scale '+str(conf['scale'])
        write(x,84,label)
        photos=[];rewritten=[];cross=[];texts=[]
        for i,s in enumerate(labelsIn):
            for j in range(count):
                line=model.text(s,j);texts.append(sha(line.encode()))
                z,symbols=list(model.sample(line))[-1]
                assert model.choices['style']==n*i+j
                photo=model.palette[symbols]
                photos.append(photo)
                if (s,j) in probes:
                    written=model.font.shape(line,16)
                    assert np.array_equal(written,symbols)
                    y=115+296*probes.index((s,j))
                    canvas.paste(Image.fromarray(model.palette[written]).resize((384,256),Image.Resampling.NEAREST),(x,y))
                    write(x,y+262,s+'    /    '+str(j),15)
                # Re-use original order, region states and location, swap only the
                # final local draw per site, and compare to a no-neighbor control.
                cut=line.index('|')+1+model.meta['prefix']
                independent=model.text(s,j+4096)
                symbols2=list(line);symbols2[cut+1:-1:2]=independent[cut+1:-1:2]
                z2,image2=list(model.sample(''.join(symbols2)))[-1]
                rewritten.append(float(np.mean(z2!=z)))
                originalTable=model.draw
                model.draw=np.broadcast_to(originalTable[:,:1],originalTable.shape)
                z0,symbols0=list(model.sample(line))[-1]
                model.draw=originalTable
                cross.append(float(np.mean(z!=z0)))
        if idx==0:assert len(set(texts))==len(texts);expected=texts
        else:assert texts==expected
        a=np.array(photos,dtype='f')
        t=a.reshape(len(a),64,2,96,2,3).mean((2,4))
        luma=np.array([.299,.587,.114],'f')
        fine=a@luma
        blur=gaussian_filter(fine,(0,.95,.95))
        gradient=np.abs(np.diff(fine,axis=2)).mean()
        y=targets@luma
        q=t@luma
        res=dict(key=key,teacherCenterRMSE=float(np.sqrt(np.mean((t-targets)**2))),
            teacherCenterSSIM=float(ssim(q,y).mean()),meanAbsGradient=float(gradient),
            highPassRMSE=float(np.sqrt(np.mean((fine-blur)**2))),posterior=conf,
            patchChangeFromNewFinalQuantile=float(np.mean(rewritten)),
            patchChangeRemovingNeighbors=float(np.mean(cross)),
            ms=float(np.median(model.font.times)),ttf=(model.d/'Latent.ttf').stat().st_size,role='fit to train generation centers only')
        print(key,{k:round(v,4) for k,v in res.items() if isinstance(v,float)},flush=True)
        values.append(res);del model
    write(15,canvas.height-18,'TF Flowers CC BY 2.0   ·   Commons CC0   ·   See accompanying credits.',13,'#90b7b9')
    canvas.save(out/'native.png')
    put(out/'results.json',dict(fittedMeans=True,frames=len(targets),native=probes,cases=len(texts),hashes=expected,results=values))
    for k in ['COMMONS-CREDITS.txt','TF-FLOWERS-CREDITS.txt','LICENSE-Metadata.txt']:shutil.copyfile(PH/'lumen'/models[0]/k,out/k)
if __name__=='__main__':compare_native(sys.argv[1],sys.argv[2],sys.argv[3:])
