"""Self-contained diagnostic sheets with integer-scale pixels. Node 22+ for zlib.crc32."""
from settings import *
from score import loadrefs
import subprocess,base64,argparse

def sheet(out,name,headers,labels,frames,pal):
    def encoded(x):
        return base64.b64encode(pal[x].tobytes()).decode() if x is not None else None
    rows=[dict(text=title,frames=[encoded(frame) for frame in seq]) for title,seq in zip(labels,frames)]
    obj=dict(name=name,headers=headers,rows=rows)
    subprocess.run(['node',str(ROOT/'sheet.mjs')],cwd=out,input=json.dumps(obj).encode(),check=True)

def make(out):
    a,b=MODELS
    pal=np.uint8(get(D/a/'codec.json')['palette'])
    for split in ('native','control'):
        native=split=='native'
        refs,y,u=loadrefs(out,split)
        left,right=[np.load(out/(name+'-'+split+'.npz'))['full'] for name in MODELS]
        checks=get(out/'numerical.json')['samplers']
        assert all(sha(pix)==checks[name][split]['pixels']['full'] for name,pix in zip(MODELS,[left,right]))
        if native:
            for name,pix in zip(MODELS,[left,right]):
                assert sha(pix)==get(out/(name+'-checks.json'))['pixels']
        rows=[];labels=[]
        for index in PANEL['focus']:
            row=PANEL['prompts'][index]
            i=16*index+PANEL['firstFrame'] if native else 36*index
            r=refs[i]
            assert r['noun']==row[0] and r['action']==row[1]
            if native:
                label=row[4]
                if not r['accepted']:label+='  /  Selected sea cliffs'
            else:
                label=r['noun']+' '+r['action']+'  /  '+r['setting']+'  /  '+r['light']+'  /  row '+str(r['sourceId'])
            labels.append(label)
            rows.append([left[i],right[i],y[i] if r['available'] else None])
        names=['Varbeasts / TTF seed 0','Varstudent / TTF seed 0','Source for selected controls'] if native else ['Varbeasts / controlled','Varstudent / controlled','Held source artwork']
        sheet(out,split,names,labels,rows,pal)
        if native:
            samples=[(2*16,416),(7*16,432),(15*16,448)]
            diag=[[right[i],right[j],y[j] if refs[j]['available'] else None] for i,j in samples]
            desc=[refs[i]['noun']+' '+refs[i]['action']+' / Same Varstudent seed 0 / Sea cliffs to beach' for i,j in samples]
            sheet(out,'wording',['At the beach','On a beach','Matched beach source'],desc,diag,pal)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--out',default='run')
    args=ap.parse_args()
    make(directory(args.out))
