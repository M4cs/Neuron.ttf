"""Invoke the existing compiler using only the verified Lens prior and learned TRAIN projection."""
from local import *
import subprocess
if __name__=='__main__':
    assert not (OUT/'Latent.ttf').exists()and not (OUT/'LatentTrace.ttf').exists()
    m=read(OUT/'locked.json')
    assert m['projection']==filehash(OUT/'decoder.u8') and m['codec']==filehash(OUT/'codec.json')
    assert filehash(BASE/'Latent.ttf')==TTF
    compiler=Path(__file__).resolve().parent.parent/'latent/build.mjs'
    subprocess.run(['node','--max-old-space-size=8192',str(compiler),str(BASE),str(BASE),
            '--projection='+str(OUT),'--layers','--pair','--trace'],check=True)
