"""Package an unchanged TTF as WOFF2 for the browser and gzip for byte-exact downloads."""
from pathlib import Path
from fontTools.ttLib import TTFont
import sys,gzip,time,hashlib
def package(source, folder):
    folder.mkdir(parents=True,exist_ok=True)
    g=folder/'Neuron-XL.ttf.gz'
    w=folder/'Neuron-XL.woff2'
    data=source.read_bytes()
    now=time.time()
    with open(g,'wb') as out:
        with gzip.GzipFile(fileobj=out,filename='',mode='wb',mtime=0,compresslevel=9) as dest:dest.write(data)
    assert gzip.decompress(g.read_bytes())==data
    print('gzip bytes',g.stat().st_size,'s',time.time()-now,flush=True)
    font=TTFont(source,recalcTimestamp=False,lazy=True,recalcBBoxes=False)
    font.flavor='woff2'
    from fontTools.ttLib.woff2 import WOFF2FlavorData
    font.flavorData=WOFF2FlavorData(transformedTables=set())
    font.save(w)
    other=TTFont(w,recalcTimestamp=False,lazy=True,recalcBBoxes=False)
    for tag in font.reader.keys():
        if tag!='head':assert font.reader[tag]==other.reader[tag],tag
    print('WOFF2 lossless program',w.stat().st_size,'s',time.time()-now,flush=True)
    for p in (g,w):print(p.name,hashlib.sha256(p.read_bytes()).hexdigest())
if __name__=='__main__':
    base=Path(__file__).resolve().parent/'out'
    package(base/'Neuron.ttf',Path(sys.argv[1]) if len(sys.argv)>1 else base)
