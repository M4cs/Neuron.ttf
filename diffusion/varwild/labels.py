"""Caption candidates only. All selections require a separate image pass."""
from catalog import *
import collections
LICENSE='https://creativecommons.org/publicdomain/zero/1.0/'
def isphoto(s):
    if not s.startswith('the image shows '):return False
    return not re.search(r"\b(drawing|text|cartoon|painting|picture frame|sign|model|tapestry|poster|cartoon|map|illustration|sculpture|engraving|diagram|terracotta|pottery|ornamental|vase|toy|ceramic|logo|cartoons|embroidery|relief|sculpted|statues|black and white|artwork|woodcut|illustrated|print|graphic|logo|vintage illustration|watermark|cutout|depicts|mural|drawing|stamp|design|sketch|artistic|old photo|statue|screenshot|wooden frame|coin|characters?|figurine|tomb|hand painted|screen|pixel|postcard|toy|toy car|museum|stylized|white background|display|diorama|font|miniature|ornament|street art|exhibit|anime|people|child|children|girls?|boys?|woman|women|man|men|police|crowd|rider|workers?|passengers?|tourists?|pedestrians?|persons?|someone|family|babies|baby|couple|group of people|farmers?|soldiers?|face of|bodies|military|weapons?|nude|naked|blood|corpse|dead|surgery)\b",s)
TAGS={
 'bird':r'(?:small |yellow |black |white |colorful |blue |red |brown |little |tropical |orange |grey |gray |green |fluffy |bright |vibrant |beautiful )*(?:bird|parrot|owl|kingfisher|sparrow|robin|woodpecker|pelican|pigeon|macaw|warbler|finch|eagle|hummingbird|flamingo|blackbird|heron|duck)(?![’\'])',
 'butterfly':r'(?:butterfly|moth)','dog':r'(?:dog|retriever|puppy|poodle|bulldog|husky|shepherd dog)','cat':r'(?:cat|kitten|tabby)','panda':r'panda','lion':r'lion','horse':r'horse','bear':r'bear','tiger':r'tiger','deer':r'deer','fox':r'fox','elephant':r'elephant','fish':r'fish',
 'bicycle':r'bicycle','train':r'(?:train|locomotive)','motorcycle':r'(?:motorcycle|motorbike)','car':r'(?:car|automobile|sedan|truck|sports car)','airplane':r'(?:airplane|plane|airliner|aircraft|jet)','ship':r'(?:boat|ship|sailboat|yacht|ferry)',
 'lighthouse':'lighthouse','castle':r'(?:castle|fortress)','waterfall':'waterfall','bridge':'bridge','forest':r'(?:forest|woods|woodland|forest path|path in the forest)','beach':r'(?:ocean|beach|coast|shoreline|coastline|sea)','mountain':r'(?:mountains?|snow capped mountain|mountain range|mountain landscape|mountain peak|valley)','sunset':r'(?:sunset|sunrise)','lake':'lake',
}
LOOKUP=[(name,re.compile(r'\b'+exp+r's?\b')) for name,exp in TAGS.items()]
def tag(s):
    s=s.lower()
    if not isphoto(s):return
    a=s[16:].split(',')[0].split('.')[0].split(' surrounded by ')[0].split(' in the background')[0][:85]
    if re.search(r"bird['’]?s?[- ]eye|birdseye|butterfly bush|butterfly orchid|butterfly valve|flying fox|dog breed sign|carved|panda car|fiat panda|panda parked|panda on a road|butterfly-shaped|cable car|cat tower|lion's head|dog statue|hot dog|tiger tank|train station|train tracks|bicycle rack|airplane window|fish market|horse drawn|horse-drawn|motorcycle engine",a):return
    best=None
    for k,exp in LOOKUP:
        m=exp.search(a)
        if not m:continue
        if m.start()>41:continue
        old=a[:m.start()]
        if re.search(r'\b(building|road|path|street|house|trees|hiking|statue|village|pier|park|church|town|resort|port|highway|street|city|banner|sun|coast|railway station|row of|market|stair|landscape with|building with|island|field with|structure|carriage|wheel|hand|truck|plane|bird|cat|dog|horse|fish|fence|gate|train|boat|bus|wall|lamp|tunnel|water tower|garden|flower|window|house|farm|floor|plate|rock|skyline|castle)\b',old):continue
        if k=='bird' and not re.search(r'\b(perched|branch|sitting|flying|bird|parrot|sparrow|feathers?|beak|wings?)\b',s):continue
        score=(m.start(),k)
        best=min(best,score) if best else score
    return best[1] if best else None
def select(mode):
    out=ROOT/(mode+'.jsonl')
    count=collections.Counter();ids=set();rows=[]
    seen=set()
    with duckdb.connect(config={'threads':3,'temp_directory':str(ROOT/'tmp')}) as db:
        for path in sorted(META.glob('*.parquet')):
            q=db.execute("""select id,url,caption,width,height,hash from read_parquet(?)
              where source='Wikimedia Commons' and license=? and mime_type='image/jpeg'
              and width>=260 and height>=192 and (width::float/height) between .87 and 2.18
              and width*height<=21000000 and starts_with(url,'https://pd12m.s3.us-west-2.amazonaws.com/images/')
              order by id""",[str(path),LICENSE])
            for i,url,s,w,h,m in q.fetchall():
                if m in ids:continue
                ids.add(m)
                k=tag(s)
                if not k:continue
                a=re.sub(r'[^a-z]','',s.lower())
                if a in seen:continue
                seen.add(a)
                rows.append(dict(tag=k,record=i,url=url,caption=s,width=w,height=h,md5=m,source='Wikimedia Commons',license=LICENSE,metadata=path.name))
                count[k]+=1
    rows.sort(key=lambda r:sha((r['record']+'-caption-review-1').encode()))
    out.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),'utf8',newline='\n')
    print(len(ids),len(rows),count,flush=True)
if __name__=='__main__':select(sys.argv[1])
