"""Prepare local research inputs. Never extract paths from the archive.
Keep pixels, derivatives, weights and the complete attribution file together.
"""
from pathlib import Path
import re,io,hashlib,tarfile,json,collections,os
import numpy as np
from PIL import Image,ImageOps
ROOT=Path(__file__).resolve().parent
CACHE=(Path(os.environ.get('NEURON_STORE','E:/Glyphs/Neuron-Research'))/'flowers') if os.name=='nt' or 'NEURON_STORE' in os.environ else ROOT/'cache'
url='https://storage.googleapis.com/download.tensorflow.org/example_images/flower_photos.tgz'
archive='4c54ace7911aaffe13a365c34f650e71dd5bf1be0a58b464e5a7183e3e595d9c'
sha=lambda b:hashlib.sha256(b).hexdigest()
def put(p,o):p.write_text(json.dumps(o,ensure_ascii=False,indent=1)+'\n',encoding='utf-8',newline='\n')
def read(p):return json.loads(p.read_bytes())
def prep():
    from scipy.fft import dctn
    src=CACHE/'flowers.tgz'
    assert sha(src.read_bytes())==archive
    with tarfile.open(src) as arc:
        license=arc.extractfile('flower_photos/LICENSE.txt').read()
        (CACHE/'LICENSE.txt').write_bytes(license)
        raw=[k for k in license.decode().splitlines() if '.jpg ' in k]
        assert len(raw)==3670 and all(' CC-BY ' in line for line in raw)
        records={k.partition(' ')[0]:k for k in raw}
        seen=set();rows=[];pixels=[];sketch=[];gone=[];missing=[]
        jpeg={t.name.partition('/')[2]:arc.extractfile(t).read() for t in arc if t.isfile() and t.name.partition('/')[2] in records}
        for key in sorted(records):
            line=records[key]
            urlpart=re.search(r'https?://(?:www\.)?flickr.com/photos/([^/\s]+)',line)
            if not urlpart or not('CC-BY by ' in line or ' - by ' in line):
                missing.append(line);continue
            author=urlpart.group(1).lower()
            rec=jpeg.pop(key)
            with Image.open(io.BytesIO(rec)) as im:
                im=ImageOps.exif_transpose(im).convert('RGB')
                a=ImageOps.fit(im,(192,128),method=Image.Resampling.LANCZOS)
                signature=sha(a.tobytes())
                pid=key.partition('/')[2].split('_')[0]
                thumb=np.array(a.convert('L').resize((32,32),Image.Resampling.LANCZOS),dtype='f')
                score=dctn(thumb,norm='ortho')[:8,:8].ravel()[1:]
                ph=score>np.median(score)
                if pid in seen or signature in seen:
                    gone.append(key);continue
                seen.update([pid,signature])
                sketch.append(ph);pixels.append(np.asarray(a))
                rows.append(dict(key=key,id=pid,category=key.partition('/')[0],owner=author,credit=line,sha256=sha(rec),resized=signature,license='CC BY 2.0'))
    # Remove near duplicates before the photographer-disjoint split.
    import scipy.spatial.distance as sp
    z=np.array(sketch)
    dist=sp.pdist(z,'hamming')
    pair=np.transpose(np.nonzero(np.triu(sp.squareform(dist)<=5.01/z.shape[1],1)))
    reject=set()
    for i,j in pair:
        if i in reject:continue
        reject.add(j)
    for j in sorted(reject,reverse=True):
        gone.append(rows[j]['key']);rows.pop(j);pixels.pop(j)
    for j,r in enumerate(rows):
        r.update(index=j,split='test' if int(sha(('flower-07/'+r['owner']).encode())[:5],16)%8==0 else 'train')
    assert len(rows)>3200
    data=np.stack(pixels)
    def halves(t):return {i['owner'] for i in rows if i['split']==t}
    assert not halves('test')&halves('train')
    report=dict(source=url,sha256=archive,original=len(raw),fitted=sum(i['split']=='train' for i in rows),reserved=sum(i['split']=='test' for i in rows),excludedNoCredits=missing,duplicates=gone,trainAuthors=len(halves('train')),testAuthors=len(halves('test')),transform='EXIF orientation, RGB conversion, Lanczos centered crop to 192x128',counts=dict(collections.Counter(i['split']+' '+i['category'] for i in rows)),pixelHash=sha(data))
    put(CACHE/'rows.json',rows);put(CACHE/'index.json',report)
    np.save(CACHE/'pixels.npy',data)
    print({k:v if not isinstance(v,list) else len(v) for k,v in report.items()})
if __name__=='__main__':prep()
