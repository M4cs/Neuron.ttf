"""Hold the camera and random tape fixed while crossing independently learned fields."""
from infer import Sampler,HOME,capture
from pathlib import Path
import sys
def draw(folder):
    d=HOME/folder;s=Sampler(d.parent/'b2k2048',d,False,False)
    settings=[('beneath a cherry blossom tree at sunset','blossoms / dusk'),('beside a pine forest lake at dawn','pine lake / dawn'),('in a quiet harbor on a sunny day','harbor / sun'),('beside a city canal in the moonlight','canal / moon')]
    activities=[('a lonely robot fishing','robot fishing'),('a purple winged fox','winged fox'),('a blue toad reading','toad reading'),('a fox playing guitar','guitar fox')]
    panels=[]
    for phrase,caption in activities:
        for setting,light in settings:
            line=s.text(phrase+' '+setting,0)
            ref=list(s.sample(line))[-1][1]
            s.font.test(line,ref,8)
            panels.append((caption+'   ×   '+light,s.font,line,8))
    assert len(set(line.split('|')[1] for _,__,line,___ in panels))==1
    capture(d/'matrix',panels,4,4,True)
if __name__=='__main__':draw(Path(sys.argv[1]))
