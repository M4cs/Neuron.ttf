"""Shape the font's word stage alone for coverage and diagnostic checks."""
from pathlib import Path
import uharfbuzz as hb, numpy as np, json,sys,os
class Parser:
    def __init__(self,root):
        root=Path(root)
        self.font=hb.Font(hb.Face((root/'Parser.ttf').read_bytes()))
        header=json.loads((root/'Parser.json').read_bytes())
        self.lookup={g:i for k,a in header.items() if type(a) is list for i,g in enumerate(a)}
        self.head=header['head']
        self.header=header
        self.vocab=json.loads((root/'vocab.json').read_bytes())
    def parse(self,text):
        buf=hb.Buffer()
        buf.add_str(text+'|');buf.guess_segment_properties()
        hb.shape(self.font,buf)
        data=[g.codepoint for g in buf.glyph_infos]
        types=['hh','ll']+['hue','objects']*(4 if self.header.get('quad') else 3)+['bank','scenes','mode']+(['framing'] if 'framing' in self.header else [])
        assert len(data)==len(types)+1 and data[0]==self.head,(text,len(data),data[:30])
        values=[self.lookup[g] for g in data[1:]]
        assert all(self.header[k][i]==g for k,i,g in zip(types,values,data[1:])),(text,data)
        return values
    def explain(self,text):
        values=self.parse(text)
        n=4 if self.header.get('quad') else 3
        hh,ll,*args=values
        pairs=list(zip(args[:n*2:2],args[1:n*2:2]))
        bk,sc,mode,*frame=args[n*2:]
        v=self.vocab
        noun=lambda i:['—',*v['objects']][i]
        color=lambda i:['',*v['colors']][i]
        shot=frame[0]-1 if frame and frame[0] else v.get('cameraSeeds',[0]*100)[ll]
        return dict(seed=hh*100+ll,camera=v['cameras'][shot]['name'] if 'cameras' in v else 'Fixed',subjects=[(color(k)+' '+noun(q)).strip() for k,q in pairs],
            setting=['paper',*v['scenes']][sc],light=['paper',*v['scenes'],*v['lights']][bk],layout=v['layouts'][mode]['name'])
if __name__=='__main__':
    parser=Parser(sys.argv[1])
    for text in sys.argv[2:]:print(text,parser.explain(text))
