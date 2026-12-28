"""Check every selected literal through the released native TTF, with one rotating seed per literal."""
from teacher import *
from actual import Release,verify
def main():
    manifest=read(HOME/'out/manifest.json')
    approved=rows(HOME/'out/rows.jsonl')
    assert sha(HOME/'out/rows.jsonl')==manifest['rows'] and sha(MODEL/'Neuron.ttf')==manifest['source_model']
    raw=np.memmap(HOME/'raw/states.u8',dtype='u1',mode='r',shape=(len(VOC['objects']),len(SEEDS),64,96))
    m=Release('hd');ref=load_ref('hd')
    records=[]
    start=time.perf_counter()
    for item in approved:
        i=item['sourceId']
        for word in item['spellings']:
            j=len(records)%len(SEEDS);seed=SEEDS[j]
            trace,y,ms,side,txt=verify(m,ref,'fixed shot '+word,seed)
            target=[seed//100,seed%100,0,i]+[0]*9+[1]
            assert trace==[target]*3,(word,target,trace)
            assert np.all(side==0)
            symbols=(y[:,5]-m.meta['center']).astype(np.uint8)
            assert np.array_equal(symbols,raw[i-1,j].reshape(-1)),(i,j,word)
            records.append(dict(id=item['id'],word=word,sourceId=i,seed=seed,captionTape=txt,symbols=digest(symbols.tobytes())))
            if len(records)%100==0 or len(records)==1:
                print(len(records),word,round(time.perf_counter()-start,2),flush=True)
    dest=HOME/'native.jsonl'
    dest.write_bytes(b''.join(line(v) for v in records))
    save(HOME/'native.json',dict(font=manifest['source_model'],rows=manifest['rows'],captions=len(records),
        labels=len(approved),cells=6144*len(records),proof=sha(dest),fields=8))
    print('verified native render and all eight fields',len(records),round(time.perf_counter()-start,2),flush=True)
if __name__=='__main__':main()
