"""Pack a verified run as a lossless WOFF2 with untransformed TrueType tables."""
import hashlib, json, shutil, sys, re
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.ttLib.woff2 import WOFF2FlavorData
HERE=Path(__file__).resolve().parent
LAT=HERE.parent/'latent'/'detail'
QA=HERE.parent/'vareval'
OUT=HERE/'out'
CACHE=HERE/'cache'
def h(x):return hashlib.sha256(x).hexdigest()
def get(path):return json.loads(path.read_bytes())
def save(path,obj):path.write_bytes((json.dumps(obj,indent=2,sort_keys=True)+'\n').encode())
def transport(key):
    assert re.fullmatch('[a-z0-9]+',key)
    CACHE.mkdir(exist_ok=True)
    ref=LAT/key/'Latent.ttf'
    pin=get(QA/key/'run.json')
    assert pin['sourceHashes']['ttf']==h(ref.read_bytes())
    assert pin['nativeFrames']==80 and pin['panel']==h((QA/'panel.json').read_bytes())
    f=CACHE/(key+'.woff2')
    manifest=CACHE/(key+'.json')
    ready=get(manifest) if manifest.exists() else {}
    if not f.is_file() or ready.get('woff2')!=h(f.read_bytes()) or ready.get('ttf')!=pin['sourceHashes']['ttf']:
        if key=='unified':
            shutil.copyfile(HERE.parent/'uniweb/unified/site/Neuron-Unified-192.woff2',f)
        else:
            with TTFont(ref,lazy=True,recalcTimestamp=False) as font:
                font.flavor='woff2'
                font.flavorData=WOFF2FlavorData(transformedTables=set())
                font.save(f,reorderTables=False)
    with TTFont(ref,lazy=True,recalcTimestamp=False) as a,TTFont(f,lazy=True,recalcTimestamp=False) as b:
        assert set(a.reader.keys())==set(b.reader.keys())
        for table in a.reader.keys():
            x,y=a.reader[table],b.reader[table]
            if table=='head':
                assert x[:8]+x[12:16]+x[17:]==y[:8]+y[12:16]+y[17:] and y[16]==(x[16]|8)
            else:assert x==y,table
    info=dict(name=key,ttf=pin['sourceHashes']['ttf'],bytes=ref.stat().st_size,woff2=h(f.read_bytes()),transport=f.stat().st_size)
    save(manifest,info)
    print(key,info['bytes'],info['transport'],flush=True)
    return info,f.read_bytes()
if __name__=='__main__':
    for key in sys.argv[1:]:transport(key)
