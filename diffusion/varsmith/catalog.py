"""Build a private CC0 metadata shortlist, preserving all original credits. No network I/O."""
import io,csv,json,re
from collections import Counter,defaultdict
from fetch import ROOT,PREFIX,UNITS,LEDGER,used,sizes,order,hashbytes,dumps,save,expansion
from classify import zoo,air

def values(r,group,label):
    return [e['content'] for e in r['content']['freetext'].get(group,[]) if e['label']==label]
def unit_records(unit):
    observed={q['path']:q for q in map(json.loads,LEDGER.read_bytes().splitlines()) if 'sha256' in q}
    selected=order(unit)
    if unit=='nasm':selected=selected[:16]
    expected=sizes(unit)
    for key in sorted(selected):
        blob=(ROOT/(key+'.txt')).read_bytes()
        record=observed['/metadata/edan/'+key+'.txt']
        assert len(blob)==expected[key]==record['received'] and hashbytes(blob)==record['sha256']
        for i,line in enumerate(expansion(blob).splitlines()):
            data=json.loads(line)
            assert data['unitCode'].lower()==unit
            yield key,i+1,data
def contributor(raw):
    if not raw:return ''
    if raw in {"Smithsonian's National Zoo, Mehgan Murphy","Smithsonian's National Zoo, Jessie Cohen"}:
        return raw.split(', ')[1]
    if raw=='Clyde, Nishimura, FONZ Photo Club':return 'Clyde Nishimura'
    first=raw.split(',')[0].strip()
    if first in ['Smithsonian Institution',"Smithsonian's National Zoo",'FONZ Photo Club'] or ' ' not in first:return ''
    # Conservative joins for likely credit variants. Print the unmodified source line separately.
    return {'Connor Mallon':'Connor Padraic Mallon','Chris Wellner':'Christopher Wellner',
        'Clyde E Nishimura':'Clyde Nishimura','Gil Meyers':'Gil Myers','Jim Jenkins':'Jim and Pam Jenkins',
        'Pam Jenkins':'Jim and Pam Jenkins'}.get(first,first)
def scene_date(raw,media):
    v=re.search(r'\b((?:19|20)\d{2})[:/-]?(\d\d)[:/-]?(\d\d)',raw) or re.match(r'NZP-((?:19|20)\d\d)(\d\d)(\d\d)',media)
    return '-'.join(v.groups()) if v else ''
def inventory(unit):
    allitems=[]
    assets=[]
    seen=set()
    for shard,n,r in unit_records(unit):
        d=r['content']['descriptiveNonRepeating']
        rid=d['record_ID'];title=r['title']
        kws=','.join(values(r,'notes','Keywords'))
        line=' | '.join(values(r,'objectRights','Credit Line'))
        donor=' | '.join(values(r,'creditLine','Credit Line'))
        date=' | '.join(values(r,'date','Creation Date'))
        typ=' | '.join(values(r,'objectType','Type'))
        media=d.get('online_media',{}).get('media',[])
        recordURL=('https://nationalzoo.si.edu/object/' if unit=='nzp' else 'https://www.si.edu/object/')+rid
        info=dict(unit=unit,recordId=rid,title=title,metadataSource=PREFIX+shard+'.txt',
            metadataLine=n,recordUrl=recordURL,source=d['data_source'],objectType=typ,keywordLine=kws,
            photoCredit=line,contributorGroup=contributor(line),collectionCredit=donor,creationDate=date,
            metadataUsage=d.get('metadata_usage',{}).get('access',''),nMedia=len(media))
        allitems.append(info)
        for m in media:
            mid=m.get('idsId','')
            rights=m.get('usage',{}).get('access','')
            if m.get('type')!='Images' or rights!='CC0':continue
            assert mid not in seen and mid
            seen.add(mid)
            caption=m.get('altTextAccessibility','')
            subject,match,fam=zoo(title,kws) if unit=='nzp' else air(typ,caption)
            focus=subject
            if subject=='bird':
                targets='sparrow curlew grouse hornbill flamingo owl eagle rhea heron curassow kiwi pelican nighthawk raven woodpecker chicken emu kingfisher rail parrot crane peafowl vulture bustard shrike plover duck warbler waterthrush siskin spoonbill sunbittern manakin'.split()
                focus=next((v for v in targets if v in title.lower()),'other bird')
            if subject=='bear':focus=title.lower()
            if subject=='landscape':focus='coastal prairie' if 'coastal' in title.lower() else 'winter field'
            if subject=='small wild cat':focus=title.lower()
            direct=[j for j in m.get('resources',[]) if j['label']=='High-resolution JPEG']
            assert len(direct)<=1
            jpg=direct[0] if direct else {}
            url=jpg.get('url','')
            valid=bool(re.fullmatch(r'[a-zA-Z0-9_.-]+',mid) and url=='https://ids.si.edu/ids/download?id='+mid+'.jpg')
            w,h=jpg.get('width',0),jpg.get('height',0)
            fit=w>=192 and h>=128
            visible=min(w/(1.5*h),1.5*h/w) if fit else 0
            malformed=bool(re.search('404 page not found|503 service temporarily unavailable',title,re.I))
            listed=valid and fit and not malformed
            named=listed and bool(info['contributorGroup'])
            reason=('unavailable-title' if malformed else 'missing-jpeg' if not direct else 'invalid-url' if not valid else
                    'undersized-or-missing' if not fit else 'named-photo-credit' if named else
                    'institution-or-partial' if unit=='nzp' and line else 'collection-credit-only' if donor else 'missing-photo-credit')
            link=m.get('content','')
            api=bool(re.fullmatch(r'https?://ids\.si\.edu/ids/deliveryService\?id=[A-Za-z0-9_.-]+',link))
            entry=dict(info,mediaId=mid,license=rights,licenseUrl='https://creativecommons.org/publicdomain/zero/1.0/',
                subject=subject,classifiedBy=match,group=fam,detail=focus,shotDay=scene_date(date,mid),
                usage=m['usage'],imageMetadataLink=link,listedService=api,jpeg=url,width=w,height=h,
                validDirect=valid,dimensionFit=fit,retainedFraction=round(visible,5),
                unverifiedJpeg=listed,withPhotoCredit=listed and bool(line),named=named,
                landscapeFriendly=listed and visible>=.75,namedLandscape=named and visible>=.75,
                reason=reason,altText=caption)
            assets.append(entry)
    assert len(allitems)==len(set(r['recordId'] for r in allitems))
    return allitems,assets
def grouped(rows,key):
    out=defaultdict(list)
    for r in rows:out[r[key]].append(r)
    return {k:out[k] for k in sorted(out)}
def summary(rows):
    pool=[r for r in rows if r['named']]
    people=Counter(v['contributorGroup'] for v in pool)
    sessions=Counter((v['contributorGroup'],v['shotDay'] or 'unknown') for v in pool)
    return dict(cc0=len(rows),distinctRecords=len({r['recordId'] for r in rows}),jpeg=sum(bool(r['jpeg']) for r in rows),
        linked=sum(r['unverifiedJpeg'] for r in rows),credit=sum(r['withPhotoCredit'] for r in rows),
        named=len(pool),friendly=sum(v['landscapeFriendly'] for v in rows),
        namedFriendly=sum(v['namedLandscape'] for v in rows),contributorGroups=len(people),
        maxPerContributor=max(people.values(),default=0),datesPresent=sum(bool(v['shotDay']) for v in pool),
        estimatedSessions=len(sessions),maxPerSession=max(sessions.values(),default=0),
        errorTitles=sum(r['reason']=='unavailable-title' for r in rows))
def by(rows,key):
    return {name:summary(q) for name,q in grouped(rows,key).items()}
def write_csv(path,rows):
    stream=io.StringIO(newline='')
    keys=list(rows[0])
    writer=csv.DictWriter(stream,fieldnames=keys,lineterminator='\n')
    writer.writeheader()
    for row in rows:
        # Keep spreadsheet imports from interpreting external text as a formula.
        writer.writerow({k:("'"+v if isinstance(v,str) and v.strip()[:1] in ('+','-','=','@') else v) for k,v in row.items()})
    save(path,stream.getvalue().encode())
def lines(path,items):
    save(path,(''.join(json.dumps(q,sort_keys=True,ensure_ascii=False)+'\n' for q in items)).encode())
def represent(rows):
    # One named high-resolution candidate per subject and contributor/day.
    # Do not split this pool into train/test. Multiple subjects can share an owner or session.
    grouped_cand=defaultdict(list)
    for r in rows:
        if r['named'] and r['subject'] not in ('unavailable','unclassified','track only','building'):
            grouped_cand[r['contributorGroup'],r['shotDay'],r['detail']].append(r)
    return [max(items,key=lambda s:(s['retainedFraction'],s['width']*s['height'],s['mediaId'])) for _,items in sorted(grouped_cand.items())]
def main():
    result=dict(source=PREFIX+'index.txt',payload=used(),limit=200000000,
        policy='Metadata-only. No image requests, claims of successful download or claims about pixel-level suitability.',
        minimumDimensions=[192,128],minimumRetainedFractionForFriendly=.75,notes=[
         'linked requires CC0 image access, direct HTTPS high-resolution JPEG with matching media ID, width and height >=192 and >=128, and no unavailable-title markers.',
         'credit is a nonempty photo credit string. Named is a conservative person or joint photographer credit. NASM object donors are separate.',
         'Contributors and capture dates are metadata proxies for source diversity. Repeated exposures of the same subject may span multiple days.',
         'Subject tags use explicit title terms, with a small taxonomy fallback for image-code-only titles. Whole-view candidates are inferred from their captions.',
         'No prior mask, pose, pixel quality, live availability, subject visibility or rights beyond the supplied CC0 field have been verified.'
        ])
    flat=[];credits=[]
    for unit in UNITS:
        allitems,assets=inventory(unit)
        check={name:by(assets,name) for name in ('subject','group','detail')}
        if unit=='nasm':check['objectType']=by(assets,'objectType')
        check['recordTitles']=by([a for a in assets if not a['title'].startswith('NZP-')],'title')
        chosen=represent(assets)
        for k,q in check.items():
            for value,counts in q.items():
                field='title' if k=='recordTitles' else k
                n=sum(j[field]==value for j in chosen)
                flat.append(dict(unit=unit,by=k,value=value,**counts,reducedSet=n))
        rows=[r for r in assets if r['unverifiedJpeg']]
        result[unit]=dict(shards=256 if unit=='nzp' else 16,records=len(allitems),
                stats=summary(assets),stages=dict(Counter(r['reason'] for r in assets)),
                categories=check,reducedSet=len(chosen),
                byPhotographer={k:len(q) for k,q in grouped([r for r in rows if r['named']],'contributorGroup').items()})
        lines(ROOT/(unit+'-records.jsonl'),allitems)
        lines(ROOT/(unit+'-media.jsonl'),assets)
        lines(ROOT/(unit+'-linked.jsonl'),rows)
        if unit=='nzp':
            lines(ROOT/'zoo-named.jsonl',[r for r in rows if r['named']])
            lines(ROOT/'zoo-reduced.jsonl',chosen)
            lines(ROOT/'red-pandas.jsonl',[r for r in rows if r['subject']=='red panda'])
        else:lines(ROOT/'aircraft-candidates.jsonl',[r for r in rows if r['subject']=='whole-view candidate'])
        for row in rows:
            credits.append({k:row[k] for k in ('unit','mediaId','recordId','title','subject','detail','classifiedBy','width','height',
                 'retainedFraction','landscapeFriendly','shotDay','named','photoCredit','collectionCredit','source','license','licenseUrl',
                 'recordUrl','jpeg','metadataSource','metadataLine')})
    write_csv(ROOT/'credits.csv',credits)
    write_csv(ROOT/'counts.csv',flat)
    save(ROOT/'summary.json',dumps(result))
    print('Total text payload',result['payload'])
    for u in UNITS:
        print(u,result[u]['stats'],result[u]['stages'],'reduced',result[u]['reducedSet'])
if __name__=='__main__':main()
