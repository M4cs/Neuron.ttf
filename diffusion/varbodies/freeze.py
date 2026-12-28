"""Freeze reviewed, frontal, open-eyed landmarks from the learned Concept field."""
from field import *
# (left eye X, eye Y), checked on the learned 96x64 labels. Symmetry fixes midpoint x=47.5.
POINTS={61:[39.5,29.7],111:[39.5,36.2],122:[35.5,35.3],126:[39.5,28.5],144:[39.9,28.9],150:[39.6,30.9],154:[39.5,33.5],188:[39.5,30.5],572:[37,33.2],573:[34.2,31.1],574:[36.7,31.8],575:[36.9,30.1],576:[35.6,33.6],578:[37.1,32.6],579:[35,27.8],580:[38.2,26.2],582:[37.8,32.8],583:[37.7,31.9],677:[36.2,32],678:[34.5,33.1],681:[36.6,26.1],683:[33.1,31.9],689:[37.2,30.8],690:[38.5,27.9],695:[38,31.2],697:[37.3,36.4],703:[38.3,26],705:[37.1,32.4],709:[36.2,35.1],719:[37.7,33.1],725:[37.8,32.1],726:[37.8,32]}
def main():
    lex,field=load()
    parent=D/'legacyteacher'
    info=json.loads((parent/'out/manifest.json').read_bytes())
    approved=[json.loads(x) for x in (parent/'approved.jsonl').read_bytes().splitlines()]
    archive=[json.loads(x) for x in (parent/'provenance.jsonl').read_bytes().splitlines()]
    raw=(parent/'out/rows.jsonl').read_bytes()
    assert sha256(raw).hexdigest()==info['rows']
    labels=[json.loads(x) for x in raw.splitlines()]
    docs={p.name:sha256(p.read_bytes()).hexdigest() for p in sorted((parent/'notices').glob('*.txt'))}
    data=dict(model=CHECKSUM,palette=info['palette'],notices=docs,faces=[])
    for i,(u,v) in POINTS.items():
        r=lex[i];src=archive[i]
        for t in (r,src,labels[i],approved[i]):
            assert t['name']==r['name'] and t['sourceId']==r['sourceId']
        assert src['id']==i and r['category']=='wildlife'
        a=field(i).argmax(-1)<16
        yy,xx=np.where(a)
        chin=int(np.where(a[:,46:50])[0].max())
        assert 46<=chin<=62 and abs((xx.max()+xx.min())/2-47.5)<1
        data['faces'].append(dict(id=i,name=r['name'],noun=r['prompt'],origin=src['origin'],sourceId=r['sourceId'],
            sample84SHA256=src['sample84'],legacySplit=labels[i]['split'],leftEye=[u,v],
            width=int(xx.max()-xx.min()+1),chin=chin,top=int(yy.min())))
    dest=HERE/'landmarks.json'
    if dest.exists():assert json.loads(dest.read_bytes())==data
    else:dest.write_text(json.dumps(data,indent=1)+'\n',encoding='utf8')
    print('Checked',len(data['faces']),'open-eye landmarks against approved IDs and trained field.')
if __name__=='__main__':main()

