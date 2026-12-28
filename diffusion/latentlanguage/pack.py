"""Store an untransformed WOFF2 and verify every raw font table."""
from pathlib import Path
from hashlib import sha256
from fontTools.ttLib import TTFont
from fontTools.ttLib.woff2 import WOFF2FlavorData
import sys, json

HERE=Path(__file__).resolve().parent
def digest(path):return sha256(path.read_bytes()).hexdigest()
def pack(folder):
    assert folder.is_relative_to(HERE) and folder!=HERE
    src=folder/'Latent.ttf'
    out=folder/'Latent.woff2'
    info=folder/'transport.json'
    source=digest(src)
    old=json.loads(info.read_bytes()) if info.exists() else {}
    if not out.exists() or source!=old.get('source') or digest(out)!=old.get('transport'):
        with TTFont(src,lazy=True,recalcTimestamp=False) as font:
            font.flavor='woff2'
            font.flavorData=WOFF2FlavorData(transformedTables=set())
            font.save(out,reorderTables=False)
    tables=[]
    with TTFont(src,lazy=True,recalcTimestamp=False) as a,TTFont(out,lazy=True,recalcTimestamp=False) as b:
        assert sorted(a.reader.keys())==sorted(b.reader.keys())
        for tag in sorted(a.reader.keys()):
            x,y=a.reader[tag],b.reader[tag]
            if tag=='head':
                assert x[:8]+x[12:16]+x[17:]==y[:8]+y[12:16]+y[17:]
                assert y[16]==(x[16]|8)
            else:
                assert x==y,tag
                tables.append(tag)
    assert source==digest(src)
    result=dict(source=source,transport=digest(out),size=src.stat().st_size,webSize=out.stat().st_size,tables=tables)
    info.write_bytes((json.dumps(result,indent=2)+'\n').encode())
    print(result)

if __name__=='__main__':pack((HERE/sys.argv[1]).resolve())
