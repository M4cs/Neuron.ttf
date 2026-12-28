"""Append only training photos. Lock evaluation IDs and exclude all new groups
which touch a single existing test group, including transitive visual links.
Use the identical masks, crops, visual screen, hashes and source policy.
"""
from divide import *
def collect(name):
    folder=ROOT/'runs'/name/'aim'
    info=read(folder/'model.json')
    incoming=load(folder/'review.jsonl')
    take=[i for i,x in enumerate(incoming) if x['disposition']=='keep']
    return info,[incoming[i] for i in take],np.load(folder/'z.npy')[take],np.load(folder/'original.npy')[take]
def main(trial='priority',target='expanded'):
    assert re.fullmatch('[a-z0-9-]+',target) and target not in {'ready','frames','catalog','runs'}
    home=ROOT/'ready'
    d=ROOT/target;d.mkdir(exist_ok=True)
    assert not (d/'index.json').exists()
    control=read(home/'rows.json')
    old=read(home/'index.json')
    assert old['train']==4264 and old['test']==685
    c,u,z0,v0=collect('field'); cc,b,z1,v1=collect(trial)
    assert c==cc
    rows=u+b;n=len(u)
    assert n==old['beforeDedup'] and len(rows)==len(set(r['record'] for r in rows))
    assert not read(home/'audit.json')['rejectedByInspection']
    print('Cross-checking',len(b),'accepted new records against all',n,'original screened photos',flush=True)
    images=np.stack([material(r,c) for r in rows])
    features=np.concatenate([z0,z1]);raw=np.concatenate([v0,v1])
    best,links,causes=dedup(rows,images,features,raw)
    # Any old image beats a new image in its duplicate component, even
    # when the duplicate now has a stronger classifier rating.
    duplicate={r['duplicateOf'] for r in u}
    oldIds={r['record']:i for i,r in enumerate(u)}
    original=[oldIds[r['record']] for r in control]
    testGroups={rows[i]['group'] for i,r in zip(original,control) if r['split']=='test'}
    conflict={r['record'] for r in b if r['group'] in testGroups}
    survives=[i for i in best if i>=n and rows[i]['record'] not in conflict and rows[i]['duplicateOf'] not in duplicate]
    # Rebuild only retained components, without quarantine bridges, and
    # preserve original family links that passed through removed duplicates.
    ix=original+survives
    assert np.array_equal(images[original],np.load(home/'pixels.npy',mmap_mode='r'))
    table=[dict(r) for r in control]+[dict(rows[i],split='train',category=rows[i]['tag']) for i in survives]
    groups=Families(len(table));seen={}
    for j,i in enumerate(ix):
        r=table[j]
        keys=['previous/'+r['group']] if j<len(control) else []
        if rows[i]['group'] not in testGroups:keys.append('active/'+rows[i]['group'])
        for k in keys:
            if k in seen:groups.join(j,seen[k])
            else:seen[k]=j
    for j,r in enumerate(table):
        r.update(index=j,group=sha(('extended-groups-1/'+table[groups.root(j)]['record']).encode())[:24])
    split={k:[r for r in table if r['split']==k] for k in ('train','test')}
    for key in ['group','owner','session','sha256','resized','source192','record','md5']:
        assert {r[key] for r in split['test'] if r[key]}.isdisjoint(r[key] for r in split['train'] if r[key]),key
    assert len(table)==len({r['resized'] for r in table})
    assert [(r['record'],r['resized']) for r in split['test']]==[(r['record'],r['resized']) for r in control if r['split']=='test']
    assert all(r['license']==LICENSE and r['source']=='Wikimedia Commons' for r in table)
    data=images[ix]
    assert all(sha(a)==r['resized'] for a,r in zip(data,table))
    audit=dict(comparison=old['pixelHash'],newTrial=trial,experiment='train-only-append-1',
        incoming=sha((ROOT/'runs'/trial/'aim/review.jsonl').read_bytes()),links=links,causes=causes,
        deniedBecauseOldTest=sorted(conflict),valid=[rows[i]['record'] for i in survives],
        teacherEvaluation='unchanged 685 test photos and 527 TF Flowers test photos')
    put(d/'audit.json',audit)
    rec={k:old[k] for k in ['classes','version','source','license','transform']}
    rec.update(train=len(split['train']),test=len(split['test']),added=len(survives),passedScreen=len(b),
        testFamilyQuarantine=len(conflict),knownDuplicates=len(b)-len(conflict)-len(survives),
        pixelHash=sha(data),audit=sha((d/'audit.json').read_bytes()),split='Locked existing test IDs, no additions to test')
    rec['stats']={}
    for k in rec['classes']:
        r=[v for v in split['train'] if v['tag']==k]
        rec['stats'][k]=dict(train=len(r),added=len(r)-old['stats'][k]['train'],groups=len(set(x['group'] for x in r)),test=old['stats'][k]['test'])
        print(k,rec['stats'][k],flush=True)
    np.save(d/'pixels.npy',data);put(d/'rows.json',table)
    credits=(home/'CREDITS.txt').read_text('utf-8').rstrip()+'\n'
    credits+=''.join('\t'.join([r['record'],r['tag'],r['source'],r['url'],r['sha256']])+'\n' for r in table[len(control):])
    (d/'CREDITS.txt').write_text(credits,encoding='utf-8',newline='\n')
    shutil.copyfile(home/'LICENSE-Metadata.txt',d/'LICENSE-Metadata.txt')
    preview(d,rec['classes'],table,data)
    put(d/'index.json',rec)
    print('Independent additions',len(survives),'quarantined',len(conflict),'train',rec['train'],'test',rec['test'],'digest',rec['pixelHash'],flush=True)
if __name__=='__main__':main(*sys.argv[1:])
