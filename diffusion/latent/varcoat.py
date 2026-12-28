"""All-domain motion checkpoint, new-specific portraits whenever available."""
from vartrack import *
def extra_faces(eye=0):
    net=Teacher('muzzles')
    params=get(DATA/'muzzles'/'tags.json')
    rows=[dict(noun=n,design=d,variant=0,tone=eye) for n,d in net.d['structures']]
    out=defaultdict(list);features=defaultdict(list)
    for j in range(0,len(rows),8):
        pics=net.predict(rows[j:j+8])[:,0].cpu()
        for row,a in zip(rows[j:j+8],pics):
            item=params[row['design']]
            i=item['legacyId']
            out[i].append(crop(a,48,24))
            features[i].append((item['furDesign'],item['furColor']))
    return out,{i:('mammals',fields[0][0],tuple(c[1] for c in fields)) for i,fields in features.items()}
def fit(name='varcoat',muzzles=False):
    more,forms=extra_faces() if muzzles else (None,None)
    combine(name,True,more,forms,extra_faces(1)[0] if muzzles else None)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('name',nargs='?',default='varcoat');ap.add_argument('--muzzles',action='store_true')
    fit(**vars(ap.parse_args()))
