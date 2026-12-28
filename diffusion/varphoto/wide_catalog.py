"""Read only locally pinned CC0 Commons metadata, then look for previously untrained nouns."""
from wide_source import META,STORE,EXTEND,g
import sys,os,re,json,collections
WORDS={
 'zebra':r'zebras?', 'giraffe':r'giraffes?', 'cow':r'cows?|cattle|bulls?|calves|calf', 'sheep':r'sheep|lambs?', 'goat':r'goats?', 'rabbit':r'rabbits?|bunnies|bunny|hares?', 'squirrel':r'squirrels?|chipmunks?', 'frog':r'frogs?|toads?', 'lizard':r'lizards?|iguanas?|geckos?|chameleons?', 'snake':r'snakes?|pythons?|vipers?|cobras?', 'turtle':r'turtles?|tortoises?', 'monkey':r'monkeys?|macaques?|baboons?', 'wolf':r'wolves|wolf', 'raccoon':r'raccoons?', 'camel':r'camels?|dromedary', 'panda bear':r'giant pandas?|panda bears?',
 'bee':r'bees?|honey ?bees?|bumble ?bees?', 'dragonfly':r'dragonfl(?:y|ies)|damselfl(?:y|ies)', 'snail':r'snails?', 'mushroom':r'mushrooms?|toadstools?', 'cactus':r'cactus|cacti', 'apple':r'apples?', 'strawberry':r'strawberr(?:y|ies)','grapes':r'grapes?', 'pizza':r'pizzas?', 'banana':r'bananas?', 'bread':r'bread|croissants?|bagels?', 'cake':r'cakes?|cupcakes?',
 'bus':r'(?:double.decker |school |passenger |transit |city |tour )?buses|bus', 'helicopter':r'helicopters?', 'balloon':r'hot air balloons?', 'tram':r'trams?|streetcars?', 'windmill':r'windmills?', 'house':r'houses?|cottages?|cabins?', 'church':r'church(?:es)?|cathedrals?|chapels?', 'skyscraper':r'skyscrapers?|high rise buildings?', 'city':r'city skyline|cityscape|skyline of a city|skyline of the city', 'temple':r'temples?|pagodas?', 'tower':r'clock tower|clock towers', 'barn':r'barns?',
 'desert':r'desert|sand dunes?', 'volcano':r'volcano(?:es)?', 'rainbow':r'rainbows?', 'cave':r'caves?|caverns?', 'iceberg':r'icebergs?|glaciers?', 'moon':r'full moon|crescent moon|moon', 'island':r'islands?', 'tree':r'(?:oak |pine |cherry |palm |maple |blossoming |snow covered |leafless )?tree', 'river':r'rivers?|streams?|creeks?', 'garden':r'flower garden|garden|flower bed|tulip field', 'boat':r'small rowboats?|canoes?|kayaks?'
}
AMBIG=re.compile(r'\b(lamp|tree trunk|tree branch|trunk of|tree stump|house number|stop sign|bus stop|bus shelter|rainbow colored|rainbow trout|wolf spider|turtle dove|goat cheese|sheep dog|frog statue|apple tree|moon shaped|road sign|cake topper|stuffed|gummy|figures?|person|naked|illustration|statues?|bike rack|cactus flower|clock face|inside a church|interior of|teddy|motor|toy|animals? shaped|cloud shaped|river bank|plaque|ice cream|pine cones?|skyline drive)\b')
def extra():
    from catalog import duckdb,index
    from labels import isphoto
    dest=STORE/'broad'/'extra-pool-v1.jsonl'
    if not dest.is_file():
        files=sorted((META/'catalog').glob('*.parquet'))
        refs={r['path'].split('/')[-1]:r['lfs']['oid'] for r in index()}
        assert files and len(files)==125
        for f in files:assert g.sha(f.read_bytes())==refs[f.name]
        seen=set()
        for key in ('commons','priority','outdoors','first'):
            for r in g.load(META/(key+'.jsonl')):seen.add(r['md5'])
        pattern=re.compile(r'\b(?:'+'|'.join('(?P<c'+str(i)+'>'+v+')' for i,v in enumerate(WORDS.values()))+r')\b')
        names=list(WORDS)
        used=set()
        out=[]
        query="""select id,url,caption,width,height,hash from read_parquet(?)
        where source='Wikimedia Commons' and license=? and mime_type='image/jpeg'
        and width>=430 and height>=285 and (width::float/height) between 1.04 and 1.96
        and width*height<=17000000 and starts_with(url,'https://pd12m.s3.us-west-2.amazonaws.com/images/')
        order by id"""
        with duckdb.connect(config={'threads':3,'temp_directory':str(STORE/'tmp')}) as db:
            for j,file in enumerate(files):
                for id_,url,caption,w,h,m in db.execute(query,[str(file),g.LICENSE]).fetchall():
                    if m in seen:continue
                    s=caption.lower().replace('-',' ')
                    if not s.startswith('the image shows '):continue
                    head=s[16:].split(',')[0].split('.')[0].split(' in the background')[0].split(' surrounded by ')[0][:76]
                    hit=pattern.search(head)
                    if not hit or hit.start()>35 or AMBIG.search(head):continue
                    if re.search(r'\b(picture|plaque|tracks|station|flag|tower|tunnel|building|passage|path|map|sky|view from|street|car|wall|road|window|shop|door|park|river|animal|vehicle|rock|carving|doll|entrance|in front of|in the distance|roof|tower|man|woman|outside|inside|sitting|walking|standing|flying|parked|perched)\b',head[:hit.start()]):continue
                    k=names[int(hit.lastgroup[1:])]
                    if not isphoto(s) or s in used:continue
                    if k=='tree' and re.search(r'\b(branch|bird|animal|leaves of|tree bark|monkey|bird.s eye|nest)\b',s):continue
                    seen.add(m);used.add(s)
                    out.append(dict(tag=k,record=id_,url=url,caption=caption,width=w,height=h,md5=m,source='Wikimedia Commons',license=g.LICENSE,metadata=file.name))
                if j%20==19:print('catalog',j+1,'rows',len(out),flush=True)
        dest.parent.mkdir(exist_ok=True)
        part=dest.with_suffix('.tmp')
        part.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in out),'utf8',newline='\n')
        part.replace(dest)
    rows=g.load(dest)
    tags=[k for k in WORDS if k in {'cow','sheep','frog','lizard','giraffe','zebra','squirrel','turtle','rabbit','monkey','bee','dragonfly','mushroom','cactus','apple','pizza','bus','helicopter','balloon','windmill','house','church','city','desert','rainbow','moon','tree','river','volcano','garden','snail','grapes','snake','cave','tram','iceberg','goat','temple','cake'}]
    return rows,tags
if __name__=='__main__':
    from wide_source import curate
    rows,tags=extra()
    print({k:len(v) for k,v in curate(rows,WORDS).items()})
