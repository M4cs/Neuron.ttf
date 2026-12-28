"""Export the actual edited runs and lossless native RGB bytes with a compact index."""
from harborone import *
def pair_index(write=False):
    a=read(PROOF/'report.json');b=read(SWAP/'report.json')
    assert b['fonts']==a['fonts']and b['original']==digest(PROOF/'report.json')
    assert b['nativeCalls']==204 and len(b['rows'])==4
    runs=[];rgb=[]
    for path,report,n in [(PROOF,a,21),(SWAP,b,4)]:
        assert report['inputs']==digest(path/'inputs.txt')and report['rgb']==digest(path/'compare.rgb')
        runs.append((path/'inputs.txt').read_text().splitlines())
        rgb.append(np.fromfile(path/'compare.rgb','u1').reshape(n,3,256,384,3))
    def binary(filename,raw):
        dst=SWAP/filename
        if write and not dst.exists():
            with dst.open('xb')as f:f.write(raw)
        assert dst.read_bytes()==raw
        return dict(file=filename,sha256=sha(raw),bytes=len(raw))
    cases=[]
    for k,(i,j)in enumerate(PAIRS):
        old=a['rows'][i];aux=a['rows'][j];new=b['rows'][k]
        text=runs[0][i];line=runs[1][k];ref=runs[0][j]
        index=text.index('|')+4
        assert [z for z,(u,v)in enumerate(zip(text,line))if u!=v]==[index]
        assert len(text)==len(line)==len(ref)and index==9 and line[index]==ref[index]
        assert new['original']==i and new['reference']==j and new['choices']==aux['choices']
        assert len(new['trajectory'])==17 and all(u!=v for u,v in zip(old['choices']['states'],new['choices']['states']))
        title=old['prompt'].split()[-1]+str(old['seed'])
        pair=dict(key=title,prompt=old['prompt'],seed=old['seed'],donor=aux['seed'],baseRow=i,editedRow=k,
            index0=index,tapeIndex0=3,fromChar=text[index],toChar=line[index],changedTokens=new['changedTokens'],
            changedPixels=new['changedPixels'])
        for kind,run,seq,arr in [('base',old,text,rgb[0][i]),('edit',new,line,rgb[1][k])]:
            body=binary(title+'-'+kind+'.txt',seq.encode())
            assert body['sha256']==run['tape']
            t=run['trajectory'][-1]
            assert t['step']==16
            rec=dict(text=body,prefix=seq.split('|')[1][:8],choices=run['choices'],tokens=t['tokens'],glyphIds=t['ids'],positions=t['pos'],rgb={})
            for z,sc in enumerate([4,2,1]):
                w=384//sc;h=256//sc
                img=arr[z,::sc,::sc].copy()
                assert np.array_equal(img.repeat(sc,0).repeat(sc,1),arr[z])
                v=binary(title+'-'+kind+'-'+str(w)+'.rgb',img.tobytes())
                rec['rgb'][str(w)]=dict(v,width=w,height=h,inkIndices=t['pixels'][z])
            pair[kind]=rec
        cases.append(pair)
    obj=dict(encoding='ASCII with no line endings. RGB files are tightly packed interleaved uint8 RGB, top row first.',
        convention='Base seed with only tape digit 4 replaced from the donor. index0 includes the prompt and delimiter.',
        fonts=a['fonts'],baseReport=digest(PROOF/'report.json'),editReport=digest(SWAP/'report.json'),cases=cases)
    dest=SWAP/'pairs.json'
    if write:
        assert not dest.exists()
        put(dest,obj)
    assert obj==read(dest)
    print('Verified pairs.json',digest(dest))
    for q in cases:print(q['key'],q['index0'],q['base']['prefix'],q['edit']['prefix'],q['base']['rgb']['192']['sha256'],q['edit']['rgb']['192']['sha256'])
    return obj
if __name__=='__main__':pair_index('--write'in sys.argv)
