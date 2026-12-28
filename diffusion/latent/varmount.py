"""Compile separate seated rider and mount condition fields.
Loads neither pixels of test animal designs nor any complete riding scenes.
"""
from varjoin import *
import varseat, varmounts
class Trail(Joint):
    def __init__(self,name,source='picnic'):
        super().__init__(name,source)
        self.c['edition']='Neuron Trail'
    @staticmethod
    def predicted(module,name):
        rows=module.load('train')[0]
        t=Teacher(name)
        assert t.d['keysHash']==hashrow([{k:r[k] for k in t.d['keys']} for r in rows])
        return rows,torch.cat([t.predict(rows[k:k+8]).cpu() for k in range(0,len(rows),8)])
    def seated(self):
        rows,y=self.predicted(varmounts,'mounts')
        labels=list(dict.fromkeys(r['legacyId'] for r in rows))
        assert [(r['legacyId'],r['layout']) for r in rows]==[(i,j) for i in labels for j in range(3)]
        z=y[:,0].argmax(-1).numpy().astype('u1')
        assert np.count_nonzero(z!=16)==np.count_nonzero(z[:,32:,24:168]!=16)
        mounts=self.actor(z[:,32:,24:168])
        records,v=self.predicted(varseat,'seat')
        rear,front=v.unbind(1)
        layer=rear*front[...,16:];layer[...,:16]+=front[...,:16]
        ok=(front[...,16].reshape(-1,64,2,96,2).mean((2,4))>.6).numpy()
        riders=self.actor(layer.argmax(-1).numpy().astype('u1'))
        props={}
        for rec,ink,visible in zip(records,riders,ok):
            c=len(self.a);j=rec['gesture']
            pos=rec['face']
            assert not pos[0]%2 and not pos[1]%2
            y,x=np.mgrid[:32,:36]
            # Reindex a shared 40×36 feature map to an approximately 72×64 portrait.
            face=np.zeros_like(ink)
            top=pos[1]//2-16;left=pos[0]//2-18
            assert top>=0
            face[top:top+32,left:left+36]=3073+(j%3)*1440+((y+.5)*36//32)*40+(x+.5)*40//36
            body=np.zeros_like(ink)
            body[16:64,12:84]=1729+np.arange(3456).reshape(48,72)
            face[~visible]=0;body[~visible]=0
            self.b['masks'][str(c)]=pack(face)
            self.tools['masks'][str(c)]=pack(body)
            props[str(c)]=j%3
            tag=dict(action='riding',color=rec['color'],gesture=j,design=rec['design'],kind='seat',view='profile',slot=j,actor='scene',anchors=rec['anchors'])
            self.a.append(tag);self.extra.append(ink)
            self.routes.setdefault((rec['design'],'seat'),[]).append(c)
        self.tools['riding']=dict(ids=labels,fields=pack(mounts),layouts=props)
        assert len(set(int(k)%self.p['pages'] for k in self.b['masks']))==len(self.b['masks'])
        put(self.root/'saddle.json',dict(riders=digest(DATA/'seat/teacher.npz'),mounts=digest(DATA/'mounts/teacher.npz'),grips=len(records),
            originalDesigns=len(rows),trainNames=labels,teacherLayouts=[r['design'] for r in rows]))
    def grammar(self):
        self.seated()
        super().grammar()
        d=self.d;cfg=d['binding']
        role=len(d['relations']);act=d['actions'].index('riding')
        for i,design in enumerate(vh.DESIGNS):
            options=self.routes[design,'seat']
            index=template(self,'riding',options,self.place('meadow','daylight'),['a posture '+letters(i)+' astride'])
            cfg['poses'][i][act]=index
        cfg['actions'].append('riding')
        cfg['keep'][act]=[454,500,524,1050,450]
        cfg['vehicles']={str(i):d['actions'].index(a) for i,a in [(454,'cycling'),(500,'riding'),(524,'skateboarding'),(1050,'surfing'),(450,'driving')]}
        cfg['ride']=act
        for phrase in ('riding','rides','ride','riding on','rides on','astride','sitting astride','mounted on','mounting','galloping on','racing on','on the back of','riding atop','riding on the back of','sitting on the back of'):
            d['lex'][phrase]=[-1,act,-1,-1,-1,role];d['tags'][phrase]='action'
        for name,legacy in varmounts.IDS.items():
            k=name.replace('-',' ')
            if k not in d['lex']:d['lex'][k]=[FIRST+legacy,-1,-1,-1,-1];d['tags'][k]='noun'
        self.plan.update(grammar=self.g,people=self.a)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('name');ap.add_argument('--source',default='picnic')
    Trail(**vars(ap.parse_args())).run()
