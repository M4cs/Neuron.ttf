"""Replay all 768 public strings from each rebuilt static checkpoint with no training assets."""
from core import *
from check import Font
from rebuild import check,MODELS
def line(meta,i,s):
    x=(s^0xa5366b4d)&0xffffffff
    letters=[]
    for j in range(3845):
        x^=(x<<13)&0xffffffff
        x^=x>>17
        x^=(x<<5)&0xffffffff
        if j>=4:letters.append(meta['alphabet'][s&31 if j==4 else x>>27])
    return meta['prompts'][i]+'|'+''.join(letters)+'.'
def run(dest):
    for name in MODELS:
        check(dest,name)
        m=Font(dest/name/'Sky.ttf')
        lock=read(ROOT/(name+'-native.json'))
        items=[line(m.meta,j,s) for j in range(96) for s in range(8)]
        assert hashlib.sha256(('\n'.join(items)+'\n').encode()).hexdigest()==lock['lines']
        out=hashlib.sha256()
        for text in items:out.update(m.shape(text).tobytes())
        assert out.hexdigest()==lock['outputs']
        print(name,len(items),'default frames exact',out.hexdigest(),flush=True)
if __name__=='__main__':run(Path(sys.argv[1]) if len(sys.argv)>1 else OUT/'rebuild')
