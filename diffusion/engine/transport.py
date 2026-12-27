"""Prepare two verified, local transports for the lab.

The WOFF2 drops only the archival npz. The three gzip parts contain the
full TrueType file including that checkpoint, reassembled in player.mjs.
"""
import gzip, hashlib, io, math, sys, time
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.ttLib.woff2 import WOFF2FlavorData
DIR=Path(__file__).resolve().parents[1]
MAX_FILE=25*1024*1024
def save(path,blob):
    if len(blob)>=MAX_FILE:raise ValueError(f'{path} exceeds the static file limit ({len(blob)} bytes)')
    path.write_bytes(blob)
    print(path.name,len(blob),hashlib.sha256(blob).hexdigest(),flush=True)
def package(source,folder,slug,shards=3):
    if not __debug__:raise RuntimeError('Enable assertions to verify the web font.')
    assert 0<shards<=128
    folder.mkdir(parents=True,exist_ok=True)
    raw=source.read_bytes()
    compressed=gzip.compress(raw,compresslevel=8,mtime=0)
    width=math.ceil(len(compressed)/shards)
    paths=[folder/(slug+'.ttf.gz'+('' if shards==1 else '.'+str(i+1))) for i in range(shards)]
    for i,file in enumerate(paths):save(file,compressed[i*width:(i+1)*width])
    assert gzip.decompress(b''.join(file.read_bytes() for file in paths))==raw
    del compressed
    opts=dict(recalcTimestamp=False,recalcBBoxes=False,lazy=True)
    f=TTFont(io.BytesIO(raw),**opts)
    assert 'DIFW' in f
    del f['DIFW']
    f.flavor='woff2'
    f.flavorData=WOFF2FlavorData(transformedTables=set())
    start=time.perf_counter()
    out=io.BytesIO()
    f.save(out)
    path=folder/(slug+'.woff2')
    save(path,out.getvalue())
    with TTFont(path,**opts) as w, TTFont(source,**opts) as t:
        assert set(w.reader.keys())==set(t.reader.keys())-{'DIFW'}
        for key in w.reader.keys():
            first,second=w.reader[key],t.reader[key]
            if key=='head':
                # WOFF2 checksumming sets bit 11 of flags and adjusts checksum.
                assert (int.from_bytes(first[16:18],'big')^int.from_bytes(second[16:18],'big')) in (0,2048)
                first=first[:8]+first[12:16]+first[18:]
                second=second[:8]+second[12:16]+second[18:]
            assert first==second,key
    print(slug,'lossless layout,',round(time.perf_counter()-start,1),'seconds for WOFF2',flush=True)
if __name__=='__main__':
    if len(sys.argv)==4:
        package(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])
    elif len(sys.argv)==1:
        for src,output,label in [('xl','out','XL'),('hd','ultra','Ultra')]:
            package(DIR/src/'out/Neuron.ttf',DIR/'lab'/output/'site','Neuron-'+label)
    else:raise SystemExit('Pass no arguments, or a .ttf path, destination folder and file stem.')
