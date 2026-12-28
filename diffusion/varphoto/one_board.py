"""Print the measured native color samples for two one-symbol interventions."""
from rebuild_tiers import TIERS, STORE, check, digest, verify
from PIL import Image, ImageDraw, ImageFont
import json

def board():
    proof = verify()
    path = TIERS/'one-digit'
    index = json.loads((path/'pairs.json').read_bytes())
    page = Image.new('RGB',(816,648),'#f6f3eb')
    pen = ImageDraw.Draw(page)
    code = ImageFont.truetype('consolab.ttf',24)
    ink = '#1a202e'
    accent = '#ca3b18'
    for row,name in enumerate(['dog13','cat18']):
        item = next(x for x in index['cases'] if x['key']==name)
        lines = []
        for col,mode in enumerate(['base','edit']):
            entry = item[mode]
            t = entry['text']
            rgb = entry['rgb']['192']
            for rec in [t,rgb]:
                p = path/rec['file']
                check(digest(p)==rec['sha256']==proof['files'][p.relative_to(STORE).as_posix()],p)
            line = (path/t['file']).read_bytes().decode('ascii')
            lines.append(line)
            check(line.startswith(item['prompt']+'|'+entry['prefix']),name)
            raw = (path/rgb['file']).read_bytes()
            check(len(raw)==192*128*3,name)
            native = Image.frombytes('RGB',(192,128),raw)
            x,y = 16+400*col,16+316*row
            page.paste(native.resize((384,256),Image.Resampling.NEAREST),(x,y))
            preview = line[:14]+'…'
            pos = item['index0']
            left = x+(384-pen.textlength(preview,font=code))/2
            for i,char in enumerate(preview):
                cx = round(left+pen.textlength(preview[:i],font=code))
                if i==pos:
                    pen.rounded_rectangle((cx-1,y+270,cx+14,y+298),3,fill=accent)
                pen.text((cx,y+284),char,fill='white' if i==pos else ink,font=code,anchor='lm')
        check(len(lines[0])==len(lines[1])==12303,name)
        check([i for i,(a,b) in enumerate(zip(*lines)) if a!=b]==[item['index0']],name)
    target = STORE/'camera/comparisons/heldmode/one-symbol.png'
    page.save(target)
    print(target)

if __name__ == '__main__':
    board()
