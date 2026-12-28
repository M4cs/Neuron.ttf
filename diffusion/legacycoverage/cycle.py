"""Runtime-only GSUB control: replay the same 16 reverse passes twice.

All content stays in process memory. No release file is edited. This is not
a model with a fitted 32-step schedule or a claim about 32-step quality.
"""
from actual import *
def cyclic(face):
    g=bytes(face.reference_table('GSUB').data)
    u=lambda a:struct.unpack_from('>H',g,a)[0]
    d=lambda a:struct.unpack_from('>I',g,a)[0]
    assert d(0)==0x10001 and u(4)==14
    # PLAY 0 and the default differ in exactly the denoiser operations.
    v=d(10);sub=v+d(v+12);alt=sub+d(sub+8)
    empty=struct.unpack_from('>'+str(u(alt+2))+'H',g,alt+4)
    full=rlig(face)
    start=next(j for j,(a,b) in enumerate(zip(empty,full)) if a!=b)
    suffix=empty[start:];passes=full[start:-len(suffix)]
    assert full[-len(suffix):]==suffix and len(passes)==142
    # Alias lookup-list entries so repeated operations receive fresh IDs
    # while the same underlying lookup bytes and child references remain.
    j=u(8);n=u(j)
    offsets=struct.unpack_from('>'+str(n)+'H',g,j+2)
    added=passes+suffix;extra=len(added)*2
    replacement=[off+extra for off in offsets]+[offsets[k]+extra for k in added]
    assert max(replacement)<65536
    active=full[:-len(suffix)]+tuple(range(n,n+len(added)))
    head=bytearray(g[:u(6)])
    feat=struct.pack('>H4sHHH',1,b'rlig',8,0,len(active))+struct.pack('>'+str(len(active))+'H',*active)
    struct.pack_into('>HI',head,8,len(head)+len(feat),0)
    lookups=struct.pack('>'+str(len(replacement)+1)+'H',len(replacement),*replacement)
    changed=bytes(head)+feat+lookups+g[j+2+2*n:v]
    # Build a valid in-memory sfnt, including table checksums.
    def checksum(blob):
        return int(np.frombuffer(blob,dtype='>u4').sum(dtype='uint64'))&0xffffffff
    tags=sorted(face.table_tags)
    count=len(tags);power=count.bit_length()-1
    sf=bytearray(struct.pack('>I4H',65536,count,16*(2**power),power,16*(count-2**power)))
    sf.extend(bytes(16*count))
    for i,tag in enumerate(tags):
        data=changed if tag=='GSUB' else bytes(face.reference_table(tag).data)
        if tag=='head':
            adjust=len(sf)+8
            data=data[:8]+bytes(4)+data[12:]
        padded=data+bytes((-len(data))%4)
        struct.pack_into('>4sIII',sf,12+16*i,tag.encode(),checksum(padded),len(sf),len(data))
        sf.extend(padded)
    struct.pack_into('>I',sf,adjust,(0xb1b0afba-checksum(sf))&0xffffffff)
    assert checksum(sf)==0xb1b0afba
    result=hb.Face(bytes(sf))
    assert rlig(result)==active
    return hb.Font(result),dict(originalPasses=len(full),copiedOperations=len(passes),newPasses=len(active),
           extraLookupAliases=len(added),GSUB=len(changed),sourceGSUB=len(g))

def expected32(m,r,trace):
    target,side=expect(m,r,trace)
    raw,portrait,chosen=trace
    meta=m.meta;bank=chosen[10]
    x=target[:,5]-meta['center'];rnd=target[:,0]-meta['noise'];z=target[:,4]-meta['cond'][0]
    for t in range(16):
        rnd=r.draws[t][rnd]
        around=r.stencil(x)[:,1:]
        k=x+(((around&meta['masks'][t])>0)*[16,32,64,128]).sum(1)
        val=rnd*meta['bins']//10000
        x=(val[:,None]>=r.table[t,z,k]).sum(1)
    ramps=[]
    for o,hue in zip(portrait[3:10:2],raw[2:10:2]):
        idx=len(meta['subjects'])+hue-1 if hue else o
        ramps.append([meta['colors']['#'+c] for c in (meta['banks'][bank]+' '+meta['ramps'][idx]).split()])
    target[:,0]=rnd+meta['noise'];target[:,2]=np.array(ramps)[side,x]
    target[:,5]=x+meta['center'];target[:,6]=x+meta['states'][0]
    return target

def check(tier):
    m=Release(tier);r=load_ref(tier)
    copy,info=cyclic(m.font.face)
    for j in [0,8,24,45,63]:
        text=index(PROMPTS[j]['prompt'],SEEDS[j%len(SEEDS)])
        trace=m.projection(m.parse(text))
        buf=text_buffer(text+'|'+m.noise)
        hb.shape(copy,buf);m.verify_geometry(buf)
        actual=np.array([g.codepoint for g in buf.glyph_infos],np.int32)[1:-1].reshape(-1,8)
        expected=expected32(m,r,trace)
        assert np.array_equal(actual,expected),np.sum(actual!=expected,axis=0)
    print(tier,'32 verified',info,flush=True)
if __name__=='__main__':check(sys.argv[1])
