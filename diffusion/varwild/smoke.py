"""Small cache audit. Only allow-listed media links and CC0 records."""
from catalog import *
from labels import LICENSE
from PIL import Image,ImageOps
import io
def photo(row,limit=12_000_000):
    url=row['url']
    assert re.fullmatch(r'https://pd12m\.s3\.us-west-2\.amazonaws\.com/images/[a-f0-9-]{36}\.jpeg?',url) and row['source']=='Wikimedia Commons' and row['license']==LICENSE
    start=time.perf_counter()
    with requests.get(url,stream=True,timeout=(10,26),allow_redirects=False) as f:
        if f.status_code!=200:return ('http',f.status_code)
        length=int(f.headers.get('content-length',0))
        if length>limit:return ('oversize',length)
        b=f.raw.read(limit+1)
    if len(b)>limit:return ('oversize',len(b))
    if hashlib.md5(b,usedforsecurity=False).hexdigest()!=row['md5']:return ('digest',len(b),sha(b))
    with Image.open(io.BytesIO(b)) as im:
        if im.format!='JPEG' or im.size!=(row['width'],row['height']):return ('mismatch',im.size)
        low=ImageOps.fit(ImageOps.exif_transpose(im).convert('RGB'),(192,128),method=Image.Resampling.LANCZOS)
        raw=low.tobytes()
    return ('ok',len(b),sha(b),sha(raw),round(time.perf_counter()-start,1),raw)
if __name__=='__main__':
    import copy
    out=ROOT/'smoke';out.mkdir(exist_ok=True)
    pool=[json.loads(i) for i in (ROOT/'first.jsonl').read_text('utf8').splitlines()]
    calls=[]
    for k in ['cat','dog','train','butterfly','bird','waterfall','mountain','panda','forest','fox','lighthouse','ship']:
        item=next((i for i in pool if i['tag']==k),None)
        if item:calls.append(item)
    with ThreadPoolExecutor(3) as ex:
        for f,item in zip(ex.map(photo,calls),calls):
            if f[0]=='ok':
                Image.frombytes('RGB',(192,128),f[-1]).save(out/(item['tag']+'.png'))
                item['verification']=list(f[:-1])
            else:item['verification']=f
            print(item['tag'],item['verification'][0:2],item['caption'][:67],flush=True)
    put(out/'metadata.json',calls)
