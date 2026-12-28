"""Compare declared categorical and visible references to stock HarfBuzz shaping at both scales."""
from inputs import np,ROOT,OUT,HIGH,LOW,K,R,T,load,save,check,sha,frozen,readout
from emit import Context,folder,panel
from check import Font,decode
import uharfbuzz as hb,sys,hashlib
from fontTools.ttLib import TTFont

def verify(name,m,lines,r,s,q):
    data=load(ROOT/'exports.json')[name]
    final_stage=T+int(name.startswith('review'))
    if name=='cast':
        def states():
            for stage in range(T+1):
                if stage==T:z=np.fromfile(OUT/'cast.u16','<u2').reshape(384,32,48)
                else:
                    z=np.full((384,32,48),K,dtype='uint16')
                    for i in indices:z[i]=list(m.sample(lines[i]))[stage][0]
                yield z
    else:
        context=Context(name)
        def states():return context.run(r,s,q)
    indices=np.r_[np.arange(12)*32,np.arange(12)*32+13]
    pin=np.fromfile(OUT/f'{name}.u16','<u2').reshape(384,32,48)
    check(OUT/f'{name}.u16',data['latent'])
    results={}
    program=None
    for scale in [2,1]:
        path=folder(name,scale)
        if name!='cast':check(path/'transition.u16',data['transition'])
        with TTFont(path/'Latent.ttf',lazy=True) as f:
            gsub=hashlib.sha256(f.reader['GSUB']).hexdigest()
            if program is None:program=gsub
            assert gsub==program
            stats=dict(bytes=(path/'Latent.ttf').stat().st_size,font=sha(path/'Latent.ttf'),gsub=gsub,
                       gsub_bytes=len(f.reader['GSUB']),glyphs=f['maxp'].numGlyphs)
        font=Font(path/'Latent.ttf')
        book=np.vstack([readout([LOW,HIGH][scale-1]).reshape(K,-1),np.full((1,4*scale**2),16,'uint8')])
        assert np.array_equal(book,font.book) and font.meta.get('paired')
        final=OUT/f'{name}-{scale}.u8'
        check(final,data[str(scale)])
        visible=np.fromfile(final,dtype='uint8').reshape(384,font.H,font.W)
        trace=hb.Font(hb.Face((path/'LatentTrace.ttf').read_bytes()))
        symbols=np.array(font.meta['symbols'])
        counts=0
        for k,z in enumerate(states()):
            trace.set_variations({'PLAY':k})
            if k==final_stage:assert np.array_equal(z,pin)
            for i in (range(len(lines)) if k==final_stage else indices):
                buf=hb.Buffer();buf.add_str(lines[i]);buf.guess_segment_properties()
                hb.shape(trace,buf)
                ids=np.fromiter((v.codepoint for v in buf.glyph_infos),'int32')
                assert len(ids)==1537 and ids[-1]==font.meta['end']
                assert np.array_equal(ids[:-1],symbols[z[i].ravel()]),(name,scale,k,i)
                expected=decode(z[i],book)
                if k==final_stage:assert np.array_equal(expected,visible[i])
                font.test(lines[i],expected,k)
                counts+=1
        assert counts==384+final_stage*len(indices)
        final_times=font.times[-384:]
        stats.update(shapes=counts,token_checks=counts*1536,visible_checks=counts*font.W*font.H,
            final=384,all_stages_for=indices.tolist(),mismatches=0,
            median_ms=float(np.median(final_times)),p95_ms=float(np.percentile(final_times,95)))
        results[str(scale)]=stats
        print(name,scale,counts,'verified',stats['median_ms'],flush=True)
    return results

def main(names):
    frozen()
    data=panel()
    root=ROOT/'native.json'
    result=load(root) if root.exists() else {}
    for name in names:
        result[name]=verify(name,*data)
        result['harfbuzz']=hb.version_string()
        result['uharfbuzz']=hb.__version__
        save(root,result)
if __name__=='__main__':main(sys.argv[1:] or ['cast','edge9','posterior-edge9','review25-edge9'])
