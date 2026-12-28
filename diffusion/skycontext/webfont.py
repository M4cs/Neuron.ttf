"""Produce self-contained, script-free browser proofs with untransformed, table-verified WOFF2 payloads."""
from core import *
from compile import output,KINDS
from fontTools.ttLib import TTFont,woff2
import time
def indices():
    return {'SkyV':STYLE/'Sky.ttf',**{k:output(k)/'Sky.ttf' for k in KINDS}}
def verify_w2(source,dest):
    with TTFont(source,lazy=True) as a,TTFont(dest,lazy=True) as b:
        names=sorted(a.reader.keys())
        assert names==sorted(b.reader.keys())
        for key in names:
            x=a.reader[key];y=b.reader[key]
            if key=='head':
                # WOFF2 updates the sfnt checksum and marks lossless compression in flag bit 11.
                assert y[16]==(x[16]|8)
                x=x[:8]+x[12:16]+x[17:]
                y=y[:8]+y[12:16]+y[17:]
            assert x==y,(key,len(x),len(y))
        return names
def pack():
    preflight();style_preflight()
    result={}
    for key,path in indices().items():
        start=time.perf_counter()
        out=OUT/(key+'.woff2')
        woff2.compress(path,out,transform_tables=set())
        names=verify_w2(path,out)
        result[key]=dict(bytes=out.stat().st_size,font=sha(path),woff2=sha(out),tables=names)
        print(key,out.stat().st_size,'bytes checked',round(time.perf_counter()-start,1),flush=True)
    save(ROOT/'webfont.json',result)
if __name__=='__main__':pack()
