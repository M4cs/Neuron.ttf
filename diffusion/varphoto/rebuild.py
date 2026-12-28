"""Recompile a copy of a local profile. Originals remain untouched.
The caller supplies only the local model key. No network or photos required.
"""
from numerical import *
import shutil,subprocess,tempfile
def rebuild(key):
    home=(PH/key).resolve()
    assert home.is_relative_to(PH.resolve()) and (home/'Latent.ttf').is_file()
    sig=sha((home/'Latent.ttf').read_bytes())
    tmp=PH/'rebuilds'
    tmp.mkdir(exist_ok=True)
    d=Path(tempfile.mkdtemp(prefix=home.name+'-'+sig[:9]+'-',dir=tmp))
    for k in ['codec.json','prior.json','direction.u16','world.u16','clusters.u16','decoder.u8','decoder.u16',
              'transition.u16','sampler.json','tilebook.u16','tiled.u16','TF-FLOWERS-CREDITS.txt','COMMONS-CREDITS.txt','LICENSE-Metadata.txt']:
        if (home/k).exists():shutil.copyfile(home/k,d/k)
    compiler=ROOT.parent/'latent/build.mjs'
    with (d/'compile.log').open('wb') as f:
        subprocess.run(['node','--max-old-space-size=5400',str(compiler),str(d),str(d),'--layers','--pair','--trace'],stdout=f,stderr=subprocess.STDOUT,check=True)
    files={}
    for k in ['Latent.ttf','LatentTrace.ttf','Latent.json']:
        same=(d/k).read_bytes()==(home/k).read_bytes()
        assert same,k
        files[k]=sha((d/k).read_bytes())
    model=Iris(d)
    for phrase in model.prior['prompts']:
        model.test(model.text(phrase,39),steps=[0,7,16])
    stamp=dict(source=key,digests=files,checkpoints=3*len(model.prior['prompts']),compiler=sha(compiler.read_bytes()))
    put(d/'identical.json',stamp)
    print(d.name,'exact',len(files),'hashes',stamp['checkpoints'],'frames',sig,flush=True)
if __name__=='__main__':
    for k in sys.argv[1:]:rebuild(k)
