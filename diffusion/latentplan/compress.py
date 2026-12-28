"""Untransformed WOFF2. Verify every SFNT table after round-trip before embedding it."""
from core import OUT,ROOT,sha,load,check,save
from fontTools.ttLib import TTFont,woff2
import argparse

def compress(recheck=False):
    source=OUT/"Plan.ttf"
    check(source,load(ROOT/"verification.json")["font"])
    out=OUT/"Plan.woff2"
    if not recheck:
        woff2.compress(source,out,transform_tables=[])
    restored=OUT/"roundtrip.ttf"
    woff2.decompress(out,restored)
    tables={}
    with TTFont(source,lazy=True) as lhs,TTFont(restored,lazy=True) as rhs:
        assert set(lhs.reader.keys())==set(rhs.reader.keys())
        for name in sorted(lhs.reader.keys()):
            a,b=lhs.reader[name],rhs.reader[name]
            if name=="head":
                # WOFF2 identifies lossless compression with bit 11 of the head flags.
                # The checksum necessarily changes. Keep all remaining bytes under test.
                a=a[:16]+(int.from_bytes(a[16:18],"big")|0x800).to_bytes(2,"big")+a[18:]
                a,b=[v[:8]+v[12:] for v in (a,b)]
            assert a==b,(name,len(a),len(b))
            tables[name]=len(a)
    record=dict(font=sha(source),woff2=sha(out),decompressed=sha(restored),bytes=out.stat().st_size,
             tables=tables,originalBytes=source.stat().st_size)
    save(ROOT/"compression.json",record)
    print(record,flush=True)
if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("--recheck",action="store_true")
    compress(cli.parse_args().recheck)
