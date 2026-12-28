"""Whitelist natural nouns from the released model. Omit brands, logos and mascots."""
from teacher import *
from actual import Release
import re
from collections import Counter
CATEGORIES={
'games':'2-11 12 13 15-18 20 21 23-25 27-30 33-35 39-42 46 49 50 53-55 57-63 65 66 68-70 72-76 78-82',
'wildlife':'83-102 104-109 111-116 118-121 123-136 138-150 152-166 168-170 172-180 182-185 188-191 193-198 200-219 221-229 231-234 277 319 330 355 359 1101 1139-1171 1276 1278-1385',
'food':'241 243-247 249-253 255-269 273-276 278-291 293-294 297-313 315-318 320-329 331-342 344-348 350-354 356 357 360-364 366-370 373 374 1200-1203 1205 1207 1208 1268 1528-1596 1598-1631 1638 1767',
'things':'240 376 377 379-383 385 387 388 390 391 394-397 399 400 402 405-407 409 411 415-417 422-425 428 429 431 435 436 439 446 447 449 451 453 457 459-462 465-467 469-476 478 481 482 484-486 490-494 496 500 502 504 507 509 511 512 515 516 518 519 521 528-529 534-536 538 539 541 548 552-557 560 561 562 566-568 571 573 577 578 581-589 592 593 599 600 601-603 605 607 609 610 611 614-616 618 619 621 623 624 627 630 914 923 925 947 984 999 1000 1022 1037 1042 1046 1050 1063 1076 1085 1096 1098 1136-1138 1172 1174 1177 1180-1183 1254-1258 1260-1264 1267 1269-1272 1274 1275 1386-1390 1394-1396 1401 1404-1410 1413-1433 1663-1667 1672 1685 1766',
'structures':'920 921 930 931 934 936 949 954 958 959 968 969 981 983 986-989 1021 1030 1032 1041 1045 1075 1125 1126 1218-1224 1227 1686-1690 1692-1694 1698-1700 1702-1708',
'transport':'910 911 915-919 924 928 929 932 952 960 962 965 977 978 993 996 997 1003 1005 1006 1008-1010 1015 1016 1027-1029 1031 1033 1034 1040 1043 1044 1048 1051 1056 1057 1072 1074 1080-1084 1100 1127-1130 1132 1133 1187 1188 1209-1217 1639-1659 1661 1662 1668-1671 1673-1684',
'nature':'941-946 950 957 961 963 970 976 994 1014 1018 1038 1039 1049 1052-1054 1059 1064 1065 1079 1088-1090 1092-1094 1184-1186 1190-1199 1273 1434-1449 1451-1521 1523-1527 1744',
'fantasy':'760 876 1113 1117 1118 1121-1124 1230-1235 1251-1253 1725 1730-1743 1761 1763',
}
PLACEMENTS={
'sky':'5 11 23 27 39 86 99 133 149 169 184 406 910 911 941-946 950 963 965 970 976 977 994 1018 1027 1038 1040 1044 1049 1051 1053 1059 1064 1065 1089 1090 1093 1094 1127 1130 1132 1133 1171 1184-1188 1217 1434-1449 1668-1671 1744',
'water':'95 108 118 131 153 173 202 206 215 221 228 277 319 330 355 359 932 960 1008 1028 1037 1043 1048 1056 1092 1128 1129 1153-1164 1251 1335-1359 1673-1684 1761',
'ground':'13 30 53 63 72 83-234 388 390 417 435 446 457 481 496 519 541 560 562 589 610 614 624 760 876 915 917-921 924 928-931 934 936 949 952 954 958 959 961 962 968 969 978 981 983 986-989 993 996 997 999 1003 1005 1006 1009 1010 1014-1016 1021 1022 1029-1034 1039 1041 1042 1045 1046 1050 1052 1054 1057 1072 1074 1075 1079-1085 1088 1096 1098 1100 1101 1113 1123 1125 1126 1136 1139-1171 1174 1177 1181 1182 1190-1199 1209-1216 1218-1227 1234 1235 1252 1253 1273 1276-1385 1405 1428 1432 1433 1451-1494 1501-1516 1523-1527 1639-1666 1686-1708 1763',
}
ALIASES=SELECT+('airplane plane jet bus puppy kitten pony bunny bunny rabbit bunny bumblebee bee giraffe dinosaur t-rex tyrannosaurus motorcycle motorbike bike scooter train boat ship watercraft ufo shuttle spaceship jellyfish sun moon flower tulip lily daisy cherry cherries rose peach pizza tree oak pine bonsai willow robot dragon wizard hat sword treasure lantern house cabin mug cup teacup cake pie donut cat dog bear wolf lion penguin whale shark owl cheese orange croissant lemon apple beet burger mushroom fries hotdog bicycle bicycle football ball car auto camper jeep limo canoe lamb goat goose garden cloud lightning raindrop trumpet lamp torch lantern battery computer headphones camera television tv telescope trumpet drum piano sax saxophone guitar glasses key cellphone hammer diamond gem crystal rocket crown feather koala mouse pig chicken chick monkey fish star unicorn paw'.split())
# Ordinary spelling cleanups, no brand aliases.
ALIASES+=['t rex','trex','ice cream','hot air balloon','polar bear','red apple','chocolate','hot chocolate','coffee cup','cocoa','bread','ice cream cone','sun flower','pc','lava lamp','jack o lantern','rubber duck','fridge','cutlery','rocket ship','rain cloud','snow cloud','space ship','starfish','bunny rabbit','steam train','school bus','ice cream truck','pick up truck','grand piano','cello','tea','french fries','sports car','pickup','convertible car']
ALIASES=[w for w in ALIASES if w not in {'jeep','pony','bumblebee','hot chocolate'}]
def ints(s):
    for p in s.split():
        a,*b=p.split('-')
        yield from range(int(a),int(b[0] if b else a)+1)
def curate():
    cats={k:c for c,s in CATEGORIES.items() for k in ints(s)}
    poses={k:c for c,s in reversed(list(PLACEMENTS.items())) for k in ints(s)}
    poses.update({k:'ground' for k in [1188,1446,1672]})
    poses.update({k:'sky' for k in [571,906]})
    poses.update({k:'water' for k in [108,1128]})
    places={k:'ground' for k in list(ints('94 100 104 113 126 127 146 147 152 162 172 178 190 198 203 207 216 222 229 258 326 1190-1199 1273 1451-1480 1481-1494 1501-1516 1523-1527'))}
    m=Release('hd',False)
    out=[]; omitted=[]; used=set()
    for i,c in sorted(cats.items()):
        name=VOC['objects'][i-1]
        words=[]
        for term in [*ALIASES,name.replace('-',' '),name.replace('-','')]:
            if term in words or term in used or not re.fullmatch('[a-z]+(?: [a-z]+){0,3}',term):continue
            rec=VOC['words'].get(term)
            if not rec or rec[0]!='o'+str(i-1) or rec[1]>1:continue
            if m.parse(term+' 0107')!=[1,7,0,i]+[0]*10:continue
            if m.parse('fixed shot '+term+' 0107')!=[1,7,0,i]+[0]*9+[1]:continue
            words.append(term);used.add(term)
        if not words:
            omitted.append(name)
            continue
        if i in places:c='plant'
        if i==65:words=['soccer ball','football','ball']
        if i==1100:words=['convertible','convertible car']
        out.append(dict(sourceId=i,name=name,spellings=words,category=c,placement=poses.get(i,'table')))
    print('intake',len(out),'rejected lexically',len(omitted),'forms',len(used),'by type',Counter(q['placement'] for q in out))
    return out
def approve():
    initial=curate()
    excluded=set(ints((HOME/'omissions.txt').read_text()))
    out=[q for q in initial if q['sourceId'] not in excluded]
    (HOME/'approved.jsonl').write_bytes(b''.join(line(q) for q in out))
    print('approved',len(out),'forms',sum(len(q['spellings']) for q in out))
def inspect():
    entries=curate()
    raw=np.memmap(HOME/'raw/states.u8',dtype='u1',mode='r',shape=(len(VOC['objects']),len(SEEDS),64,96))
    table,_=palette()
    fg=np.empty((len(entries),64,96),np.uint8)
    for i,v in enumerate(entries):
        idx=v['sourceId']
        data=table[idx][raw[idx-1]]
        fg[i]=np.stack([(data==k).sum(0) for k in range(17)]).argmax(0)
    (HOME/'raw/intake.jsonl').write_bytes(b''.join(line(q) for q in entries))
    fg.tofile(HOME/'raw/intake.u8')
if __name__=='__main__':
    if '--inspect' in sys.argv:inspect()
    else:approve()
