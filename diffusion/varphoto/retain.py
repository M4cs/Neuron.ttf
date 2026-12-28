"""Compare two compiled photographic students with a common full text tape.
This test uses real final TTFs for all subjects and all base mode indices.
"""
from numerical import *
import shutil
from collections import Counter
def compare(names,out,m=32):
    before,after=[Iris('lumen/'+n,False) for n in names]
    source=read(after.d/'components.json')['teacher']
    changes=source['sources']['replacements']
    if 'sources' in (parent:=read(before.d/'components.json')['teacher']):
        old=parent['sources']['replacements']
        assert not set(old)-set(changes)
        changes={k:v for k,v in changes.items() if old.get(k)!=v}
    case=PH/'comparisons'/out
    case.mkdir(exist_ok=True,parents=True)
    for name in ['TF-FLOWERS-CREDITS.txt','COMMONS-CREDITS.txt','LICENSE-Metadata.txt']:shutil.copyfile(after.d/name,case/name)
    expected=read(after.d/'controls.json')['classes']
    checks=[]
    for section in ('direction','world','decoder','transition','independent'):
        file=section+'.u16'
        assert (before.d/file).read_bytes()==(after.d/file).read_bytes()
        checks.append(file)
    for field,v in before.prior.items():
        if field!='ring':assert after.prior[field]==v,field
    byLabel={}
    for field,v in before.b.items():
        if field in ('even','bridge','byScene'):continue
        assert after.b[field]==v,field
    if after.b.get('wings'):
        for j,c in enumerate(expected):
            if c in changes:continue
            for style in range(32*j,32*(j+1)):
                direct=before.b['even'][style]
                assert all(after.b['wings'][i]==[direct[0],direct[2]] for i in (2*style,2*style+1))
    for k in ('even','bridge','byScene','clusters'):
        a,b=(np.asarray(q.b[k] if k!='clusters' else q.r).reshape(len(expected),-1) for q in (before,after))
        eq=(a==b).all(1)
        byLabel[k]=[t for t,f in zip(expected,eq) if not f]
        assert set(byLabel[k])<=set(changes),(k,byLabel[k])
    assert set(byLabel['clusters'])==set(changes)
    labels=after.prior['prompts']
    record=dict(fonts={t:sha((r.d/'Latent.ttf').read_bytes()) for t,r in zip(names,(before,after))},labels=expected,prompts=labels,
                seeds=list(range(m)),changed=changes,sameFiles=checks,changedFields=byLabel)
    f=case/'test.json'
    if f.is_file():assert read(f)==record
    else:put(f,record)
    buffer=np.empty((2,len(labels),m,128,192,3),'u1')
    summary={};hashes=[]
    for j,(name,phrase) in enumerate(zip(expected,labels)):
        rows=[]
        for seed in range(m):
            line=before.text(phrase,seed);assert line==after.text(phrase,seed)
            h=[]
            for u,model in enumerate((before,after)):
                idx=model.font.shape(line,model.steps)
                ref=list(model.sample(line))[-1][1]
                assert np.array_equal(idx,ref),(name,seed,u)
                buffer[u,j,seed]=model.palette[idx];h.append(sha(buffer[u,j,seed]))
            same=h[0]==h[1]
            assert same==(name not in changes),(phrase,seed,h)
            rows.append(dict(seed=seed,text=sha(line.encode()),rgb=h,equal=same))
        hashes.append(rows)
        summary[name]=dict(equal=sum(x['equal'] for x in rows))
        print(name,summary[name]['equal'],'/',m,flush=True)
    np.save(case/'native.npy',buffer)
    pre=buffer[:,[expected.index(k) for k in ('cat','dog')]].reshape(2,2,m,64,2,96,2,3)
    for name,arr in zip(names,pre.mean((4,6)).round().astype('u1')):np.save(case/(name+'.npy'),arr)
    meta=dict(**record,digest=sha(buffer),hashes=hashes,summary=summary,pixels=int(np.prod(buffer.shape[:-1])),
              timing={key:np.percentile(mod.font.times,[50,95]).tolist() for key,mod in zip(names,(before,after))})
    put(case/'result.json',meta)
    print('exact pairs',sum(v['equal'] for v in summary.values()),'timing',meta['timing'],flush=True)
    for n,(group,cols) in enumerate([(['cat','dog'],8),(['car','bird','butterfly'],8),(['cat','dog','car','bird','butterfly'],6)]):
        width=192;height=128
        canvas=Image.new('RGB',(120+(width+5)*cols,119+len(group)*(2*height+40)),'#122127')
        draw=ImageDraw.Draw(canvas)
        def label(x,y,q,size=14,ink='#eff7f5'):draw.text((x,y),q,font=typography(size,True),fill=ink)
        label(14,8,'Neuron.ttf    /    Same prompt and noise    /    Native font output, step 16',23)
        label(14,40,'Each column uses the same seed. All images were shaped by HarfBuzz and matched the numerical reference.',16,'#83dcc2')
        for c in range(cols):label(112+(width+5)*c,65,'Seed '+str(c))
        for i,k in enumerate(group):
            row=expected.index(k)
            top=88+(2*height+40)*i
            for j,t in enumerate(names):
                y=top+(height+6)*j
                label(10,y+37,labels[row],16)
                label(10,y+60,t.capitalize(),16,'#83dcc2' if j else '#b6c9ce')
                for h,x in enumerate(buffer[j,row,:cols]):canvas.paste(Image.fromarray(x),(112+(width+5)*h,y))
        label(12,canvas.height-24,'TF Flowers CC BY 2.0   ·   PD12M Commons CC0   ·   Credits alongside this comparison',13,'#b4d5ce')
        canvas.save(case/('changes'+str(n)+'.png'))
if __name__=='__main__':compare(sys.argv[1:3],sys.argv[3])
