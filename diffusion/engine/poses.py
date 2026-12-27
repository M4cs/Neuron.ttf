"""Fit additional single-subject poses, keeping all existing weights."""
import tempfile,sys
from pathlib import Path
from grow import grow,read,save,HUB
def fit(src,dst,restarts=6):
    lang=read(src,'language')
    shapes={}
    raw=read(HUB/'expand'/'out','actions84' if read(src,'spec')['w']==96 else 'actions')
    for row in raw:
        label=row['name']
        assert label.startswith('action-') and label not in shapes
        shapes[label]=row['shape']
        code='o'+str(len(lang['objects']))
        lang['objects'].append([label,row['category'],row['scene'],1])
        for word in [label.replace('-',' '),label[7:].replace('-',' '),*row['aliases']]:
            if word in ('playing guitar','playing drums'):continue
            if word in lang['words'] and lang['words'][word][1]<2:continue
            lang['words'][word]=[code,0]
    with tempfile.TemporaryDirectory(dir=dst.parent) as temp:
        folder=Path(temp)
        save(folder,'vocab',lang);save(folder,'shapes',shapes)
        grow(src,folder,dst,restarts,'shapes')
if __name__=='__main__':
    target=Path(sys.argv[2]);target.mkdir(exist_ok=True,parents=True)
    fit(Path(sys.argv[1]),target)
