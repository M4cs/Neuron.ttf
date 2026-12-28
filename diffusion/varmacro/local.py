"""Paths, source checks, deterministic RGB data and shared constants for Macro."""
import os,sys,hashlib,tarfile,io,json,math,time,collections
from pathlib import Path
sys.dont_write_bytecode=True
for k in ('OPENBLAS','MKL','NUMEXPR','BLIS','OMP'):os.environ[k+'_NUM_THREADS']='1'
os.environ['CUDA_VISIBLE_DEVICES']=''
import numpy as np
from PIL import Image,ImageOps
import PIL
ROOT=Path('E:/Glyphs/Neuron-Research')
SRC=ROOT/'flowers';CAM=ROOT/'camera';BASE=CAM/'lens';OUT=ROOT/'macro'
RUN=os.environ.get('NEURON_MACRO_RUN','')
if RUN:
    import re
    assert re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]*',RUN)
    OUT=OUT/RUN
    OUT.mkdir(exist_ok=True,parents=True)
ARCHIVE='4c54ace7911aaffe13a365c34f650e71dd5bf1be0a58b464e5a7183e3e595d9c'
TTF='7acc2a9e40f4ff86d1157c8e36b79f553fd18ccde77414d8c1904ba66c81c868'
K=12288;W=96;H=64
def sha(x):return hashlib.sha256(x).hexdigest()
def filehash(path):
    h=hashlib.sha256()
    with path.open('rb')as f:
        while block:=f.read(1024*1024):h.update(block)
    return h.hexdigest()
def read(file):return json.loads(file.read_bytes())
def put(file,data):
    file.write_bytes((json.dumps(data,sort_keys=True,indent=1,allow_nan=False)+'\n').encode())
def load():
    archive=SRC/'flowers.tgz'
    assert filehash(archive)==read(SRC/'index.json')['sha256']==ARCHIVE
    assert filehash(BASE/'Latent.ttf')==TTF
    split=read(SRC/'rows.json')
    train=[r for r in split if r['split']=='train']
    held=[r for r in split if r['split']=='test']
    assert len(train)==3125 and len(held)==527 and not {r['owner']for r in train}&{r['owner']for r in held}
    for k,r in enumerate(split):
        assert r['index']==k and r['split']==('test' if int(sha(('flower-07/'+r['owner']).encode())[:5],16)%8==0 else 'train')
    corpus=read(CAM/'corpus.json')
    book=np.fromfile(BASE/'decoder.u8','u1').reshape(K,4)
    spec=read(BASE/'codec.json');pal=np.array(spec['palette'],'u1')
    assert spec['projection']==sha(book)==corpus['decoder']==read(BASE/'prior.json')['decoder']
    assert corpus['ids']==[r['index']for r in train]and corpus['k']==K and corpus['split']=='train'
    assert len(pal)==255 and pal.shape==(255,3)
    assert (BASE/'TF-FLOWERS-CREDITS.txt').read_bytes()==(SRC/'LICENSE.txt').read_bytes()
    return train,held,spec,book,pal
def images(records,split):
    # Restrict archive decoding to the current split before reading each JPEG.
    assert split in ('train','test') and all(r['split']==split for r in records)
    if split=='test':
        assert read(OUT/'locked.json')['projection']==filehash(OUT/'decoder.u8')
    whitelist={'flower_photos/'+r['key']:(k,r)for k,r in enumerate(records)}
    assert len(records)==len(whitelist)
    with tarfile.open(SRC/'flowers.tgz','r:gz')as f:
        license=f.extractfile('flower_photos/LICENSE.txt').read()
        assert license==(SRC/'LICENSE.txt').read_bytes()
        credits=set(license.decode().splitlines())
        for member in f:
            if member.name not in whitelist:continue
            assert member.isfile()
            k,r=whitelist.pop(member.name)
            assert r['credit']in credits
            b=f.extractfile(member).read()
            assert sha(b)==r['sha256']
            with Image.open(io.BytesIO(b))as im:
                rgb=ImageOps.exif_transpose(im).convert('RGB')
                low=np.asarray(ImageOps.fit(rgb,(192,128),method=Image.Resampling.LANCZOS))
                assert sha(low)==r['resized']
                hi=np.asarray(ImageOps.fit(rgb,(384,256),method=Image.Resampling.LANCZOS))
                yield k,r,low,hi,rgb.size
    assert not whitelist
def blocks(x,b):
    return x.reshape(H,b,W,b,3).transpose(0,2,1,3,4).reshape(H*W,b*b,3)
def render(table,ids):
    n=table.shape[1];b=math.isqrt(n)
    assert n==b*b
    colors=table[ids]
    return colors.reshape(H,W,b,b,3).transpose(0,2,1,3,4).reshape(H*b,W*b,3)
def repeated(book):
    z=book.reshape(-1,2,2)
    return np.repeat(np.repeat(z,2,axis=1),2,axis=2).reshape(K,16)
