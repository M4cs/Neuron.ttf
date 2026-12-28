"""Exact byte-budget control for the original noncompact four-plane compiler.

The even center determines every pixel's design. Reuse the existing left-wing
quantile patterns and make their random choice immaterial to the field address.
Only needed as a fair measurement control for the older compiler.
"""
from wide_fidelity_count import *

class SameBudget(FidelityFitter):
    def local_model(self,raw):
        proj,even,bridge,wings,support=super().local_model(raw)
        assert self.locked and self.direction.max()==4
        # The source compiler shares lookup patterns for the left wing only.
        # Its original 31:1 and 1:31 rows avoid additional completion patterns.
        wings[0,0,31]=1
        wings[1,0,0]=0
        bridge[:]=np.arange(2)[None,:,None]
        return proj,even,bridge,wings,support
    def spatial(self,proj):
        ids=self.project(proj)
        # For wing L and center C, [L,C,C,C,C,L] is the only reachable path.
        # Regions 0-3 read the right bit, region 4 the left. Both equal C.
        return np.where(self.direction==4,ids[[0,0,1,1]],ids[[0,1,0,1]]).astype('<u2')

def run(key):
    out=STUDY/key
    assert out.parent==STUDY and key.isalnum() and not out.exists()
    rows,batch,provenance=native.bank(DATA)
    provenance['fidelity']=dict(method='same-budget',parameters=LOCKED,
          fit=sha(Path(__file__).with_name('wide_fidelity.py')),experiment=sha(Path(__file__)))
    native.Fitter=lambda threads:SameBudget(threads,**LOCKED)
    native.build(out,rows,batch,provenance,2,bank_dir=DATA)
    initial=read(BASE/'wide-built.json')
    info=read(out/'wide-built.json')
    print({k:int(info[k])-int(initial[k])for k in ('bytes','GSUB','glyphs','passes','lookups')},flush=True)
    ref=Iris(STUDY/'coherent',False)
    trial=Iris(out,False)
    assert np.array_equal(trial.r[:4*608],ref.r[:4*608])
    assert np.array_equal(trial.draw,ref.draw)
    assert np.array_equal(trial.decoder,ref.decoder)
    assert np.array_equal(trial.palette,ref.palette)
    rows=[];cases=[]
    for i,prompt in enumerate(ref.prior['prompts'][19:]):
        a=608+i
        assert ref.b['even'][a]==trial.b['even'][a]
        for center in range(2):
            lo=2*a+center
            assert trial.b['wings'][lo][1]==[lo]*32
            assert trial.b['bridge'][lo]==[[a*2]*32,[a*2+1]*32]
            for outside in range(2):
                sequence=[outside,center,center,center,center,outside]
                pairs=[4*a+2*u+v for u,v in zip(sequence,sequence[1:])]
                f=np.choose(trial.directions,trial.r[pairs])
                assert np.array_equal(f,ref.r[4*a+3*center])
                cases.append([i,center,outside,sha(f)])
        for seed in [0,1,8]:
            line=ref.text(prompt,seed)
            assert trial.text(prompt,seed)==line
            _,expected=list(ref.sample(line))[-1]
            pix=native_frame(trial,line)
            assert np.array_equal(pix,ref.palette[expected])
            rows.append(dict(prompt=prompt,seed=seed,tape=sha(line.encode()),pixels=sha(pix)))
    for row in read(SRC/'plain/checks/native.json')['cases']:
        line=trial.text(row['prompt'],row['seed'])
        _,expected=list(ref.sample(line))[-1]
        pix=native_frame(trial,line)
        assert np.array_equal(pix,ref.palette[expected]) and sha(line.encode())==row['sha256']
        rows.append(dict(prompt=row['prompt'],seed=row['seed'],tape=sha(line.encode()),pixels=sha(pix)))
    write(out/'same-budget.json',dict(initial=initial,candidate=info,reference=sha(STUDY/'coherent/Latent.ttf'),
                                       fields=cases,checks=rows))
    print(len(cases),'reachable fields and',len(rows),'TTF checks passed',flush=True)
    assert all(info[k]==initial[k]for k in ('bytes','GSUB','glyphs','passes','lookups'))

if __name__=='__main__':
    with threadpool_limits(limits=1):run(sys.argv[1])
