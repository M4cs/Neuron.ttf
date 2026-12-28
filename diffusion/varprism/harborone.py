"""Swap only the fourth tape character within the two requested Harbor pairs."""
from harbortierproof import *
SWAP=LAB/'one-digit'
PAIRS=[(0,19),(19,0),(2,20),(20,2)]
def run():
    assert not SWAP.exists()
    checks()
    iris=Iris('lumen/harbor',False)
    fonts,tables,meta,tt=load(iris)
    p=read(PROOF/'report.json')
    assert p['fonts']==meta and p['tables']==tt
    lines=(PROOF/'inputs.txt').read_text().splitlines()
    rows=[];inputs=[];rgb=[]
    previous=np.fromfile(PROOF/'compare.rgb','u1').reshape(21,3,256,384,3)
    for i,j in PAIRS:
        a,b=lines[i],lines[j];cut=a.index('|')+4
        line=a[:cut]+b[cut]+a[cut+1:]
        assert sum(x!=y for x,y in zip(a,line))==1 and len(a)==len(line)
        assert a.split('|')[0]==b.split('|')[0] and a[cut]!=b[cut]
        inputs.append(line)
        old=list(iris.sample(a))[-1][0];trajectory=[]
        for step,(z,_)in enumerate(iris.sample(line)):
            snaps=[capture(f,line,step) for f in fonts]
            assert len({v[3:]for v in snaps})==1
            for (state,pixels,ms,glyph,pos),table in zip(snaps,tables):
                assert np.array_equal(state,z) and np.array_equal(pixels,decode(z,table))
            trajectory.append(dict(step=step,ids=glyph,pos=pos,tokens=sha(z),pixels=[sha(v[1])for v in snaps]))
        r=p['rows'][i];s=p['rows'][j]
        assert iris.choices==s['choices']and iris.choices['style']==r['choices']['style']
        assert all(u!=v for u,v in zip(iris.choices['states'],r['choices']['states']))
        triplet=np.stack([iris.palette[a[1]].repeat(scale,0).repeat(scale,1)for a,scale in zip(snaps,[4,2,1])])
        rgb.append(triplet)
        change=lambda num:[int((triplet[k,::sc,::sc]!=previous[num,k,::sc,::sc]).any(2).sum())for k,sc in enumerate([4,2,1])]
        rows.append(dict(original=i,reference=j,prompt=r['prompt'],seed=r['seed'],fromChar=a[cut],toChar=b[cut],
            originalPrefix=a[cut-3:cut+5],editedPrefix=line[cut-3:cut+5],choices=iris.choices,tape=sha(line.encode()),
            changedTokens=int((z!=old).sum()),changedPixels=change(i),sameRouteOtherNoise=change(j),trajectory=trajectory))
        print(rows[-1]['prompt'],r['seed'],a[cut],b[cut],rows[-1]['changedTokens'],change(i),flush=True)
    SWAP.mkdir();notices(SWAP,SRC)
    np.stack(rgb).tofile(SWAP/'compare.rgb')
    (SWAP/'inputs.txt').write_bytes(('\n'.join(inputs)+'\n').encode())
    put(SWAP/'report.json',dict(fonts=meta,original=digest(PROOF/'report.json'),inputs=digest(SWAP/'inputs.txt'),
        rgb=digest(SWAP/'compare.rgb'),nativeCalls=4*3*17,rows=rows))
if __name__=='__main__':run()
