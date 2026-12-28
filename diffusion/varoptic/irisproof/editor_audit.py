"""Read-only review of the offline Windows Firefox editor test."""
from interactive import Editor,bank,digest,text_for,sha256,json,np,Image,ArgumentParser
def audit(key):
    model=Editor(key)
    d=model.out
    data=json.loads((d/'report.json').read_bytes())
    assert data['completed'] and data['offline'] and data['scriptEnabled'] and data['unknownPreserved']
    assert data['model']==key and data['pageSHA256']==digest(model.file)
    assert data['ttfSHA256']==data['download']['sha256']==digest(model.dir/'Latent.ttf')
    assert data['download']['downloadBytes']==(model.dir/'Latent.ttf').stat().st_size
    assert data['download']['valid'] and data['download']['same'] and data['httpResources']==[]
    assert data['replay']['steps']==list(range(model.n+1))
    assert 0<data['replay']['pausedAt']<model.n
    assert not data['geometryAlerts']
    assert len(data['layouts'])==15
    assert all(not r['clipped'] and not r['crowded'] and r['page']<=r['client'] for r in data['layouts'])
    assert len(data['bleed'])==5 and data['changedInteriorPixels']==sum(s['changed'] for s in data['bleed'])==0
    assert data['measuredInteriorPixels']==sum(s['pixels'] for s in data['bleed'])
    names={e['title'] for e in data['tests']}
    assert {'show text','show image','mobile show text','mobile select','pause replay','replay restored','previous seed','next seed',
            'wrap previous','wrap next','field prompt','new typed prompt','slider home','slider middle','slider end'}<=names
    assert all(f'example {i}' in names for i in range(len(model.examples)))
    for test in data['tests']:
        ref=text_for(model.spec,test['prompt'],test['seed']).encode('ascii')
        assert test['chars']==len(ref) and test['inputSHA256']==sha256(ref).hexdigest()
    for item in data['images']:
        image=np.asarray(Image.open(d/(item['name']+'.png')).convert('RGB'))
        x,y,w,h=item['box']
        a,b,c,e=map(round,(x,y,x+w,y+h))
        assert sha256(image[b:e,a:c].tobytes()).hexdigest()==item['captureRGB']
        line=text_for(model.spec,item['prompt'],item['seed'])
        expected=model.pal[model.font.shape(line,item['step'])]
        assert sha256(expected).hexdigest()==item['nativeRGB']
        xx=(x+(np.arange(model.size[0])+.5)*w/model.size[0]).astype(int)
        yy=(y+(np.arange(model.size[1])+.5)*h/model.size[1]).astype(int)
        diff=np.abs(expected.astype('i2')-image[yy[:,None],xx])
        assert item['mismatchCenters']==int((diff.max(2)>0).sum()) and abs(float(diff.mean())-item['centerMAE'])<1e-6
        if item['mismatchCenters']: print(item['name'],'interpolation at',item['mismatchCenters'],'centers, MAE',round(item['centerMAE'],3))
    print(key,'verified',len(data['tests']),'interaction states,',len(data['images']),'captures,',data['measuredInteriorPixels'],'interior pixels and the exact local TTF download')
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('model',nargs='?',default='studio')
    audit(p.parse_args().model)

