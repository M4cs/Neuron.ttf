"""Freeze or verify reproducibility metadata without altering the decoder or the data."""
from local import *
HERE=Path(__file__).resolve().parent
OUTPUTS='''codec.json coefficients.npy decoder.u8 evaluation.json held-detail.png held-tokens.npy held.jsonl held.png held.rgb inputs.txt Latent.json Latent.ttf LatentTrace.ttf LICENSE.txt locked.json mass.npy mean.npy native-detail.png native-scenes.png native.json native.png native.rgb SHEET-CREDITS.txt TF-FLOWERS-CREDITS.txt train-rows.json training.json training.npz ceiling.json'''.split()
SOURCE='''codec.json decoder.u8 Latent.json Latent.ttf sampler.json prior.json clusters.u16 direction.u16 transition.u16 world.u16'''.split()
def verify():
    n=read(OUT/'native.json');e=read(OUT/'evaluation.json');m=read(OUT/'locked.json')
    assert n['font']==e['macro']==filehash(OUT/'Latent.ttf') and n['original']==TTF
    assert n['decoder']==m['projection']==e['decoder']==filehash(OUT/'decoder.u8')
    assert m['layers']==n['layers']<=65535 and m['codec']==filehash(OUT/'codec.json')
    assert e['locked']==filehash(OUT/'locked.json')and e['records']==filehash(OUT/'held.jsonl')
    assert e['samples']['data']==filehash(OUT/'held.rgb') and n['inputs']==filehash(OUT/'inputs.txt')
    assert n['rgb']==filehash(OUT/'native.rgb') and n['steps']==10*17
    assert e['all']['n']==527 and read(OUT/'training.json')['records']==3125
    assert e['all']['macroMinus']['repeat']['psnr']['wins']==524
    assert e['all']['macroMinus']['bicubic']['psnr']['wins']==1
    assert filehash(OUT/'LICENSE.txt')==filehash(SRC/'LICENSE.txt')
    scripts=(HERE/'include.txt').read_text('utf8').splitlines()
    others=['../varphoto/numerical.py','../varphoto/data.py','../latent/build.mjs','../latent/decoder.mjs',
              '../latent/infer.py','../latent/check.py','../latent/columnpack.mjs','../latent/composer.mjs']
    def stamps(root,files):return {x:filehash(root/x)for x in files}
    record=dict(archive=ARCHIVE,scripts=stamps(HERE,scripts),related=stamps(HERE,others),
         artifacts=stamps(OUT,OUTPUTS),lens=stamps(BASE,SOURCE),
         camera=stamps(CAM,['tokens.npy','corpus.json']),photos=stamps(SRC,['rows.json','LICENSE.txt','index.json']))
    path=OUT/'seal.json'
    if path.exists():assert record==read(path),'Evidence changed'
    else:put(path,record)
    print('Verified',len(OUTPUTS),'artifacts',len(scripts),'local sources',filehash(path))
if __name__=='__main__':verify()
