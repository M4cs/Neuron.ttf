"""Check integer native raster and composited scaling against direct fractional sizes."""
from bleed import *
import bleed
def resized(p):
    demo(p)
    body=p.read_text(encoding='utf-8')
    for scale in SCALES:
        if scale==2: continue
        w,h=round(192*scale),round(128*scale)
        for color in ('black','white'):
            for j,bank in enumerate(BANKS):
                line=(OUT/bank/'cyclists.txt').read_text(encoding='ascii').splitlines()[0]
                orig=f'background:{color};font-family:Opt{j};width:{w}px;height:{h}px;font-size:{h}px">{html.escape(line)}</pre>'
                new=f'background:{color};width:{w}px;height:{h}px;overflow:hidden"><span style="display:block;font-family:Opt{j};width:384px;height:256px;font-size:256px;line-height:1;transform-origin:0 0;transform:scale({scale/2}) perspective(100000px) rotateX(.01deg);will-change:transform">{html.escape(line)}</span></pre>'
                assert body.count(orig)==1
                body=body.replace(orig,new)
    p.write_bytes(body.encode())
if __name__=='__main__':
    bleed.main(resized,'composited.json')
