"""Append the action study to the original multilingual vocabulary in stable order."""
from pathlib import Path
import json,base64,sys
import numpy as np
here=Path(__file__).resolve().parent
D=here.parent
sys.path.insert(0,str(D/'ultra'))
from data import palette_codes
read=lambda f:json.loads(f.read_bytes())
write=lambda f,x:f.write_bytes((json.dumps(x,separators=(',',':'))+'\n').encode())
tools=read(here/'catalog/tools.json')+read(here/'catalog/motion.json')
stages=read(D/'scenic/stages.json')
aliases={'starrysky':['starry sky','starry skies','meteor shower','shooting stars'],
         'soccerpitch':['soccer field','football field'],'dancefloor':['dance floor','nightclub','night club'],
         'bakerycounter':['bakery counter'],'backalley':['alleyway']}
def populate(folder,source,tools=tools,stages=stages):
    lang=read(source/'language.json')
    spec=read(source/'spec.json')
    inks=read(source/'inks.json')
    subjects,scenes=spec['subjects'],spec['scenes']
    assert subjects[1:]==[r[0] for r in lang['objects']] and scenes[1:]==lang['scenes']
    assert len(inks['objects'])==len(subjects)
    def ink(rgb):
        key=bytes(rgb).hex()
        if key not in inks['bank']:inks['bank'].append(key)
        return inks['bank'].index(key)
    words=lang['words']
    for a in tools:
        name=a['name']
        assert name not in subjects
        subjects.append(name)
        lang['objects'].append([name,a['category'],a['scene'],a['tier']])
        for term in a['aliases']:
            if term not in words or words[term][1]>=2:
                words[term]=['o'+str(len(subjects)-2),0]
        s,pal,raw=a['shape']
        image=np.frombuffer(base64.b64decode(raw),np.uint8).reshape(s,s)
        _,colors=palette_codes(pal,np.bincount(image.ravel(),minlength=len(pal)+1)[1:])
        inks['objects'].append([ink(rgb) for rgb in colors])
    for name,setting in stages.items():
        assert name not in scenes
        lang['sceneInks'][name]=setting['palette']
        scenes.append(name)
        lang['scenes'].append(name)
        for key in setting['aliases']+aliases.get(name,[]):
            if key in words and words[key][0][0]!='s' and words[key][1]<2:
                continue
            words[key]=['s'+str(len(scenes)-2),0]
    assert all(r[2] in scenes for r in lang['objects'][-len(tools):])
    for key,data in [('subjects',subjects),('scenes',scenes),('inks',inks),('language',lang)]:
        write(folder/(key+'.json'),data)
    return spec
