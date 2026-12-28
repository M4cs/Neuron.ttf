"""A 96px projection using nearest mean colour for each learned 2x2 token.
Keep the latent tape, model and glyph stream unchanged across resolutions."""
from numerical import *
import shutil
def make(key):
    src=PH/key
    dst=PH/(key+'96')
    dst.mkdir(exist_ok=True)
    m=read(src/'codec.json')
    p=read(src/'prior.json')
    raw=(src/'decoder.u8').read_bytes()
    assert m['width']==192 and m['block']==2 and sha(raw)==p['decoder']
    colors=np.array(m['palette'],'f')
    patches=colors[np.frombuffer(raw,'u1').reshape(-1,4)]
    x=patches.mean(1)
    z=((x[:,None,:]-colors[None])**2).sum(-1).argmin(1).astype('u1')
    z.tofile(dst/'decoder.u8')
    m.update(width=96,height=64,block=1,source=dict(ledger=m.get('inputRows'),decoder=p['decoder']),projection=sha(z),latentCodes=m['codes'])
    if 'inputRows' not in m:m['source'].pop('ledger')
    put(dst/'codec.json',m)
    # Reference files for the standalone Python verifier. The shaper uses
    # only the generated TrueType binary and the unchanged input string.
    for q in ['components.json','world.u16','prior.json','clusters.u16','direction.u16','sampler.json','transition.u16','TF-FLOWERS-CREDITS.txt','picks.json']:
        if (src/q).exists():shutil.copyfile(src/q,dst/q)
    print('96 projection',len(z),'ids',sha(z))
def verify(key):
    from fontTools.ttLib import TTFont
    a=Iris(key,False)
    b=Iris(key+'96',False)
    def checks(x):
        with TTFont(x.font.path,lazy=True) as f:
            return {k:sha(f.reader[k]) for k in ('GSUB','GPOS','GDEF')}
    same=checks(a)
    assert same==checks(b)
    n=0
    grid=[]
    for prompt,seed in read(a.d/'picks.json')[:5]:
        line=a.text(prompt,seed)
        assert b.text(prompt,seed)==line
        for j,((z1,_),(z2,expected)) in enumerate(zip(a.sample(line),b.sample(line))):
            assert np.array_equal(z1,z2)
            actual=b.font.shape(line,j)
            assert np.array_equal(actual,expected)
            n+=1
        grid.append(b.palette[actual])
    Image.fromarray(np.concatenate(grid,axis=1)).resize((1440,192),Image.Resampling.NEAREST).save(b.d/'strip.png')
    put(b.d/'tier-check.json',dict(font=sha(b.font.path.read_bytes()),identical=same,frames=n,latentIdentical=True,sameText=True,projection=sha((b.d/'decoder.u8').read_bytes())))
    print(n,'exact frames. Same GSUB, GPOS and GDEF',same)
if __name__=='__main__':(verify if '--verify' in sys.argv else make)(sys.argv[1])
