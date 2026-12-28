from numerical import *
from fontTools.ttLib import TTFont
import struct
m=Iris(sys.argv[1])
line=m.text('a sunflower',1)
_ =list(m.sample(line));print(m.choices)
path=m.d/'LatentTrace.ttf'
raw=bytearray(path.read_bytes())
with TTFont(path,lazy=True) as font:at=font.reader.tables['GSUB'].offset
u=lambda i:struct.unpack_from('>H',raw,i)[0]
ft=at+u(at+6);f=ft+u(ft+6);size=u(f+2)
for t in range(int(sys.argv[2]),min(int(sys.argv[3]),size)):
    struct.pack_into('>H',raw,f+2,t)
    face=hb.Font(hb.Face(bytes(raw)))
    b=hb.Buffer();b.add_str(line);b.guess_segment_properties()
    hb.shape(face,b)
    z=np.array([v.codepoint for v in b.glyph_infos])
    print(t,u(f+2+2*t),len(z),','.join(map(str,z[:int(sys.argv[4])])))
