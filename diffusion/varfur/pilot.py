"""Numerical face fit on held-apart training signals, for inspection only."""
import sys,os,json,subprocess
from pathlib import Path
for k in ('OPENBLAS','MKL','NUMEXPR','OMP'):os.environ[k+'_NUM_THREADS']='1'
sys.dont_write_bytecode=True
path=Path(__file__).resolve().parent
sys.path.insert(0,str(path.parent))
import varbodies as vb
from varbodies.field import load
_,field=load()
rows=json.loads(subprocess.check_output(['node',str(path/'pilot.mjs'),'--rows']))
buf=bytearray()
for r in rows:
    if r['head']:
        face=vb.place(field(vb.FACE_IDS[r['head']]),r['head'],*r['face'])
        buf.extend(face.argmax(-1).astype('u1').tobytes())
    else:buf.extend(bytes([16])*24576)
subprocess.run(['node',str(path/'pilot.mjs')],input=bytes(buf),check=True)
