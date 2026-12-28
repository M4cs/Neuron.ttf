from scale import *
rows=[]
for p in sorted(list(Path('palettes').glob('*-p*.json'))+[Path('scale/compact-96-1024.json')],key=lambda p:p.stat().st_size):
 j,pixels,text,ref=artifact(p)
 f=hb.Font(hb.Face(p.with_suffix('.ttf').read_bytes()))
 b=hb.Buffer();b.add_str(text);b.guess_segment_properties()
 msgs=[]
 def log(s):
  if s.startswith('start lookup'):msgs.append(s)
  return True
 b.set_message_func(log);hb.shape(f,b)
 xs=np.array([g.x_offset for g in b.glyph_positions]);ys=np.array([g.y_offset for g in b.glyph_positions])
 ok=bool(xs.max() and ys.min())
 if ok:check(j,pixels,b,f)
 print(p.stem,len(b),xs.max(),ys.min(),len(msgs),ok)
 rows.append({'name':p.stem,'palette':j['colors'],'applied':len(msgs),'positions':ok})
Path('palettes/findings.json').write_text(json.dumps(rows,indent=2)+'\n')
